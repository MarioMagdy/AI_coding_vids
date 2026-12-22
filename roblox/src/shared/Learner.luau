--!native
--!optimize 2
--[[
	Many Hamadas, one brain. The networks, the PPO update and the input scaling all come from NanoRBX
	(vendor/nano, MIT licence). This file only collects experience from a whole crowd at once.
]]
local World = require(script.Parent.World)

local Learner = {}
Learner.__index = Learner

function Learner.new(nano, world, options)
	local o = { horizon = 32, minibatch = 1024, epochs = 3, hidden = 64, klStop = 0.02 }
	for k, v in options or {} do o[k] = v end
	local agent = nano.algorithms.PPO.new({
		obsSize = World.OBS, actionDim = 2, hidden = o.hidden, depth = 2, gamma = 0.985, lambda = 0.95, clip = 0.2,
		entropyCoef = 0.004, valueCoef = 0.5, maxGradNorm = 1, actorLR = 1e-3, criticLR = 1e-3, initLogStd = math.log(0.8),
	})
	local self = setmetatable({ nano = nano, world = world, agent = agent, o = o, batch = 1, tries = 0, n = world.n, step = 0 }, Learner)
	self.think, self.value = nano.nn.compile(agent.actor), nano.nn.compile(agent.critic)
	self.raw = table.create(World.OBS, 0)
	self:clear()
	return self
end

function Learner:clear()
	self.mem = table.create(self.n)
	for i = 1, self.n do self.mem[i] = { obs = {}, act = {}, logp = {}, reward = {}, value = {}, done = {}, boot = {} } end
	self.step, self.ends = 0, { hit = 0, crossed = 0, lost = 0, late = 0, n = 0, five = 0, fiveCrossed = 0 }
end

--- Everybody looks around and decides.
function Learner:act()
	local nano, agent, world = self.nano, self.agent, self.world
	local norm, gauss = agent.obsNorm, nano.Config.gaussian
	local l1, l2 = agent.logStd:at(1), agent.logStd:at(2)
	local s1, s2 = math.exp(l1), math.exp(l2)
	for i = 1, self.n do
		local m = self.mem[i]
		local obs = norm:step(world:look(i, self.raw))
		local mu = self.think(obs)
		local e1, e2 = gauss(), gauss()
		local a, b = mu[1] + e1 * s1, mu[2] + e2 * s2
		table.insert(m.obs, obs); table.insert(m.act, { a, b }); table.insert(m.value, self.value(obs)[1])
		table.insert(m.logp, -0.5 * (e1 * e1 + e2 * e2) - l1 - l2 - 1.8378770664093453)
		world:decide(i, a, b)
	end
end

--- After the world has moved: hand out points, and send whoever is finished back to the pavement.
function Learner:reward(onEnd)
	local world, ends = self.world, self.ends
	for i = 1, self.n do
		local m, pts, how = self.mem[i], world:judge(i)
		local boot = 0
		if how == "late" then boot = self.agent.config.gamma * self.value(self.agent.obsNorm:normalize(world:look(i, self.raw)))[1] end -- running out of time is not a failure
		table.insert(m.reward, pts); table.insert(m.done, if how then 1 else 0); table.insert(m.boot, boot)
		if how then
			ends[how] += 1; ends.n += 1; self.tries += 1
			if world.of[i] <= world.five then ends.five += 1; if how == "crossed" then ends.fiveCrossed += 1 end end -- the five-lane streets, scored on their own
			if onEnd then onEnd(i, how) end
			world:place(i)
		end
	end
	self.step += 1
end

function Learner:full(): boolean return self.step >= self.o.horizon end

--- Learn from everything that just happened. `rest` is called between pieces of work, so a game can keep drawing.
function Learner:learn(rest)
	local nano, agent, o, world = self.nano, self.agent, self.o, self.world
	local obs, act, logp, adv, ret = {}, {}, {}, {}, {}
	for i = 1, self.n do
		local m = self.mem[i]
		local last = self.value(agent.obsNorm:normalize(world:look(i, self.raw)))[1]
		local a, r = nano.rl.gae(m.reward, m.value, m.done, m.boot, last, agent.config.gamma, agent.config.lambda)
		for t = 1, #a do
			table.insert(obs, m.obs[t]); table.insert(act, m.act[t]); table.insert(logp, m.logp[t]); table.insert(adv, a[t]); table.insert(ret, r[t])
		end
	end
	nano.rl.normalizeAdvantages(adv)
	local n, order, kls, stop = #obs, {}, 0, false
	for i = 1, n do order[i] = i end
	for _ = 1, o.epochs do
		for i = n, 2, -1 do
			local j = nano.Config.randomInt(i)
			order[i], order[j] = order[j], order[i]
		end
		for from = 1, n - o.minibatch + 1, o.minibatch do
			local mo, ma, ml, mv, mr = {}, {}, {}, {}, {}
			for k = 1, o.minibatch do
				local q = order[from + k - 1]
				mo[k], ma[k], ml[k], mv[k], mr[k] = obs[q], act[q], logp[q], adv[q], ret[q]
			end
			local _, kl = agent:updateMinibatch(mo, ma, ml, mv, mr)
			kls = kl
			if rest then rest() end
			if kl > o.klStop then stop = true; break end
		end
		if stop then break end
	end
	local e = self.ends
	local report = { batch = self.batch, kl = kls, tries = self.tries, crossed = if e.n > 0 then e.crossed / e.n else 0, hit = if e.n > 0 then e.hit / e.n else 0, five = if e.five > 0 then e.fiveCrossed / e.five else 0, ended = e.n, late = e.late, lost = e.lost }
	self.batch += 1
	self:clear()
	return report
end

--- A copy of the brain as plain data: weights in 32-bit base64 plus the input scaling.
function Learner:save()
	local norm = self.agent.obsNorm
	return { batch = self.batch, hidden = self.o.hidden, actor = self.nano.serialize.toBase64(self.agent.actor), norm = { mean = table.clone(norm.mean), m2 = table.clone(norm.m2), count = norm.count }, noise = self.agent.logStd:toTable() }
end

--- A saved brain that only acts and no longer learns. Returns a function: observation in, two numbers out.
function Learner.load(nano, saved)
	local nn = nano.nn
	local net = nn.Sequential(nn.Linear(World.OBS, saved.hidden), nn.Tanh(), nn.Linear(saved.hidden, saved.hidden), nn.Tanh(), nn.Linear(saved.hidden, 2))
	nano.serialize.fromBase64(net, saved.actor)
	local norm = nano.rl.RunningNorm.new(World.OBS)
	norm:load(saved.norm); norm.frozen = true
	local think = nn.compile(net)
	return function(obs) return think(norm:normalize(obs)) end
end

return Learner
