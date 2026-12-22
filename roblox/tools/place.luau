--[[
	Finish the place file Rojo made: put the street in the editor view and point the camera at it.   place <in.rbxl> <out.rbxl>
	The game removes this copy when it starts and builds its own, so the street in the editor is only for looking.
]]
local process, fs, roblox = require("@lune/process"), require("@lune/fs"), require("@lune/roblox")
local Build = require("./Build")
local game = roblox.deserializePlace(fs.readFile(process.args[1]))
local workspace = game:GetService("Workspace")
local m = roblox.Instance.new("Model")
m.Name = "StreetPreview"
Build.street(m, 13, 5)
for i = 1, 6 do Build.freeze(Build.hamada(m, "Hamada_0" .. i), roblox.CFrame.new(-1 * 5, 0.45, (i * 1.1 - 3.6) * -5) * roblox.CFrame.Angles(0, -math.pi / 2, 0)) end
for j, q in { { 3, 1.3, -9 }, { 2, 3.9, 3 }, { 1, 6.5, -4 }, { 4, 9.1, 8 }, { 5, 11.7, -14 } } do
	for _, p in Build.vehicle(m, q[1], j).parts do p[1].CFrame = roblox.CFrame.new(q[2] * 5, 0, -q[3] * 5) * p[2] end
end
m.Parent = workspace
local cam = workspace:FindFirstChildOfClass("Camera") or roblox.Instance.new("Camera")
cam.CFrame = roblox.CFrame.lookAt(Build.at(-2.6, -13, 6), Build.at(7, 4, 0.6))
cam.Parent = workspace
workspace.CurrentCamera = cam
fs.writeFile(process.args[2], roblox.serializePlace(game))
local n, scripts = 0, {}
for _, d in game:GetDescendants() do
	if d:IsA("BasePart") then n += 1 elseif d:IsA("LuaSourceContainer") then table.insert(scripts, d.ClassName .. " " .. d.Name) end
end
print(n .. " parts, " .. #scripts .. " scripts:", table.concat(scripts, ", "))
