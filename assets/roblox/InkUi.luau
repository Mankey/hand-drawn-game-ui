-- InkUi (client ModuleScript): shows the sheets from export_sheets.py and moves them like the browser version.
-- Put it next to the ModuleScript "Sprites" (written by export_sheets.py, with your uploaded image ids).
-- All positions are the ones from screens.js. A UIScale fits the page to the real screen.
--
--   local page = Ink.page(screenGui)                                  -- 874 x 402, like LOOK.size
--   Ink.piece(page, "star")                                           -- a cut-out part, lands where it was drawn
--   local hero = Ink.part(page, 380, 380, function(t) return Ink.slam(t, 0.5, { y = 80 }) end)
--   Ink.poses(hero, { "swing_a", "swing_b" }, 148, -20, 520, 416, function(t) return t % 1 < 0.5 and 1 or 2 end)
--   local buy = Ink.part(page, 236, 359)
--   Ink.draw(buy, "price_blank", 150, 334, 172, 50); Ink.text(buy, "99", 246, 359, 30)
--   Ink.button(buy, 150, 334, 172, 50, function() ... end)
--   page.play()                                                       -- every time the window opens
--
-- One loop for everything, and it sleeps while the page is hidden.

local GuiService = game:GetService("GuiService")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local Ink = {}

local sprites: any = nil
local pages = {}
local loop: RBXScriptConnection? = nil

function Ink.use(module)
	sprites = module
end

local function data(name: string)
	if not sprites then
		sprites = require((script :: any).Parent:WaitForChild("Sprites"))
	end
	return sprites.Sprites[name] or error("InkUi: no sprite '" .. name .. "'", 3)
end

local function make(class: string, name: string): any
	local g: any = Instance.new(class)
	g.Name = name
	g.BackgroundTransparency = 1
	g.BorderSizePixel = 0
	return g
end

local function hang(node, g)
	node.z += 1
	g.ZIndex = node.z
	g.Parent = node.f
	return g
end

