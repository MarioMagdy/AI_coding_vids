--[[
	Everything you see: the street, the crowd, the chat, the player list and the buttons.

	Keys: 1-6 cameras, H hides the buttons for filming, J hides everything, P pauses, L slow motion, T trains from zero.
]]
local Players, RunService, Lighting = game:GetService("Players"), game:GetService("RunService"), game:GetService("Lighting")
local Input, StarterGui = game:GetService("UserInputService"), game:GetService("StarterGui")
local Shared = game:GetService("ReplicatedStorage"):WaitForChild("Hamada")
local nano = require(game:GetService("ReplicatedStorage"):WaitForChild("Nano"))
local World = require(Shared:WaitForChild("World"))
local Learner = require(Shared:WaitForChild("Learner"))
local Show = require(Shared:WaitForChild("Show"))
local Build = require(Shared:WaitForChild("Build"))
local Saved = require(Shared:WaitForChild("Brains"))
local wire = Shared:WaitForChild("Wire") :: RemoteEvent

local EACH = 20
local preview = workspace:FindFirstChild("StreetPreview") -- only there so the place is not empty in the editor
if preview then preview:Destroy() end
for _, t in { Enum.CoreGuiType.PlayerList, Enum.CoreGuiType.Chat, Enum.CoreGuiType.Backpack, Enum.CoreGuiType.Health } do
	pcall(function() StarterGui:SetCoreGuiEnabled(t, false) end)
end
Lighting.ClockTime, Lighting.Brightness, Lighting.GlobalShadows = 14.2, 3, true
Lighting.Ambient, Lighting.OutdoorAmbient = Color3.fromRGB(120, 116, 110), Color3.fromRGB(150, 146, 140)

-- ------------------------------------------------------------------ the screen
local gui = Instance.new("ScreenGui")
gui.Name, gui.ResetOnSpawn, gui.IgnoreGuiInset = "Hamada", false, true
gui.Parent = Players.LocalPlayer:WaitForChild("PlayerGui")
local DARK, FONT, BOLD = Color3.fromRGB(18, 18, 22), Enum.Font.GothamMedium, Enum.Font.GothamBold

local function panel(size, pos, anchor)
	local f = Instance.new("Frame")
	f.Size, f.Position, f.AnchorPoint = size, pos, anchor or Vector2.new(0, 0)
	f.BackgroundColor3, f.BackgroundTransparency, f.BorderSizePixel = DARK, 0.45, 0
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 10)
	c.Parent = f
	f.Parent = gui
	return f
end
local function words(parent, text, size, pos, dim, color, align)
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency, l.Font, l.TextSize, l.Text, l.TextColor3 = 1, FONT, size, text, color or Color3.new(1, 1, 1)
	l.Position, l.Size, l.TextXAlignment = pos, dim, align or Enum.TextXAlignment.Left
	l.Parent = parent
	return l
end

local chat = panel(UDim2.fromOffset(430, 206), UDim2.fromOffset(16, 60))
local lines = {}
for i = 1, 7 do
	lines[i] = words(chat, "", 17, UDim2.new(0, 14, 0, 6 + (i - 1) * 28), UDim2.new(1, -24, 0, 28))
	lines[i].RichText = true
	lines[i].TextTruncate = Enum.TextTruncate.AtEnd
