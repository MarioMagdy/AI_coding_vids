--!native
--[[
	Film a trained crowd.   film <shot.json> <out folder>
	shot: { name, brains (json from train), batch, seconds, seed, warm, speed = { {seconds, speed}, ... }, noise, pick }
	Writes <name>.json (every part of the set, the groups, the chat) and <name>.bin (where each group is, 30 times a second).
]]
local process, fs, serde = require("@lune/process"), require("@lune/fs"), require("@lune/serde")
local roblox = require("@lune/roblox")
local nano, World, Learner, Show, robloxish = require("./nano/main"), require("./World"), require("./Learner"), require("./Show"), require("./robloxish")
local shot, out = serde.decode("json", fs.readFile(process.args[1])), process.args[2]
local saved
for _, b in serde.decode("json", fs.readFile(shot.brains)).brains do if b.batch == shot.batch then saved = b end end
assert(saved, "no brain saved at batch " .. tostring(shot.batch))
local brain, rng = Learner.load(nano, saved), robloxish.Random.new(shot.seed)
nano.Config.seed(shot.seed + 5)
local world = World.new(rng, 1, shot.each or 20, "final", 1)
local place = roblox.Instance.new("Model")
local events, time, on, stats = {}, 0, false, { hit = 0, crossed = 0, lost = 0, late = 0 }
local show = Show.new(place, world, robloxish.Random.new(shot.seed + 9), { say = function(kind, name, text) if on then table.insert(events, { t = time, kind = kind, name = name, text = text }) end end })
world.limit = 1e9 -- nobody is told to hurry on camera
local raw, e1, e2 = {}, math.exp(saved.noise[1]), math.exp(saved.noise[2])
local function decide()
	for i = 1, world.n do
		local a = brain(world:look(i, raw))
		local k = if shot.noise == false then 0 else 1 -- while practising, he also tries random things
		world:decide(i, a[1] + k * e1 * nano.Config.gaussian(), a[2] + k * e2 * nano.Config.gaussian())
	end
end
local count, waves = 0, {}
local function advance()
	if count % World.TICKS == 0 then
		if count > 0 then
			for i = 1, world.n do
				local _, how = world:judge(i)
				if how then
					if on then stats[how] += 1 end
					show:ended(i, how)
					world:place(i)
				end
			end
		end
		decide()
	end
	count += 1
	world:move()
	show:snap()
end
for _ = 1, math.floor((shot.warm or 0) / World.TICK) do advance() end

-- extras: Hamadas who only stand there. { name, x, y, turn }
local names, Build = {}, require("./Build")
for _, q in shot.stand or {} do
	local S = Build.S
	Build.freeze(Build.hamada(place, q[1]), roblox.CFrame.new(q[2] * S, 0.45, -q[3] * S) * roblox.CFrame.Angles(0, q[4] - math.pi / 2, 0), { armL = q[5] or 0, armR = q[5] or 0 })
	table.insert(names, { name = q[1], fixed = { q[2] * S, 7, -q[3] * S } })
end

-- number every moving group, and remember every still part
local ids, groups, parts, index = {}, {}, {}, {}
local function shapeOf(p) return p.Shape.Name end
for _, p in place:GetDescendants() do
	if p.ClassName ~= "Part" then continue end
	local c, texts = { p.CFrame:GetComponents() }, nil
	for _, g in p:GetChildren() do
		local l = g:FindFirstChildOfClass("TextLabel")
		texts = texts or {}
		table.insert(texts, { face = g.Face.Name, text = l.Text, fg = l.TextColor3:ToHex(), bg = if l.BackgroundTransparency < 1 then l.BackgroundColor3:ToHex() else nil })
	end
	table.insert(parts, { s = { p.Size.X, p.Size.Y, p.Size.Z }, c = c, col = p.Color:ToHex(), mat = p.Material.Name, shape = shapeOf(p), clear = p.Transparency, shadow = p.CastShadow, text = texts, name = p.Name })
	index[p] = #parts
end
local frames, flat = math.floor(shot.seconds * 30 + 0.5), {}
local function id(group)
	local g = ids[group]
	if not g then
		local list = {}
		for _, q in group do local o = if typeof(q[2]) == "CFrame" then { q[2]:GetComponents() } else { q[2].X } ; table.insert(list, { index[q[1]] - 1, o }) end
		table.insert(groups, list); g = #groups; ids[group] = g
	end
	return g
end
local world_t, sim, first = 0, 0, true
on = true
local record = {}
for f = 1, frames do
	local speed, left = 1, (f - 1) / 30
	for _, q in shot.speed or {} do if left < q[1] then speed = q[2]; break end; left -= q[1] end
	time = (f - 1) / 30
	local dt = speed / 30
	sim += dt
	while sim >= World.TICK do advance(); sim -= World.TICK end
	local row = {}
	show:render(sim / World.TICK, dt, function(group, cf) row[id(group)] = cf end)
	record[f] = row
end
local G, last = #groups, {}
local b = buffer.create(frames * G * 48)
for f = 1, frames do
	for g = 1, G do
		local cf = record[f][g] or last[g] or roblox.CFrame.new(0, -500, 0)
		last[g] = cf
		local at = ((f - 1) * G + g - 1) * 48
		for k, v in { cf:GetComponents() } do buffer.writef32(b, at + (k - 1) * 4, v) end
	end
end
local people = {}
for i, a in show.who do people[i] = { name = a.name, head = ids[a.body.pieces.head] - 1, oofs = show.oofs[i], wins = show.wins[i] } end
for _, q in names do table.insert(people, q) end
fs.writeFile(out .. "/" .. shot.name .. ".bin", buffer.tostring(b))
fs.writeFile(out .. "/" .. shot.name .. ".json", serde.encode("json", { parts = parts, groups = groups, cars = #show.cars, frames = frames, events = events, people = people, W = world.streets[1].W }))
print(shot.name, frames .. " frames", #parts .. " parts", G .. " groups", "hit " .. stats.hit, "crossed " .. stats.crossed, "lost " .. stats.lost, #events .. " chat lines")
