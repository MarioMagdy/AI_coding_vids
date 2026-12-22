--!native
-- Train a crowd with the exact code that runs in the game.   train <rule> <batches> <seed> <out.json> [batches to keep, comma separated] [streets five minibatch epochs]
local process, fs, serde, stdio = require("@lune/process"), require("@lune/fs"), require("@lune/serde"), require("@lune/stdio")
local nano, World, Learner, robloxish = require("./nano/main"), require("./World"), require("./Learner"), require("./robloxish")
local rule, batches, seed, out, keep = process.args[1], tonumber(process.args[2]) :: number, tonumber(process.args[3]) :: number, process.args[4], process.args[5] or "1"
nano.Config.seed(seed)
local a = {}
for k = 6, 9 do a[k] = tonumber(process.args[k] or "") end
local world = World.new(robloxish.Random.new(seed + 1), a[6] or 16, 20, rule, a[7] or 4)
local L = Learner.new(nano, world, { minibatch = a[8], epochs = a[9] })
local want, saved, log = {}, {}, {}
for b in string.gmatch(keep, "%d+") do want[tonumber(b)] = true end
local t0 = os.clock()
for b = 1, batches do
	if want[b] then table.insert(saved, L:save()) end
	local t1 = os.clock()
	while not L:full() do
		L:act()
		for _ = 1, World.TICKS do world:move() end
		L:reward()
		for s, st in world.streets do -- change the traffic now and then, so he learns traffic and not one street
			st.age += 0.2
			if st.age > 70 then st.age = 0; world:openStreet(s) end
		end
	end
	local t2 = os.clock()
	local r = L:learn()
	table.insert(log, r)
	if b <= 3 or b % 10 == 0 then print(string.format("batch %3d  crossed %4.1f%% (five lanes %4.1f%%)  hit %4.1f%%  ended %4d (late %d lost %d)  tries %6d  kl %.4f  play %.1fs learn %.1fs  total %.0fs", b, r.crossed * 100, r.five * 100, r.hit * 100, r.ended, r.late, r.lost, r.tries, r.kl, t2 - t1, os.clock() - t2, os.clock() - t0)) end
end
if want[batches + 1] or keep == "last" then table.insert(saved, L:save()) end
fs.writeFile(out, serde.encode("json", { rule = rule, seed = seed, log = log, brains = saved }))