end
local TINT = { "#ff6b5e", "#6fc3ff", "#7be07b", "#ffcf4a", "#d59bff", "#ff9f4a", "#6fe0d0", "#ff9bcb" }
local history = {}
local function say(kind, name, text)
	local last = history[#history]
	if kind == "oof" and last and last.kind == "oof" and os.clock() - last.at < 0.5 then -- many oofs at once become one line
		last.n += 1
		last.at = os.clock()
		last.text = ("%s and %d other%s met %s"):format(last.name, last.n - 1, if last.n > 2 then "s" else "", string.split(text, " met ")[2])
	else
		table.insert(history, { kind = kind, name = name, text = text, n = 1, at = os.clock() })
		if #history > 7 then table.remove(history, 1) end
	end
	for i = 1, 7 do
		local h = history[i]
		if not h then
			lines[i].Text = ""
		elseif h.kind == "chat" then
			local sum = 0
			for _, b in { string.byte(h.name, 1, -1) } do sum += b end
			lines[i].Text = ('<font color="%s"><b>%s:</b></font> %s'):format(TINT[sum % 8 + 1], h.name, h.text)
		else
			lines[i].Text = ('<font color="%s">%s</font>'):format(if h.kind == "oof" then "#ff9b90" elseif h.kind == "won" then "#8df09a" else "#c9c9d2", h.text)
		end
	end
end

local board = panel(UDim2.fromOffset(330, 206), UDim2.new(1, -16, 0, 60), Vector2.new(1, 0))
local rows = {}
for i = 1, 7 do
	local y, grey = 6 + (i - 1) * 28, if i == 1 then Color3.fromRGB(200, 200, 210) else nil
	rows[i] = { words(board, if i == 1 then "People" else "", 16, UDim2.new(0, 14, 0, y), UDim2.new(0, 170, 0, 28), grey), words(board, if i == 1 then "Koshary" else "", 16, UDim2.new(1, -164, 0, y), UDim2.new(0, 80, 0, 28), grey, Enum.TextXAlignment.Right), words(board, if i == 1 then "Oofs" else "", 16, UDim2.new(1, -74, 0, y), UDim2.new(0, 60, 0, 28), grey, Enum.TextXAlignment.Right) }
end
local badge = panel(UDim2.fromOffset(300, 56), UDim2.new(0.5, 0, 0, 60), Vector2.new(0.5, 0))
badge.BackgroundColor3, badge.BackgroundTransparency = Color3.fromRGB(31, 100, 200), 0
local badgeText = words(badge, "BATCH 1", 30, UDim2.new(0, 0, 0, 0), UDim2.new(1, 0, 1, 0), nil, Enum.TextXAlignment.Center)
badgeText.Font = Enum.Font.GothamBlack
local note = words(gui, "", 18, UDim2.new(0.5, -300, 0, 120), UDim2.fromOffset(600, 26), nil, Enum.TextXAlignment.Center)
note.TextStrokeTransparency = 0.3

local bar = panel(UDim2.new(0, 1180, 0, 48), UDim2.new(0.5, 0, 1, -16), Vector2.new(0.5, 1))
local list = Instance.new("UIListLayout")
list.FillDirection, list.Padding, list.HorizontalAlignment, list.VerticalAlignment = Enum.FillDirection.Horizontal, UDim.new(0, 6), Enum.HorizontalAlignment.Center, Enum.VerticalAlignment.Center
list.Parent = bar
local function button(text, width, color, action)
	local b = Instance.new("TextButton")
	b.Size, b.Text, b.Font, b.TextSize, b.TextColor3, b.BackgroundColor3, b.BorderSizePixel = UDim2.fromOffset(width, 34), text, BOLD, 15, Color3.new(1, 1, 1), color, 0
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, 8)
	c.Parent = b
	b.Parent = bar
	b.Activated:Connect(action)
	return b
end

-- ------------------------------------------------------------------ the street
local stage = Instance.new("Folder")
stage.Name = "Stage"
stage.Parent = workspace
local rng = Random.new()
local world = World.new(rng, 1, EACH, "final", 1)
world.limit = 60
local show = Show.new(stage, world, Random.new(), { say = say })
local tags = {}
for _, a in show.who do -- a name over every head, like any Roblox game
	local b = Instance.new("BillboardGui")
	b.Size, b.StudsOffset, b.MaxDistance = UDim2.fromOffset(160, 22), Vector3.new(0, 2.4, 0), 120
	local l = words(b, a.name, 15, UDim2.new(), UDim2.fromScale(1, 1), nil, Enum.TextXAlignment.Center)
	l.TextStrokeTransparency = 0.4
	b.Parent = a.body.pieces.head[1][1]
	table.insert(tags, b)
end

local brain, noise, raw = nil, { -1, -1 }, {}
local function wear(saved, rule, label, info)
	brain, noise = Learner.load(nano, saved), { math.exp(saved.noise[1]), math.exp(saved.noise[2]) }
	badgeText.Text, note.Text = label, info
end
local function replay(rule, i)
	wire:FireServer("stop", rule)
	local set = Saved[rule]
	local saved = set.brains[i]
	wear(saved, rule, "BATCH " .. saved.batch, if rule == "fear" then "Rule: getting hit costs 12 points" else ("%d%% made it across in practice"):format(math.floor(100 * (set.crossed[tostring(saved.batch)] or 0) + 0.5)))
	for i2 = 1, world.n do world:place(i2) end
end
local function train(rule)
	badgeText.Text, note.Text = "BATCH 1", "Training from zero, right now"
	wire:FireServer("train", rule)
end
wire.OnClientEvent:Connect(function(what, rule, saved, crossed)
	if what == "brain" then wear(saved, rule, "BATCH " .. saved.batch, if saved.batch == 1 then "Training from zero, right now" else ("Training live: %d%% made it across"):format(math.floor(100 * crossed + 0.5))) end
end)

local BLUE, RED, GREEN = Color3.fromRGB(31, 100, 200), Color3.fromRGB(190, 50, 40), Color3.fromRGB(30, 130, 70)
for i, b in Saved.final.brains do button("Batch " .. b.batch, 84, BLUE, function() replay("final", i) end) end
for i, b in Saved.fear.brains do if b.batch >= 20 then button("Rule 1: " .. b.batch, 84, RED, function() replay("fear", i) end) end end
button("TRAIN LIVE", 110, GREEN, function() train("final") end)

