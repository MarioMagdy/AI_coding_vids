--[[
	Builds everything you can see, out of plain Roblox parts: no meshes, no uploads, nothing to buy.
	Positions are given in metres like in World (x across the road, y along it, z up); one metre is five studs.
]]
local Build = {}
local S = 5
Build.S = S

local rgb = Color3.fromRGB
local C = {
	teal = rgb(64, 190, 160), orange = rgb(242, 84, 40), black = rgb(27, 20, 18), white = rgb(245, 243, 238), road = rgb(92, 90, 92), pave = rgb(206, 198, 180),
	red = rgb(200, 30, 30), yellow = rgb(255, 208, 40), green = rgb(24, 110, 56), wood = rgb(124, 72, 40), glass = rgb(40, 52, 60), skin = rgb(190, 120, 80), grey = rgb(130, 136, 134), blue = rgb(30, 100, 200),
}
Build.C = C

--- Metres to a Roblox position.
function Build.at(x: number, y: number, z: number): Vector3 return Vector3.new(x * S, z * S, -y * S) end

type Look = { mat: any?, shape: string?, turn: CFrame?, clear: number?, name: string?, shadow: boolean? }
--- One part. w, d, h = size across the road, along the road, and up, in metres; x, y, z = its centre.
local function box(parent, w, d, h, x, y, z, color, look: Look?)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	p.Size = Vector3.new(w * S, h * S, d * S)
	p.CFrame = CFrame.new(x * S, z * S, -y * S)
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if look then
		if look.mat then p.Material = Enum.Material[look.mat] end
		if look.shape then p.Shape = Enum.PartType[look.shape] end
		if look.turn then p.CFrame *= look.turn end
		if look.clear then p.Transparency = look.clear end
		if look.name then p.Name = look.name end
		if look.shadow == false then p.CastShadow = false end
	end
	p.Parent = parent
	return p
end
Build.box = box

local function model(parent, name: string)
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

--- Writing on one face of a part.
local function sign(p, face: string, text: string, fg, bg)
	local g = Instance.new("SurfaceGui")
	g.Face, g.SizingMode, g.PixelsPerStud = Enum.NormalId[face], Enum.SurfaceGuiSizingMode.PixelsPerStud, 40
	local t = Instance.new("TextLabel")
	t.Size, t.BackgroundColor3, t.BackgroundTransparency, t.BorderSizePixel = UDim2.new(1, 0, 1, 0), bg or C.white, if bg then 0 else 1, 0
	t.Text, t.TextColor3, t.TextScaled, t.FontFace = text, fg, true, Font.fromEnum(Enum.Font.GothamBlack)
	t.Parent = g
	g.Parent = p
	return p
end
Build.sign = sign
local UP = CFrame.Angles(0, 0, math.pi / 2) -- a Roblox cylinder lies on its side; this stands it up
local ACROSS = CFrame.new()
local ALONG = CFrame.Angles(0, math.pi / 2, 0)

-- ------------------------------------------------------------------ people
--[[
	A classic six-piece Roblox figure. Returned as six groups (torso, head, arms, legs); every group moves as one piece.
	Sizes here are in studs: the figure is five studs tall, the origin is on the ground between the feet, and he faces -Z.
]]
Build.JOINT = { -- where each piece hangs on the figure, and the point it swings around
	torso = CFrame.new(0, 3, 0), head = CFrame.new(0, 4, 0), armL = CFrame.new(-1.5, 3.8, 0), armR = CFrame.new(1.5, 3.8, 0), legL = CFrame.new(-0.5, 2, 0), legR = CFrame.new(0.5, 2, 0),
}
Build.PIECES = { "torso", "head", "armL", "armR", "legL", "legR" }

local function stud(parent, size, cf, color, shape: string?)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanTouch, p.CanQuery = true, false, false, false
	p.Size, p.Color, p.Material = size, color, Enum.Material.SmoothPlastic
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	if shape then p.Shape = Enum.PartType[shape] end
	p.CFrame = cf
	p.Parent = parent
	return p
end

