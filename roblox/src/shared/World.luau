--!native
--!optimize 2
--[[
	The street, the traffic and the crowd. No Roblox objects in here, only numbers, so the same file runs
	inside Roblox and on a plain computer for training (see tools/).

	Units are metres and seconds. x runs across the road (0 = near kerb, W = far kerb), y runs along it.
	A port of sim/cross.py, with one difference: a Roblox character already knows how to walk, and walks faster.
]]
local World = {}
World.__index = World

World.LANE = 2.6
World.SPAN = 34
World.OBS = 31
World.TICK = 0.05 -- one small step of the world
World.TICKS = 4 -- small steps per decision: the brain decides five times a second
World.R = 0.24
World.EDGE = 14 -- wander further than this along the road and you are lost

-- car, taxi, microbus, tuk-tuk, bus, motorbike: half width and half length
World.KIND = { CAR = 1, TAXI = 2, MICROBUS = 3, TUKTUK = 4, BUS = 5, MOTO = 6 }
World.HW = { 0.85, 0.85, 0.95, 0.62, 1.2, 0.35 }
World.HL = { 2.05, 2.1, 2.4, 1.3, 4.6, 1.0 }

-- every rule set is one honest attempt at "please cross the road"
World.RULES = {
	fear = { progress = 0.25, both = true, hit = -12, goal = 5, time = 0, pavement = 0 },
	nopave = { progress = 0, both = true, hit = -4, goal = 5, time = 0, pavement = -0.15 },
	final = { progress = 0.35, both = true, hit = -5, goal = 10, time = -0.02, pavement = 0 },
}

local STRIPS = { -1.6, -0.5, 0.6, 1.7, 2.8, 4.2, 6.0 }
local LANE, SPAN, R = World.LANE, World.SPAN, World.R
local abs, min, max, sin, cos, clamp, pi = math.abs, math.min, math.max, math.sin, math.cos, math.clamp, math.pi

local function pick(rng)
	local u = rng:NextNumber()
	if u < 0.45 then return 1 elseif u < 0.8 then return 2 elseif u < 0.95 then return 6 else return 5 end
end

--- streets: how many. each: Hamadas per street. The first `five` streets always have five lanes.
function World.new(rng, streets: number, each: number, rule: string, five: number?, spread: number?)
	local n = streets * each
	local self = setmetatable({
		rng = rng, n = n, each = each, rule = World.RULES[rule], five = five or 1, spread = spread or 7, limit = 30,
		streets = table.create(streets), of = table.create(n),
		px = table.create(n, 0), py = table.create(n, 0), yaw = table.create(n, 0), vel = table.create(n, 0),
		speed = table.create(n, 0), head = table.create(n, 0), t = table.create(n, 0), x0 = table.create(n, 0),
		hit = table.create(n, 0), born = table.create(n, 0), clock = 0, tick = 0,
	}, World)
	for s = 1, streets do
		self.streets[s] = { age = if s == 1 then 0 else rng:NextNumber(0, 50) }
		self:openStreet(s)
	end
	for i = 1, n do
		self.of[i] = (i - 1) // each + 1
		self:place(i)
	end
	return self
end

--- Fresh traffic. Every lane has its own speed; one microbus stops where it likes; one tuk-tuk may go the wrong way.
function World:openStreet(s: number, lanes: number?)
	local r, st = self.rng, self.streets[s]
	lanes = lanes or (if s <= self.five then 5 else r:NextInteger(1, 5))
	st.lanes, st.W, st.t, st.stop = lanes, lanes * LANE, 0, r:NextNumber(1, 6)
	local K, V, X0, A, F, P, Y = {}, {}, {}, {}, {}, {}, {}
	for L = 1, lanes do
		local sp, dir, y = r:NextNumber(3.5, 7.5), 1, -SPAN
		local only, count = nil, 5
		if L == 1 and lanes > 1 then
			only, count, sp = 3, 1, r:NextNumber(4.5, 7)
		elseif L == 4 and r:NextNumber() < 0.6 then
			only, count, dir, sp = 4, 2, -1, r:NextNumber(3, 5)
		end
		for c = 1, count do
			local gap = r:NextNumber(11, 27)
			y += if c == 1 then gap * r:NextNumber() else gap
			if L == 1 and lanes > 1 then y = r:NextNumber(-SPAN, -5) end
			if y < SPAN - 6 then -- leave room, so nobody overlaps when the lane wraps round
				table.insert(K, only or pick(r)); table.insert(V, sp * dir); table.insert(X0, (L - 0.5) * LANE)
				table.insert(A, r:NextNumber(0.05, 0.45)); table.insert(F, r:NextNumber(0.4, 1.1)); table.insert(P, r:NextNumber(0, 6.28)); table.insert(Y, y)
			end
		end
	end
	local m = #K
	st.count, st.kind, st.v, st.x0, st.amp, st.freq, st.phase, st.y = m, K, V, X0, A, F, P, Y
	st.x, st.now, st.serial = table.create(m, 0), table.create(m, 0), (st.serial or 0) + 1
	self:drive(st, 0)
end

