--!native
--!optimize 2
--[[
	Turns the numbers in World into moving blocks: walking, panicking, falling to pieces, and complaining in the chat.
	It never decides anything; the brain does. The same code draws the game in Roblox and records the film in tools/.

	Every moving thing is a group: a list of { part, offset }. render() hands each group and its position to `move`.
]]
local World = require(script.Parent.World)
local Build = require(script.Parent.Build)
local Talk = require(script.Parent.Talk)

local Show = {}
Show.__index = Show
local S = Build.S
local GRAVITY = 196.2 -- studs per second squared, what Roblox itself uses
local AWAY = CFrame.new(0, -500, 0)
local SPARES = 26
local KERB = 0.45 -- the pavement is this much higher than the road
local sin, cos, clamp, abs, pi = math.sin, math.cos, math.clamp, math.abs, math.pi

function Show.new(parent, world, rng, options)
	local o = options or {}
	local self = setmetatable({ parent = parent, world = world, rng = rng, who = {}, spares = {}, nextSpare = 1, now = 0, cat = 0, cards = nil, cardsUntil = 0, say = o.say or function() end, talk = Talk.new(rng, o.say), oofs = {}, wins = {} }, Show)
	self.street = Build.street(parent, world.streets[1].W, world.streets[1].lanes)
	for i = 1, world.each do
		self.who[i] = { name = Talk.NAMES[(i - 1) % #Talk.NAMES + 1], body = Build.hamada(parent, Talk.NAMES[(i - 1) % #Talk.NAMES + 1]), phase = rng:NextNumber(0, 6), amp = 0, panic = 0, look = 0, x = 0, y = 0, yaw = 0, ax = 0, ay = 0, gone = false, blink = rng:NextNumber(0, 3) }
		self.oofs[i], self.wins[i] = 0, 0
	end
	for k = 1, SPARES do
		local b = Build.hamada(parent, "Spare" .. k)
		self.spares[k] = { body = b, mode = nil, t = 0, p = {} }
	end
	self:traffic()
	self:snap(); self:snap()
	return self
end

--- New cars whenever the street gets new traffic.
function Show:traffic()
	local st = self.world.streets[1]
	for _, c in self.cars or {} do c.model:Destroy() end
	self.cars, self.serial = {}, st.serial
	for j = 1, st.count do self.cars[j] = Build.vehicle(self.parent, st.kind[j], j * 3 + st.serial) end
	self.ox, self.oy, self.nx, self.ny = {}, {}, table.clone(st.x), table.clone(st.y)
end

local function spare(self)
	local s = self.spares[self.nextSpare]
	self.nextSpare = self.nextSpare % SPARES + 1
	return s
end

--- Classic Roblox: he comes apart.
function Show:oof(i: number, j: number)
	local w, st, r, a = self.world, self.world.streets[1], self.rng, self.who[i]
	local s, v = spare(self), st.v[j]
	s.mode, s.t = "oof", 0
	local root = CFrame.new(w.px[i] * S, 0, -w.py[i] * S) * CFrame.Angles(0, w.yaw[i] - pi / 2, 0)
	for _, id in Build.PIECES do
		local cf = root * Build.JOINT[id]
		s.p[id] = { cf = cf, vx = r:NextNumber(-16, 16), vy = r:NextNumber(38, 88), vz = -v * S * r:NextNumber(0.7, 1.5) + r:NextNumber(-8, 8), sx = r:NextNumber(-9, 9), sy = r:NextNumber(-9, 9), sz = r:NextNumber(-9, 9), ax = 0, ay = 0, az = 0 }
	end
	self.oofs[i] += 1
	self.talk:hit(a.name, st.kind[j])
end

--- He made it. A copy of him stays on the far side for a moment to enjoy it.
function Show:win(i: number)
	local s, w = spare(self), self.world
	s.mode, s.t, s.x, s.y = "win", 0, w.streets[1].W + self.rng:NextNumber(0.5, 1.8), w.py[i] + self.rng:NextNumber(-1.5, 1.5)
	self.wins[i] += 1
	self.talk:crossed(self.who[i].name, self.oofs[i])
end

--- Call when an attempt on the filmed street ends. how: "hit", "crossed", "lost" or "late".
function Show:ended(i: number, how: string)
	if i > self.world.each then return end
	if how == "crossed" then self:win(i) elseif how == "lost" then self.talk:left(self.who[i].name) end
	self.who[i].fresh = true
end

--- Call after every world:move().
function Show:snap()
	local w, st = self.world, self.world.streets[1]
	if st.serial ~= self.serial then self:traffic() end
	self.ox, self.nx, self.oy, self.ny = self.nx, table.clone(st.x), self.ny, table.clone(st.y)
	for i, a in self.who do
		a.ax, a.ay, a.ayaw = a.x, a.y, a.yaw
		a.x, a.y, a.yaw = w.px[i], w.py[i], w.yaw[i]
		if a.fresh or abs(a.x - a.ax) > 1 then a.ax, a.ay, a.ayaw, a.fresh, a.born = a.x, a.y, a.yaw, false, self.now end
		if w.hit[i] ~= 0 then
			if not a.gone then a.gone = true; self:oof(i, w.hit[i]) end
		elseif a.gone then
			a.gone, a.born = false, self.now
		end
	end
	self.talk:idle(self.who[self.rng:NextInteger(1, #self.who)].name, w)
end

local function lerp(a: number, b: number, u: number): number return a + (b - a) * u end

--- Draw. u is how far we are between the last two steps of the world, dt how much world time has passed since the last picture.
function Show:render(u: number, dt: number, move)
	self.now += dt
	local w, now, st = self.world, self.now, self.world.streets[1]
	for j, c in self.cars do
		local y0, y1 = self.oy[j], self.ny[j]
		if abs(y1 - y0) > 5 then y0 = y1 end
		local x = lerp(self.ox[j], self.nx[j], u)
		local drift = clamp((self.nx[j] - self.ox[j]) * 3, -0.12, 0.12)
		move(c.parts, CFrame.new(x * S, if abs(y1 - y0) > 0.01 then sin(now * 23 + j) * 0.03 else sin(now * 60) * 0.02, -lerp(y0, y1, u) * S) * CFrame.Angles(0, (if st.v[j] < 0 then pi else 0) - drift, 0))
	end
	for i, a in self.who do
		local P = a.body.pieces
		if a.gone then
			for _, id in Build.PIECES do move(P[id], AWAY) end
			continue
		end
		local x, y = lerp(a.ax, a.x, u), lerp(a.ay, a.y, u)
		local sp = math.sqrt((a.x - a.ax) ^ 2 + (a.y - a.ay) ^ 2) / World.TICK * S
		-- the nearest thing that is coming for him
		local danger, dx, dy = 0, 0, 0
		for j = 1, st.count do
			local ex, ey = self.nx[j] - x, self.ny[j] - y
			local d = math.sqrt(ex * ex + ey * ey * 0.5)
			local k = clamp(1 - d / 6, 0, 1) * (if ey * st.now[j] < 0 then 1 else 0.4)
			if k > danger then danger, dx, dy = k, ex, ey end
		end
		a.phase += sp * dt * 0.62
		a.amp += (clamp(sp / 9, 0, 1) - a.amp) * clamp(dt * 12, 0, 1)
		a.panic += ((if danger > 0.45 and x > 0 and x < st.W then 1 else 0) - a.panic) * clamp(dt * 14, 0, 1)
		local face = lerp(a.ayaw, a.yaw, u)
		local want = if danger > 0.12 then clamp((math.atan2(dy, dx) - face + pi) % (2 * pi) - pi, -1.2, 1.2) else sin(now * 0.8 + i) * 0.5
		a.look += (want - a.look) * clamp(dt * 9, 0, 1)
		local swing, idle = sin(a.phase) * a.amp, sin(now * 2 + i) * 0.04
		local pop = clamp((now - (a.born or -9)) * 6, 0, 1)
		local ground = KERB * (clamp(-x * 5, 0, 1) + clamp((x - st.W) * 5, 0, 1))
		local root = CFrame.new(x * S, ground + (1 - pop) * 3 + abs(cos(a.phase)) * a.amp * 0.18, -y * S) * CFrame.Angles(0, face - pi / 2, 0)
		local J, armUp = Build.JOINT, a.panic * 2.9
		move(P.torso, root * J.torso)
		move(P.head, root * J.head * CFrame.Angles(0, a.look, 0))
		move(P.legL, root * J.legL * CFrame.Angles(swing * 0.9, 0, 0))
		move(P.legR, root * J.legR * CFrame.Angles(-swing * 0.9, 0, 0))
		move(P.armL, root * J.armL * CFrame.Angles(lerp(-swing * 0.9 + idle, armUp + sin(now * 30 + i) * 0.15, a.panic), 0, 0))
		move(P.armR, root * J.armR * CFrame.Angles(lerp(swing * 0.9 - idle, armUp + sin(now * 30 + i + 2) * 0.15, a.panic), 0, 0))
	end
	for _, s in self.spares do
		local P = s.body.pieces
		if not s.mode then
			if not s.hidden then s.hidden = true; for _, id in Build.PIECES do move(P[id], AWAY) end end
			continue
		end
		s.t += dt; s.hidden = false
		if s.t > (if s.mode == "oof" then 2.2 else 1.6) then s.mode = nil; continue end
		if s.mode == "win" then
			local hop = abs(sin(s.t * 9)) * 1.6
			local root = CFrame.new(s.x * S, KERB + hop, -s.y * S) * CFrame.Angles(0, pi / 2 + sin(s.t * 6) * 0.4, 0)
			for _, id in Build.PIECES do move(P[id], root * Build.JOINT[id] * CFrame.Angles(if id == "armL" or id == "armR" then 2.9 + sin(s.t * 24) * 0.2 else 0, 0, 0)) end
		else
			for _, id in Build.PIECES do
				local q = s.p[id]
				q.vy -= GRAVITY * dt
				local pos = q.cf.Position + Vector3.new(q.vx * dt, q.vy * dt, q.vz * dt)
				if pos.Y < 0.6 and q.vy < 0 then
					pos = Vector3.new(pos.X, 0.6, pos.Z)
					q.vy, q.vx, q.vz = -q.vy * 0.42, q.vx * 0.7, q.vz * 0.7
					q.sx, q.sy, q.sz = q.sx * 0.6, q.sy * 0.6, q.sz * 0.6
				end
				q.cf = CFrame.new(pos.X, pos.Y, pos.Z) * (q.cf - q.cf.Position) * CFrame.Angles(q.sx * dt, q.sy * dt, q.sz * dt)
				move(P[id], if s.t > 1.9 then q.cf - Vector3.new(0, (s.t - 1.9) * 9, 0) else q.cf)
			end
		end
	end
	-- the cat crosses whenever it feels like it: straight over, no looking
	local W, u2 = st.W, (now % 26) / 5
	local there = math.floor(now / 26) % 2 == 0
	local cx = if u2 < 1 then lerp(-0.8, W + 0.8, u2) else W + 0.8
	if not there then cx = W - cx end
	local trot = if u2 < 1 then abs(sin(now * 14)) * 0.25 else 0
	move(self.street.cat.parts, CFrame.new(cx * S, trot + (if u2 < 1 and cx > 0 and cx < W then 0 else KERB), -9.2 * S) * CFrame.Angles(0, if there then -pi / 2 else pi / 2, 0))
end

return Show