function Build.person(parent, name: string, look)
	local m = model(parent, name)
	local g = {}
	local V, F = Vector3.new, CFrame.new
	local function piece(id, list)
		g[id] = {}
		for _, q in list do table.insert(g[id], { stud(m, q[1], q[2], q[3], q[4]), q[2] }) end
	end
	local skin, shirt, legs = look.skin, look.shirt, look.legs
	local torso = { { V(2, 2, 1), F(0, 0, 0), shirt } }
	if look.shorts then table.insert(torso, { V(2.06, 0.5, 1.06), F(0, -0.76, 0), look.shorts }) end
	piece("torso", torso)
	local head = { { V(1.2, 1.3, 1.3), F(0, 0.6, 0) * UP, skin, "Cylinder" } }
	local eye = look.eyes or 0.34
	for _, s in { -1, 1 } do
		table.insert(head, { V(eye, eye, eye), F(s * eye * 0.55, 0.78, -0.56), C.white, "Ball" })
		table.insert(head, { V(eye * 0.42, eye * 0.42, eye * 0.42), F(s * eye * 0.5, 0.78, -0.56 - eye * 0.36), C.black, "Ball" })
		if look.brows ~= false then table.insert(head, { V(eye * 0.95, 0.09, 0.12), F(s * eye * 0.58, 0.8 + eye * 0.72, -0.62) * CFrame.Angles(0, 0, s * 0.16), look.hair or C.black }) end
		if look.moustache ~= false then table.insert(head, { V(0.42, 0.15, 0.14), F(s * 0.2, 0.44, -0.66) * CFrame.Angles(0, 0, s * -0.22), look.hair or C.black }) end
	end
	if look.hat then
		table.insert(head, { V(0.3, 1.25, 1.25), F(0, 1.32, 0) * UP, look.hat, "Cylinder" })
	else
		for k = -1, 1 do table.insert(head, { V(0.09, 0.5, 0.09), F(k * 0.2, 1.4, 0) * CFrame.Angles(0.2 * k, 0, -k * 0.35), C.black }) end
	end
	piece("head", head)
	piece("armL", { { V(1, 2, 1), F(0, -0.8, 0), look.sleeve or skin } })
	piece("armR", { { V(1, 2, 1), F(0, -0.8, 0), look.sleeve or skin } })
	for _, id in { "legL", "legR" } do
		local l = { { V(0.98, 2, 1), F(0, -1, 0), legs } }
		if look.shorts then table.insert(l, { V(1.04, 0.9, 1.06), F(0, -0.42, 0), look.shorts }) end
		if look.slippers then
			table.insert(l, { V(1.06, 0.14, 1.5), F(0, -1.93, -0.2), C.white })
			table.insert(l, { V(1.08, 0.12, 0.3), F(0, -1.72, -0.55), C.blue })
		end
		piece(id, l)
	end
	return { model = m, pieces = g }
end

function Build.hamada(parent, name: string)
	return Build.person(parent, name, { skin = C.teal, shirt = C.teal, legs = C.teal, shorts = C.orange, slippers = true, eyes = 0.62 })
end

--- Put a figure somewhere in a fixed pose. pose: angles for armL, armR, legL, legR and head.
function Build.freeze(p, where: CFrame, pose)
	pose = pose or {}
	for id, list in p.pieces do
		local cf = where * Build.JOINT[id] * CFrame.Angles(pose[id] or 0, 0, 0)
		for _, q in list do q[1].CFrame = cf * q[2] end
	end
	return p
end

-- ------------------------------------------------------------------ vehicles. Front is -Z. Returned as { part, offset } pairs.
local PAINT = { rgb(232, 230, 222), rgb(52, 120, 96), rgb(176, 46, 110), rgb(48, 104, 176), rgb(236, 112, 52) }