-- ------------------------------------------------------------------ cameras, in metres like everything else
local W = world.streets[1].W
local SHOTS = {
	{ pos = { 10.5, -6.5, 3.4 }, at = { 1.2, 0.6, 0.8 }, fov = 42 }, -- from the middle of the road
	{ pos = { -2.6, -13, 5.2 }, at = { 7, 4, 0.6 }, fov = 45 }, -- the whole street
	{ pos = { 4.2, -11, 3.2 }, at = { -1.4, 0, 0.8 }, fov = 36 }, -- along the kerb
	{ pos = { W + 1.6, -7.4, 2.6 }, at = { W - 3, 1, 0.6 }, fov = 40 }, -- the last lane
	{ pos = { 3.4, 5.6, 1.7 }, at = { -2.4, 5.6, 1.1 }, fov = 32 }, -- the judges
	{ pos = { W / 2, -26, 17 }, at = { W / 2, 0, 0 }, fov = 40 }, -- from above
}
local eye, target, fov = nil, nil, 42
local shotNow = SHOTS[1]
local slow, paused, wins = 1, false, 0

Input.InputBegan:Connect(function(key, typed)
	if typed then return end
	local n = key.KeyCode.Value - Enum.KeyCode.One.Value + 1
	if SHOTS[n] then shotNow = SHOTS[n]; eye = nil
	elseif key.KeyCode == Enum.KeyCode.H then bar.Visible = not bar.Visible
	elseif key.KeyCode == Enum.KeyCode.J then
		gui.Enabled = not gui.Enabled
		for _, b in tags do b.Enabled = gui.Enabled end
	elseif key.KeyCode == Enum.KeyCode.P then paused = not paused
	elseif key.KeyCode == Enum.KeyCode.L then slow = if slow == 1 then 0.3 else 1
	elseif key.KeyCode == Enum.KeyCode.T then train("final") end
end)

-- ------------------------------------------------------------------ the loop
replay("final", 1)
local owed, count = 0, 0
local parts, frames, n = {}, {}, 0
local function move(group, cf)
	for _, q in group do
		n += 1
		parts[n], frames[n] = q[1], cf * q[2]
	end
end

local function step()
	if count % World.TICKS == 0 then
		if count > 0 then
			for i = 1, world.n do
				local _, how = world:judge(i)
				if how then
					show:ended(i, how)
					world:place(i)
				end
			end
			world.streets[1].age += 0.2
			if world.streets[1].age > 90 then world.streets[1].age = 0; world:openStreet(1) end
		end
		for i = 1, world.n do
			local a = brain(world:look(i, raw))
			world:decide(i, a[1] + noise[1] * nano.Config.gaussian(), a[2] + noise[2] * nano.Config.gaussian())
		end
	end
	count += 1
	world:move()
	show:snap()
end

local function listPeople()
	local order = {}
	for i, a in show.who do order[i] = { a.name, show.wins[i], show.oofs[i] } end
	table.sort(order, function(p, q) return if p[2] ~= q[2] then p[2] > q[2] else p[3] > q[3] end)
	for r = 2, 7 do for c = 1, 3 do rows[r][c].Text = tostring(order[r - 1][c]) end end
end

-- the judges only wake up for a really good crash, or for koshary
local cardsLeft, seenOofs, seenWins = 0, 0, 0
local function judges(dt)
	local oofs, won = 0, 0
	for i = 1, EACH do oofs += show.oofs[i]; won += show.wins[i] end
	local marks = nil
	if cardsLeft <= 0 then
		if won > seenWins then marks = { 10, 10, 3 } elseif oofs - seenOofs >= 6 then marks = { 9, 8, 2 } end
		if marks then cardsLeft = 4 end
		seenOofs, seenWins = seenOofs + (oofs - seenOofs) * (if marks then 1 else math.clamp(dt, 0, 1)), won
	end
	cardsLeft -= dt
	for k, j in show.street.judges do
		local up = cardsLeft > 0 and cardsLeft < 4 - k * 0.35
		if marks then for _, g in j.card:GetChildren() do g.TextLabel.Text = tostring(marks[k]) end end
		j.card.Transparency = if up then 0 else 1
		for _, g in j.card:GetChildren() do g.Enabled = up end
	end
end

local tick = 0
RunService.RenderStepped:Connect(function(real)
	local dt = if paused then 0 else math.min(real, 0.1) * slow
	owed += dt
	while owed >= World.TICK do owed -= World.TICK; step() end
	n = 0
	show:render(owed / World.TICK, dt, move)
	for k = #parts, n + 1, -1 do parts[k], frames[k] = nil, nil end
	workspace:BulkMoveTo(parts, frames, Enum.BulkMoveMode.FireCFrameChanged)
	judges(dt)
	tick += 1
	if tick % 15 == 0 then listPeople() end
	local camera = workspace.CurrentCamera
	camera.CameraType = Enum.CameraType.Scriptable
	local p, a = Build.at(shotNow.pos[1], shotNow.pos[2], shotNow.pos[3]), Build.at(shotNow.at[1], shotNow.at[2], shotNow.at[3])
	eye, target, fov = if eye then eye:Lerp(p, 0.12) else p, if eye and target then target:Lerp(a, 0.12) else a, shotNow.fov
	camera.FieldOfView = fov
	camera.CFrame = CFrame.lookAt(eye, target)
end)
