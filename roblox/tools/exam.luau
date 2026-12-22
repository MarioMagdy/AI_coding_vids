--!native
-- Final exam: every saved brain on new five-lane streets it never practised on. First attempts only.   exam <brains.json> <streets> <seconds>
local process, fs, serde = require("@lune/process"), require("@lune/fs"), require("@lune/serde")
local nano, World, Learner, robloxish = require("./nano/main"), require("./World"), require("./Learner"), require("./robloxish")
local set, streets, seconds = serde.decode("json", fs.readFile(process.args[1])), tonumber(process.args[2]) :: number, tonumber(process.args[3]) :: number
for _, saved in set.brains do
	for _, noise in { 0, 1 } do
		local brain, raw = Learner.load(nano, saved), {}
		local e1, e2 = math.exp(saved.noise[1]) * noise, math.exp(saved.noise[2]) * noise
		nano.Config.seed(99)
		local world = World.new(robloxish.Random.new(777), streets, 20, set.rule, streets)
		local first, n, per = {}, { hit = 0, crossed = 0, lost = 0, late = 0, none = 0 }, table.create(streets, 0)
		for _ = 1, seconds * 5 do
			for i = 1, world.n do
				if first[i] then continue end
				local a = brain(world:look(i, raw))
				world:decide(i, a[1] + e1 * nano.Config.gaussian(), a[2] + e2 * nano.Config.gaussian())
			end
			for _ = 1, World.TICKS do world:move() end
			for i = 1, world.n do
				if first[i] then continue end
				local _, how = world:judge(i)
				if how then first[i] = how; n[how] += 1; if how == "crossed" then per[world.of[i]] += 1 end end
			end
		end
		table.sort(per)
		print(string.format("batch %3d %s: crossed %4.1f%%  hit %4.1f%%  lost %4.1f%%  still there %4.1f%% | per street of 20: worst %d, middle %d, best %d", saved.batch, if noise == 0 then "careful " else "exploring", n.crossed / world.n * 100, n.hit / world.n * 100, n.lost / world.n * 100, (world.n - n.crossed - n.hit - n.lost) / world.n * 100, per[1], per[streets // 2 + 1], per[streets]))
	end
end