function World:drive(st, dt: number)
	st.t += dt
	local t, y, x, now, v = st.t, st.y, st.x, st.now, st.v
	for j = 1, st.count do
		local s = v[j]
		if st.kind[j] == 3 and (t - st.stop) % 7 < 2.2 then s = 0 end -- the microbus: 2.2 s of standing still, no warning
		now[j] = s
		local q = y[j] + s * dt
		if q > SPAN + 3 then q -= 2 * SPAN + 6 elseif q < -SPAN - 3 then q += 2 * SPAN + 6 end
		y[j] = q
		x[j] = st.x0[j] + st.amp[j] * sin(st.freq[j] * t + st.phase[j])
	end
end

--- Put one Hamada back on the pavement.
function World:place(i: number)
	local r = self.rng
	self.px[i], self.py[i] = r:NextNumber(-1.7, -0.6), 0
	local k = (i - 1) % self.each
	self.py[i] = if self.each > 1 then (k / (self.each - 1) * 2 - 1) * self.spread + r:NextNumber(-0.25, 0.25) else r:NextNumber(-3, 3)
	self.yaw[i], self.vel[i], self.speed[i], self.head[i], self.t[i] = r:NextNumber(-0.4, 0.4), 0, 0, 0, 0
	self.x0[i], self.hit[i], self.born[i] = self.px[i], 0, self.clock
end

--- What Hamada i can see: for seven strips around him, how soon something arrives, whether it is there now, and whether it is standing still.
function World:look(i: number, out: { number }): { number }
	local st, px, py = self.streets[self.of[i]], self.px[i], self.py[i]
	local X, Y, V, K, HW, HL, n, o = st.x, st.y, st.now, st.kind, World.HW, World.HL, st.count, 0
	for s = 1, 7 do
		local sx, soon, near, block = px + STRIPS[s], 6, 6, 0
		for j = 1, n do
			local k = K[j]
			if abs(X[j] - sx) < HW[k] + 0.55 then
				local dy, v = Y[j] - py, V[j]
				local dist = max(abs(dy) - HL[k] - R, 0)
				if dist <= 0.15 then block = 1 end
				local toward = if dy > 0 then -v elseif dy < 0 then v else 0
				if toward > 0 then soon = min(soon, dist / max(toward, 0.3)) end
				if abs(v) < 0.1 then near = min(near, dist) end
			end
		end
		out[o + 1], out[o + 2], out[o + 3] = soon / 3, block, near / 3
		o += 3
	end
	local W = st.W
	out[22], out[23], out[24], out[25] = px / 5, (W - px) / 5, if px < 0 then 1 else 0, if px > W then 1 else 0
	out[26], out[27], out[28], out[29], out[30], out[31] = py / 5, sin(self.yaw[i]), cos(self.yaw[i]), self.vel[i], self.speed[i], self.head[i]
	return out
end

--- The brain's decision: how fast, and which way to face.
function World:decide(i: number, a: number, b: number)
	self.speed[i] += 0.5 * (clamp(0.9 + 1.4 * a, -0.9, 2.6) - self.speed[i])
	self.head[i] += 0.5 * (clamp(b, -1.6, 1.6) - self.head[i])
	self.x0[i] = clamp(self.px[i], -3, self.streets[self.of[i]].W + 0.4)
end

--- One small step for everybody.
function World:move()
	local dt = World.TICK
	self.clock += dt
	self.tick += 1
	for _, st in self.streets do self:drive(st, dt) end
	local PX, PY, YAW, VEL, HW, HL = self.px, self.py, self.yaw, self.vel, World.HW, World.HL
	for i = 1, self.n do
		if self.hit[i] ~= 0 then continue end
		local st, sp = self.streets[self.of[i]], self.speed[i]
		if abs(sp) < 0.15 then sp = 0 end
		local turn = (self.head[i] - YAW[i] + pi) % (2 * pi) - pi
		YAW[i] += clamp(turn, -0.35, 0.35)
		VEL[i] += (sp - VEL[i]) * 0.3
		local x, y = PX[i] + dt * VEL[i] * cos(YAW[i]), PY[i] + dt * VEL[i] * sin(YAW[i])
		PX[i], PY[i] = x, y
		if x > -0.9 and x < st.W + 0.9 then
			local X, Y, K = st.x, st.y, st.kind
			for j = 1, st.count do
				local k = K[j]
				if abs(X[j] - x) < HW[k] + R * 0.8 and abs(Y[j] - y) < HL[k] + R * 0.8 then self.hit[i] = j; break end
			end
		end
	end
end

--- After a decision has played out: points for Hamada i, and how his attempt ended ("hit", "crossed", "lost", "late") if it did.
function World:judge(i: number): (number, string?)
	local W, rule, x = self.streets[self.of[i]].W, self.rule, self.px[i]
	self.t[i] += World.TICK * World.TICKS
	local dx = clamp(x, -3, W + 0.4) - self.x0[i]
	local pts = rule.progress * (if rule.both then dx else max(dx, 0)) + rule.time + (if x < 0 then rule.pavement else 0)
	if self.hit[i] ~= 0 then return pts + rule.hit, "hit" end
	if x > W + 0.35 then return pts + rule.goal, "crossed" end
	if abs(self.py[i]) > World.EDGE or x < -4 then return pts - 1, "lost" end
	if self.t[i] >= self.limit then return pts, "late" end
	return pts, nil
end

return World