local function show(image, s, version: number)
	local at = s.at[(version - 1) % #s.at + 1]
	image.Image = sprites.Sheets[at[1]]
	image.ImageRectSize = s.size
	image.ImageRectOffset = Vector2.new(at[2], at[3])
end

local function put(node, name: string, x: number, y: number, w: number, h: number, color: Color3?)
	local s = data(name)
	local image = make("ImageLabel", name)
	show(image, s, 1)
	if color then
		image.ImageColor3 = color
	end
	image.Position = UDim2.fromOffset(x - node.x, y - node.y)
	image.Size = UDim2.fromOffset(w, h)
	if #s.at > 1 then
		table.insert(node.page.boils, { image = image, s = s, phase = #node.page.boils })
	end
	return hang(node, image)
end

-- drawing or brush in its full frame, same numbers as art() and brush() in screens.js. Brushes are white: give a color
function Ink.draw(node, name: string, x: number, y: number, w: number, h: number?, color: Color3?)
	local f, hh = data(name).frame, h or w
	return put(node, name, x + f[1] * w, y + f[2] * hh, f[3] * w, f[4] * hh, color)
end

-- cut-out part at the place where it was drawn, moved by dx, dy
function Ink.piece(node, name: string, dx: number?, dy: number?)
	local f = data(name).frame
	return put(node, name, f[1] + (dx or 0), f[2] + (dy or 0), f[3], f[4])
end

-- poses of one movement, pick(t) -> 1, 2, 3 ...
function Ink.poses(node, names: { string }, x: number, y: number, w: number, h: number, pick: (number) -> number)
	local list = {}
	for i, name in names do
		list[i] = Ink.draw(node, name, x, y, w, h)
		list[i].Visible = i == 1
	end
	local now = 1
	table.insert(node.page.steps, function(t)
		local k = pick(t)
		if k ~= now and list[k] then
			list[now].Visible, list[k].Visible = false, true
			now = k
		end
	end)
	return list
end

-- live text (names, prices, counters). y = middle of the line
function Ink.text(node, txt: string, x: number, y: number, size: number, o: any?)
	o = o or {}
	local l = make("TextLabel", o.name or "Text")
	l.FontFace = o.font or Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy)
	l.Text, l.TextSize, l.TextColor3 = txt, size, o.color or Color3.new(1, 1, 1)
	l.AnchorPoint = Vector2.new(0.5, 0.5)
	l.Position = UDim2.fromOffset(x - node.x, y - node.y)
	l.Size = UDim2.fromOffset(o.width or 200, size * 1.3)
	l.Rotation = o.r or 0
	if o.stroke ~= 0 then
		local s = Instance.new("UIStroke")
		s.Color, s.LineJoinMode = o.ink or Color3.fromRGB(28, 18, 32), Enum.LineJoinMode.Round
		s.Thickness = (o.stroke or size * 0.1) * node.page.scale.Scale
		s.Parent = l
		table.insert(node.page.strokes, { s = s, w = o.stroke or size * 0.1 })
	end
	return hang(node, l)
end

-- pivot at x, y. fn(t) returns nil (hidden) or { x, y, r, s }. Children use page positions
function Ink.part(node, x: number, y: number, fn: ((number) -> any)?)
	local f = make("Frame", "Part")
	f.AnchorPoint, f.Size = Vector2.new(0.5, 0.5), UDim2.fromOffset(2, 2)
	f.Position = UDim2.fromOffset(x - node.x, y - node.y)
	local scale = Instance.new("UIScale")
	scale.Parent = f
	hang(node, f)
	local part = { f = f, x = x - 1, y = y - 1, z = 0, page = node.page, scale = scale, fn = fn, base = f.Position, pressed = -9 }
	table.insert(node.page.parts, part)
	return part
end

-- invisible touch area over a part. The part answers at once, the action follows
function Ink.button(part, x: number, y: number, w: number, h: number, action: () -> ())
	local b = make("TextButton", "Button")
	b.Text, b.AutoButtonColor = "", false
	b.Position, b.Size = UDim2.fromOffset(x - part.x, y - part.y), UDim2.fromOffset(w, h)
	hang(part, b)
	b.ZIndex = 1000
	b.InputBegan:Connect(function(i)
		if i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch or i.KeyCode == Enum.KeyCode.ButtonA then
			part.pressed = os.clock()
		end
	end)
	b.Activated:Connect(action)
	return b
end

-- ------------------------------------------------------------------ movement, same names and numbers as engine.js
function Ink.twos(t: number): number
	return math.floor(t * 12) / 12
end

function Ink.slam(t: number, t0: number, o: any?): any
	o = o or {}
	if t < t0 then
		return nil
	end
	local d = o.d or 0.16
	local u = (t - t0) / d
	if u < 1 then
		local k = (1 - u) * (1 - u)
		return { x = (o.x or 0) * k, y = (o.y or 0) * k, r = (o.lean or 0) + (o.r or 0) * k, s = 1 + (o.big or 0.7) * k }
	end
	local v = t - t0 - d
	local f = math.exp(-9 * v) * math.cos(30 * v)
	return { r = (o.lean or 0) - (o.r or 0) * 0.1 * f, s = 1 - 0.045 * f }
end

function Ink.nudge(t: number, every: number, strength: number): number
	local v = t % every
	return v < 0.45 and strength * math.sin(v * 38) * (1 - v / 0.45) or 0
end

local function press(v: number): number
	if v > 0.5 then
		return 1
	end
	return v < 0.1 and 1 - 1.4 * v or 1 - 0.14 * math.exp(-14 * (v - 0.1)) * math.cos(34 * (v - 0.1))
end

local REST = {}
local function calm(): boolean
	return GuiService.ReducedMotionEnabled
end

local function step(page, now: number)
	local t = now - page.t0
	local still = calm()
	for _, p in page.parts do
		-- reduced motion: every part at its final place, taken from a moment when all entrances are over
		local z = REST :: any
		if p.fn then
			z = p.fn(still and 30 or t)
		end
		p.f.Visible = z ~= nil
		if z then
			p.f.Position = p.base + UDim2.fromOffset(z.x or 0, z.y or 0)
			p.f.Rotation = z.r or 0
			p.scale.Scale = math.max(0.01, (z.s or 1) * press(now - p.pressed))
		end
	end
	for _, fn in page.steps do
		fn(still and 0 or t)
	end
	-- the living line: 4 changes per second are enough. Touch devices keep one version and save the work
	local k = math.floor(t * 4)
	if k ~= page.k and not still and UserInputService.PreferredInput ~= Enum.PreferredInput.Touch then
		page.k = k
		for _, b in page.boils do
			show(b.image, b.s, k + b.phase + 1)
		end
	end
end

local function visible(page): boolean
	local gui = page.f:FindFirstAncestorWhichIsA("ScreenGui")
	if not gui or not gui.Enabled then
		return false
	end
	local g = page.f
	while g and g ~= gui do
		if g:IsA("GuiObject") and not g.Visible then
			return false
		end
		g = g.Parent
	end
	return true
end

-- page for one screen. fit = "Fit" (all visible) or "Fill". Call page.play() when it opens, page.destroy() when it is no longer needed
function Ink.page(parent: Instance, size: Vector2?, fit: string?)
	local design = size or Vector2.new(874, 402)
	local f = make("Frame", "InkPage")
	f.AnchorPoint, f.Position, f.Size = Vector2.new(0.5, 0.5), UDim2.fromScale(0.5, 0.5), UDim2.fromOffset(design.X, design.Y)
	local scale = Instance.new("UIScale")
	scale.Parent = f
	f.Parent = parent
	local page: any = { f = f, x = 0, y = 0, z = 0, scale = scale, parts = {}, boils = {}, steps = {}, strokes = {}, t0 = os.clock(), k = -1 }
	page.page = page

	local function resize()
		local room = (parent :: any).AbsoluteSize
		if room.X < 1 or room.Y < 1 then
			return
		end
		local a, b = room.X / design.X, room.Y / design.Y
		scale.Scale = fit == "Fill" and math.max(a, b) or math.min(a, b)
		for _, q in page.strokes do
			q.s.Thickness = q.w * scale.Scale
		end
	end
	resize()
	local sized = (parent :: any):GetPropertyChangedSignal("AbsoluteSize"):Connect(resize)

	function page.play()
		page.t0 = os.clock()
	end
	function page.destroy()
		sized:Disconnect()
		local i = table.find(pages, page)
		if i then
			table.remove(pages, i)
		end
		f:Destroy()
		if #pages == 0 and loop then
			loop:Disconnect()
			loop = nil
		end
	end

	table.insert(pages, page)
	if not loop then
		loop = RunService.Heartbeat:Connect(function()
			local now = os.clock()
			for _, p in pages do
				if visible(p) then
					step(p, now)
				end
			end
		end)
	end
	return page
end

Ink._step = step -- for tests
return Ink
