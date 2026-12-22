--[[
	Trains a crowd from zero while the game is running. It lives on the server because Roblox runs heavy number work faster there.
	After every batch the new brain is sent to the screen, so what you watch is always the newest one.
]]
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Hamada")
local nano = require(game:GetService("ReplicatedStorage"):WaitForChild("Nano"))
local World = require(Shared:WaitForChild("World"))
local Learner = require(Shared:WaitForChild("Learner"))
local wire = Shared:WaitForChild("Wire") :: RemoteEvent
local RunService = game:GetService("RunService")

local BUDGET = 0.02 -- seconds of work before letting the server breathe
local run = 0

wire.OnServerEvent:Connect(function(player, what, rule)
	run += 1
	local me = run
	if what ~= "train" or not World.RULES[rule] then return end
	if not RunService:IsStudio() and game.CreatorId ~= player.UserId then return end -- only the owner may keep the server busy
	local started = os.clock()
	local function rest()
		if os.clock() - started > BUDGET then
			task.wait()
			started = os.clock()
		end
	end
	local rng = Random.new()
	local world = World.new(rng, 12, 20, rule, 3)
	local L = Learner.new(nano, world, { minibatch = 256, epochs = 2 })
	wire:FireClient(player, "brain", rule, L:save(), 0)
	while run == me and player.Parent do
		while not L:full() do
			L:act(); rest()
			for _ = 1, World.TICKS do world:move() end
			L:reward(); rest()
			for s, st in world.streets do
				st.age += 0.2
				if st.age > 70 then st.age = 0; world:openStreet(s) end
			end
		end
		local report = L:learn(rest)
		if run == me then wire:FireClient(player, "brain", rule, L:save(), report.crossed) end
	end
end)