function Build.vehicle(parent, kind: number, id: number)
	local m = model(parent, ({ "Car", "Taxi", "Microbus", "Tuktuk", "Bus", "Motorbike" })[kind])
	local function wheels(x, y, r, w)
		for _, sx in { -1, 1 } do for _, sy in { -1, 1 } do
			box(m, w, r * 2, r * 2, sx * x, sy * y, r, C.black, { shape = "Cylinder" })
			box(m, w + 0.03, r, r, sx * x, sy * y, r, C.grey, { shape = "Cylinder" })
		end end
	end
	local function lights(w, l, z)
		for _, sx in { -1, 1 } do
			box(m, 0.3, 0.06, 0.16, sx * w, l, z, rgb(255, 244, 200), { mat = "Neon" })
			box(m, 0.3, 0.06, 0.16, sx * w, -l, z, C.red)
		end
	end
	if kind == 1 or kind == 2 then
		local body = if kind == 2 then C.white else PAINT[id % #PAINT + 1]
		box(m, 1.7, 4.1, 0.55, 0, 0, 0.62, body)
		box(m, 1.5, 2.1, 0.5, 0, -0.15, 1.12, C.glass, { mat = "Glass" })
		box(m, 1.52, 1.9, 0.1, 0, -0.15, 1.42, body)
		wheels(0.76, 1.25, 0.33, 0.24)
		lights(0.55, 2.05, 0.68)
		if kind == 2 then
			for _, sx in { -1, 1 } do for k = 0, 9 do box(m, 0.02, 0.19, 0.13, sx * 0.86, -1.75 + k * 0.39, if k % 2 == 0 then 0.7 else 0.57, C.black) end end
			sign(sign(box(m, 0.7, 0.24, 0.24, 0, -0.1, 1.6, C.yellow), "Front", "تاكسي", C.black, C.yellow), "Back", "تاكسي", C.black, C.yellow)
		end
	elseif kind == 3 then
		box(m, 1.9, 4.7, 0.62, 0, 0, 0.68, C.white)
		box(m, 1.93, 4.72, 0.18, 0, 0, 0.86, C.blue)
		box(m, 1.84, 4.4, 0.62, 0, -0.1, 1.3, C.glass, { mat = "Glass" })
		box(m, 1.9, 4.5, 0.28, 0, -0.1, 1.74, C.white)
		box(m, 0.9, 1.0, 0.32, -0.3, -0.9, 2.04, rgb(150, 40, 40)); box(m, 0.7, 0.9, 0.42, 0.4, 0.3, 2.09, rgb(52, 110, 70)); box(m, 0.8, 0.7, 0.26, -0.2, 1.0, 2.01, C.wood)
		sign(box(m, 1.3, 0.04, 0.34, 0, -2.38, 0.92, C.blue), "Back", "ماتزعلش", C.white, C.blue) -- "don't be upset"
		sign(box(m, 1.2, 0.04, 0.24, 0, 2.16, 1.74, C.white), "Front", "رمسيس", C.red, C.white)
		wheels(0.84, 1.5, 0.36, 0.26)
		lights(0.68, 2.36, 0.6)
	elseif kind == 4 then
		box(m, 1.15, 2.4, 0.5, 0, 0, 0.55, C.black); box(m, 1.2, 1.7, 0.1, 0, -0.25, 1.75, C.yellow); box(m, 1.15, 0.1, 0.9, 0, -1.1, 1.25, C.yellow)
		for _, sx in { -1, 1 } do for _, y in { -1.05, 0.55 } do box(m, 0.07, 0.07, 1, sx * 0.54, y, 1.25, C.black) end end
		box(m, 0.6, 0.35, 0.7, 0, 0.1, 1.15, C.red); box(m, 0.34, 0.34, 0.34, 0, 0.1, 1.66, C.skin)
		for _, sx in { -1, 1 } do box(m, 0.16, 0.56, 0.56, sx * 0.52, -0.75, 0.28, C.black, { shape = "Cylinder" }) end
		box(m, 0.16, 0.56, 0.56, 0, 1.05, 0.28, C.black, { shape = "Cylinder" }); box(m, 0.3, 0.06, 0.2, 0, 1.22, 0.72, rgb(255, 244, 200), { mat = "Neon" })
	elseif kind == 5 then
		box(m, 2.4, 9.2, 0.9, 0, 0, 0.95, C.red); box(m, 2.36, 9, 0.8, 0, 0, 1.75, C.glass, { mat = "Glass" }); box(m, 2.4, 9.2, 0.7, 0, 0, 2.45, C.white)
		for k = -4, 4 do for _, sx in { -1, 1 } do box(m, 0.05, 0.14, 0.82, sx * 1.19, k, 1.75, C.white) end end
		sign(box(m, 1.6, 0.05, 0.36, 0, 4.6, 2.5, C.black), "Front", "٣٥٧ رمسيس", C.yellow, C.black)
		wheels(1.1, 2.9, 0.48, 0.3)
		lights(0.9, 4.6, 0.8)
	else
		for _, y in { -0.62, 0.62 } do box(m, 0.12, 0.62, 0.62, 0, y, 0.31, C.black, { shape = "Cylinder" }) end
		box(m, 0.2, 1.2, 0.2, 0, 0, 0.62, if id % 2 == 0 then C.red else C.green); box(m, 0.5, 0.08, 0.08, 0, 0.45, 0.98, C.grey)
		box(m, 0.42, 0.26, 0.55, 0, -0.1, 1.05, C.white); box(m, 0.28, 0.28, 0.28, 0, -0.08, 1.48, C.skin)
		for _, sx in { -1, 1 } do box(m, 0.14, 0.5, 0.14, sx * 0.2, 0.14, 0.72, C.glass); box(m, 0.12, 0.5, 0.12, sx * 0.25, 0.2, 1.12, C.skin) end
		box(m, 1.15, 1.6, 0.08, 0, -0.1, 1.68, C.wood) -- the bread, on his head, as is traditional
		for a = -1, 1 do for b = -2, 2 do box(m, 0.32, 0.28, 0.09, a * 0.36, -0.1 + b * 0.31, 1.76, rgb(226, 170, 90)) end end
	end
	local list = {}
	for _, p in m:GetChildren() do table.insert(list, { p, p.CFrame }) end
	return { model = m, parts = list }
end

-- ------------------------------------------------------------------ the street
local SHOPS = { { "بقالة", rgb(92, 40, 140) }, { "كوافير سوسو", rgb(92, 40, 140) }, { "صيدلية الأمل", rgb(196, 30, 40) }, { "فول وطعمية", rgb(230, 130, 30) }, { "موبايلات", rgb(30, 80, 170) }, { "عصير قصب", rgb(196, 30, 40) }, { "حلاق", rgb(20, 120, 70) }, { "مخبز", rgb(20, 120, 70) } }
local CLOTH = { rgb(224, 60, 50), rgb(250, 208, 60), rgb(60, 130, 200), rgb(245, 245, 240), rgb(70, 170, 90), rgb(180, 70, 130) }
local WALL = { rgb(214, 160, 100), rgb(196, 136, 84), rgb(226, 196, 140), rgb(206, 178, 132) }

local function building(m, side: number, x: number, y: number, wide: number, floors: number, k: number, shop)
	local wall, back = WALL[k % #WALL + 1], x + side * 3 -- x is the front wall, side says which way the building goes back
	box(m, 6, wide - 0.1, floors * 3, back, y, 3.4 + floors * 1.5, wall, { mat = "Concrete" })
	box(m, 6.3, wide + 0.1, 0.35, back, y, 3.4 + floors * 3, C.pave)
	for f = 0, floors - 1 do for w = 0, 2 do
		local wy, z = y + (w - 1) * wide / 3, 5 + f * 3
		local balcony = (f * 3 + w * 5 + k) % 4 == 0
		box(m, 0.16, 1.5, 1.8, x - side * 0.05, wy, z, C.white)
		box(m, 0.2, 1.24, 1.55, x - side * 0.05, wy, z, C.glass)
		for _, s in { -1, 1 } do box(m, 0.14, 0.55, 1.7, x - side * 0.12, wy + s * 1.02, z, rgb(34, 110, 100), { turn = CFrame.Angles(0, s * side * 0.35, 0) }) end
		if balcony then
			box(m, 0.9, 2.6, 0.14, x - side * 0.5, wy, z - 1, C.pave); box(m, 0.08, 2.6, 0.7, x - side * 0.92, wy, z - 0.62, C.grey, { clear = 0.25 })
			for c = 0, 3 do box(m, 0.04, 0.44, 0.6 + (c * k) % 3 * 0.12, x - side * 1.02, wy - 0.95 + c * 0.62, z - 0.5, CLOTH[(c * 3 + f + k) % #CLOTH + 1]) end
		elseif (f + w + k) % 3 == 0 then
			box(m, 0.5, 0.9, 0.55, x - side * 0.25, wy, z - 1.25, C.white); box(m, 0.06, 0.45, 0.45, x - side * 0.52, wy, z - 1.25, C.grey, { shape = "Cylinder" })
		end
	end end
	if shop then
		box(m, 5.6, wide - 0.1, 3.4, back + side * 0.2, y, 1.7, wall)
		box(m, 0.2, wide - 1, 2.5, x + side * 0.02, y, 1.25, if k % 2 == 0 then C.grey else rgb(74, 110, 84), { mat = "CorrodedMetal" })
		for r = 0, 6 do box(m, 0.05, wide - 1, 0.05, x - side * 0.1, y, 0.35 + r * 0.34, C.black, { clear = 0.6 }) end
		sign(box(m, 0.16, wide - 0.6, 0.8, x - side * 0.14, y, 3.05, shop[2]), if side > 0 then "Left" else "Right", shop[1], C.yellow, shop[2])
		box(m, 1.5, wide - 1.2, 0.08, x - side * 0.8, y, 2.55, shop[2], { turn = CFrame.Angles(0, 0, side * 0.3) })
	end
end

--- The whole set. Returns the few things that move or change later.
function Build.street(parent, W: number, lanes: number)
	local m = model(parent, "Street")
	local far, L = W + 3.1, 48
	box(m, W, 2 * L, 0.4, W / 2, 0, -0.2, C.road, { mat = "Asphalt", name = "Road" })
	for _, s in { -1, 1 } do
		local x = if s < 0 then -1.6 else W + 1.6
		box(m, 3.1, 2 * L, 0.5, x, 0, -0.16, C.pave, { mat = "Concrete" })
		for y = -L + 0.5, L - 0.5 do box(m, 0.22, 0.98, 0.32, if s < 0 then -0.1 else W + 0.1, y, 0, if math.floor(y) % 2 == 0 then C.black else C.white) end
	end
	for l = 1, lanes - 1 do for y = -L + 2, L, 4 do box(m, 0.13, 1.9, 0.02, l * 2.6, y, 0.01, C.white, { shadow = false }) end end
	for k = 0, math.floor(W / 1.1) - 1 do box(m, 0.6, 3, 0.02, 0.75 + k * 1.1, 9.2, 0.012, C.white, { shadow = false }) end -- the crossing. Decorative.
	for k = 1, 9 do box(m, 0.02, 0.9 + k % 3 * 0.25, 0.9 + k % 3 * 0.25, (k * 3.7) % (W - 1) + 0.5, k * 7.3 % 60 - 30, 0.004, rgb(60, 58, 60), { shape = "Cylinder", turn = UP, shadow = false }) end
	-- buildings, both sides
	local k = 0
	for y = -44, 44, 8 do
		k += 1
		building(m, 1, far, y, 8, 3 + (k * 5) % 3, k, if y == 4 or y == -4 then nil else SHOPS[k % #SHOPS + 1])
		building(m, -1, -3.2, y, 8, 3 + (k * 3) % 3, k + 3, if y == 4 or y == -4 then nil else SHOPS[(k + 4) % #SHOPS + 1])
	end
	-- the cafe, open to the street
	local cafe = model(m, "Cafe")
	box(cafe, 0.3, 16, 3.4, -8.6, 0, 1.7, rgb(150, 112, 74)); box(cafe, 5.4, 16, 0.1, -5.9, 0, 0.12, rgb(196, 176, 140)); box(cafe, 5.4, 16, 0.12, -5.9, 0, 3.36, rgb(228, 206, 160))
	for _, y in { -7.9, -2.7, 2.7, 7.9 } do box(cafe, 0.4, 0.4, 3.3, -3.3, y, 1.65, C.wood, { mat = "Wood" }) end
	sign(box(cafe, 0.2, 15.6, 1, -3.1, 0, 3.75, C.green), "Right", "قهوة المعلم", C.yellow, C.green)
	for _, t in { { -6.6, -5 }, { -7, 0.2 }, { -6.4, -1.9 } } do
		box(cafe, 0.08, 1, 1, t[1], t[2], 0.85, C.wood, { shape = "Cylinder", turn = UP }); box(cafe, 0.12, 0.12, 0.75, t[1], t[2], 0.45, C.black); box(cafe, 0.16, 0.12, 0.12, t[1] + 0.2, t[2], 0.97, C.red, { shape = "Cylinder", turn = UP })
	end
	-- the judges: they were sitting here before the experiment started
	local bench, judges = model(cafe, "Judges"), {}
	box(bench, 0.7, 3.7, 0.08, -1.95, 5.6, 0.52, C.wood, { mat = "Wood" })
	for _, q in { { -1.7, 4 }, { -1.7, 7.2 }, { -2.2, 4 }, { -2.2, 7.2 } } do box(bench, 0.1, 0.1, 0.5, q[1], q[2], 0.25, C.wood) end
	for i, q in { { "Uncle Mahmoud", C.white, C.white }, { "Uncle Samir", rgb(120, 140, 70) }, { "Uncle Hassan", C.red } } do
		local y = 3.1 + i * 1.25
		local p = Build.person(bench, q[1], { skin = C.skin, shirt = q[2], sleeve = q[2], legs = C.glass, hat = q[3], hair = if i == 3 then C.black else C.grey, eyes = 0.3 })
		Build.freeze(p, CFrame.new(-2.75 * S, 0, -y * S) * CFrame.Angles(0, -math.pi / 2, 0), { legL = 1.5, legR = 1.5, armL = 0.7, armR = 0.7 })
		local card = sign(sign(box(bench, 0.08, 0.72, 0.62, -2.35, y, 1.62, C.white, { name = "Card" }), "Right", "", C.red, C.white), "Left", "", C.red, C.white)
		card.Transparency = 1
		judges[i] = { person = p, card = card, y = y }
		box(bench, 0.5, 0.55, 0.1, -2.75, y, 0.34, C.wood)
	end
	-- koshary
	local shop = model(m, "Koshary")
	box(shop, 5.6, 16, 3.4, far + 3.3, 0, 1.7, rgb(222, 176, 100)); box(shop, 0.7, 3.4, 0.95, W + 2.3, 0, 0.5, C.white); box(shop, 0.85, 3.6, 0.1, W + 2.3, 0, 1.02, C.red)
	sign(box(shop, 0.2, 5.6, 1.5, far - 0.1, 0, 4, C.yellow), "Left", "كشري", C.red, C.yellow)
	for i, col in { rgb(120, 66, 34), rgb(240, 200, 90), rgb(206, 110, 40) } do
		local y = 1.9 - i * 0.95
		box(shop, 0.12, 0.78, 0.78, W + 2.3, y, 1.13, C.white, { shape = "Cylinder", turn = UP }); box(shop, 0.62, 0.62, 0.4, W + 2.3, y, 1.2, col, { shape = "Ball" })
		for a = 1, 6 do box(shop, 0.07, 0.16, 0.05, W + 2.3 + math.cos(a) * 0.17, y + math.sin(a) * 0.17, 1.38, if i == 1 then rgb(240, 200, 90) else C.wood, { turn = CFrame.Angles(0, a, 0) }) end
	end
	Build.freeze(Build.person(shop, "Cook", { skin = C.skin, shirt = C.white, sleeve = C.white, legs = C.glass, hat = C.white, eyes = 0.34 }), CFrame.new((W + 3.02) * S, 0.05 * S, 0) * CFrame.Angles(0, math.pi / 2, 0), { armL = 1, armR = 1 })
	-- the traffic light. Somebody is using it.
	local tl = model(m, "TrafficLight")
	box(tl, 0.16, 0.16, 4, W + 0.6, 7, 2, C.black); box(tl, 0.42, 0.42, 1.3, W + 0.6, 7, 4.3, C.black)
	for i, col in { rgb(255, 90, 70), rgb(255, 214, 80), rgb(110, 230, 120) } do box(tl, 0.06, 0.3, 0.3, W + 0.38, 7, 4.72 - (i - 1) * 0.4, col, { shape = "Cylinder", mat = "Neon" }) end
	box(tl, 0.03, 5, 0.03, W + 0.6, 4.6, 3.5, C.white)
	for i = 1, 6 do local h = 0.6 + i % 3 * 0.18; box(tl, 0.05, 0.55, h, W + 0.6, 6.6 - i * 0.74, 3.48 - h / 2, CLOTH[i]) end
	-- lamp posts and flags
	for _, y in { -40, -26, -13, 13, 26, 40 } do for _, x in { -0.7, W + 0.7 } do box(m, 0.13, 0.13, 6, x, y, 3, C.grey); box(m, 1, 0.16, 0.12, x + (if x < 0 then 0.45 else -0.45), y, 6, C.grey) end end
	for r, y in { -30, -19, -10, 13, 24, 34 } do
		for q = 0, 15 do
			local u = q / 15
			local z = 6.6 - 1.5 * 4 * u * (1 - u)
			box(m, 0.42, 0.05, 0.5, u * (W + 5) - 2.5, y, z, CLOTH[(q + r) % #CLOTH + 1], { shape = "Wedge", turn = CFrame.Angles(math.pi, 0, 0), shadow = false })
		end
	end
	-- the cat is not part of the experiment
	local cat, ginger = model(m, "Cat"), rgb(236, 140, 50)
	box(cat, 0.2, 0.5, 0.2, 0, 0, 0.3, ginger); box(cat, 0.24, 0.22, 0.22, 0, 0.32, 0.44, ginger); box(cat, 0.06, 0.06, 0.4, 0, -0.27, 0.52, ginger)
	for _, x in { -0.07, 0.07 } do box(cat, 0.06, 0.05, 0.09, x, 0.34, 0.58, ginger); for _, y in { -0.18, 0.18 } do box(cat, 0.06, 0.06, 0.22, x, y, 0.11, ginger) end end
	local list = {}
	for _, p in cat:GetChildren() do table.insert(list, { p, p.CFrame }) end
	return { model = m, judges = judges, cat = { model = cat, parts = list } }
end

return Build
