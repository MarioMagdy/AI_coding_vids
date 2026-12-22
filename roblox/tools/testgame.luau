--[[
	Plays the game without Roblox: runs both real scripts against a stand-in, draws a few hundred frames, presses every button and key,
	and trains live for a few batches. Lune checks every class, property and enum name against Roblox's own list, so a typo fails here.
	What it cannot check: how it looks, how fast it runs, and anything only the real engine does.
]]
local roblox, fs, serde, task = require("@lune/roblox"), require("@lune/fs"), require("@lune/serde"), require("@lune/task")
local robloxish = require("./robloxish")
local Instance, Enum = roblox.Instance, roblox.Enum
local signals = {} -- a list, because Lune hands out a new wrapper for the same object every time
local function signal(owner, name)
	local s
	for _, q in signals do if q.name == name and q.owner == owner then s = q; break end end
	if not s then
		local list = {}
		s = { name = name, owner = owner, list = list, Connect = function(_, f) table.insert(list, f) end, fire = function(...) for _, f in list do task.spawn(f, ...) end end }
		table.insert(signals, s)
	end
	return s
end
for class, names in { RunService = { "RenderStepped", "Heartbeat" }, UserInputService = { "InputBegan" }, RemoteEvent = { "OnServerEvent", "OnClientEvent" }, GuiButton = { "Activated" } } do
	for _, n in names do roblox.implementProperty(class, n, function(self) return signal(self, n) end) end
end
local me
roblox.implementMethod("Instance", "WaitForChild", function(self, name) return assert(self:FindFirstChild(name), name .. " is missing in " .. self.Name) end)
roblox.implementMethod("StarterGui", "SetCoreGuiEnabled", function() end)
roblox.implementMethod("RunService", "IsStudio", function() return true end)
local moved = 0
roblox.implementMethod("WorldRoot", "BulkMoveTo", function(_, parts, frames)
	assert(#parts == #frames, "parts and positions do not match")
	moved += #parts
end)
local sent = 0
roblox.implementMethod("RemoteEvent", "FireServer", function(self, ...) signal(self, "OnServerEvent").fire(me, ...) end)
roblox.implementMethod("RemoteEvent", "FireClient", function(self, _, ...) sent += 1; signal(self, "OnClientEvent").fire(...) end)

local game = Instance.new("DataModel")
local workspace, players = game:GetService("Workspace"), game:GetService("Players")
local camera = Instance.new("Camera"); camera.Parent = workspace; workspace.CurrentCamera = camera
me = Instance.new("Player"); me.Name = "Tester"; me.Parent = players; players.LocalPlayer = me
local pg = Instance.new("PlayerGui"); pg.Name = "PlayerGui"; pg.Parent = me
local shared = Instance.new("Folder"); shared.Name = "Hamada"; shared.Parent = game:GetService("ReplicatedStorage")
local wire = Instance.new("RemoteEvent"); wire.Name = "Wire"; wire.Parent = shared
local brains = serde.decode("json", fs.readFile("code/Brains.json"))
require("./Train_server")(game, workspace, task, brains, robloxish.Random)
require("./Game_client")(game, workspace, task, brains, robloxish.Random)
local draw, keys = signal(game:GetService("RunService"), "RenderStepped"), signal(game:GetService("UserInputService"), "InputBegan")
local function play(seconds) for _ = 1, seconds * 60 do draw.fire(1 / 60) end end
local function texts()
	local t = {}
	for _, l in pg:GetDescendants() do if l:IsA("TextLabel") and l.Text ~= "" and l.Parent.ClassName ~= "BillboardGui" then table.insert(t, l.Text) end end
	return table.concat(t, " | ")
end
local t0 = os.clock()
play(8)
print("frames drawn at", math.floor(480 / (os.clock() - t0)), "per second; parts moved per frame", moved // 480)
print(texts())
local buttons = {}
for _, b in pg:GetDescendants() do if b.ClassName == "TextButton" then table.insert(buttons, b) end end
for _, b in buttons do
	if b.Text ~= "TRAIN LIVE" then 
		signal(b, "Activated").fire(); play(3)
		local badge = string.match(texts(), "BATCH (%d+)")
		print("pressed", b.Text, "-> BATCH", badge)
		assert(badge == string.match(b.Text, "%d+$"), "the button did not change the batch")
	end
end
for _, k in { "One", "Two", "Three", "Four", "Five", "Six", "H", "H", "J", "J", "P", "P", "L", "L" } do keys.fire({ KeyCode = Enum.KeyCode[k] }, false); play(0.2) end
print("keys fine; training live for 40 seconds")
sent = 0
for _, b in buttons do if b.Text == "TRAIN LIVE" then signal(b, "Activated").fire() end end
local stop = os.clock() + 40
while os.clock() < stop do play(1 / 60); task.wait(0.03) end
print("brains received:", sent, "| on screen: BATCH", string.match(texts(), "BATCH (%d+)"))
assert(sent >= 3 and tonumber(string.match(texts(), "BATCH (%d+)")) == sent, "live training does not reach the screen")
wire:FireServer("stop", "final")
task.wait(0.5)
print("GAME TEST PASSED")
require("@lune/process").exit(0)
