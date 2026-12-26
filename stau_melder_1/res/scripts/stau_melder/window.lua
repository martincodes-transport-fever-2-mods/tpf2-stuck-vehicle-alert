-- Button next to the game's warnings and the window with the list.
-- All rows are created once and only relabelled afterwards.
local window = {}

local ROWS = 10
local MAX_NAMES = 3
local ID = "stauMelder."

local shown = {}     -- vehicle per row
local current, currentTime = {}, 0
-- Inside the click itself the game does not find the mod's texts (the title read "SM_TITLE"),
-- so the click only notes the wish and the next frame builds the window
local toggle = false
local settle = 0     -- how many more frames to keep aligning the button

local function tr(key, ...) return string.format(_(key), ...) end
local function byId(name) return api.gui.util.getById(ID .. name) end

local function name(id)
	if not api.engine.entityExists(id) then return "?" end
	local component = api.engine.getComponent(id, api.type.ComponentType.NAME)
	return component and component.name or "?"
end

local function withLine(id)
	local tv = api.engine.entityExists(id) and api.engine.getComponent(id, api.type.ComponentType.TRANSPORT_VEHICLE)
	local line = tv and tv.line or -1
	return line > 0 and name(id) .. " (" .. name(line) .. ")" or name(id)
end

function window.groupText(group, now)
	local text = withLine(group.root) .. ": " .. _("sm_cause_" .. group.cause) .. "\n"
		.. tr("sm_since", math.floor((now - group.since) / 60000))
	local count = #group.waiting
	if count > 0 then
		local names = {}
		for i = 1, math.min(count, MAX_NAMES) do names[i] = name(group.waiting[i]) end
		text = text .. ". " .. tr(group.mutual and "sm_involved" or "sm_waiting", count, table.concat(names, ", "))
		if count > MAX_NAMES then text = text .. " " .. tr("sm_more", count - MAX_NAMES) end
	end
	return text
end

local function jumpTo(row)
	local id = shown[row]
	if not id or not api.engine.entityExists(id) then return end
	local ui = api.gui.util.getGameUI()
	ui:getMainRendererComponent():getCameraController():focus(id, false)
	ui:getViewManager():openWindow(id, false, 0)
end

local function guarded(fn)
	return function()
		local ok, err = pcall(fn)
		if not ok then print("[Stau-Melder] Click: " .. tostring(err)) end
	end
end

local function fillWindow()
	for i = 1, ROWS do
		local group = current[i]
		shown[i] = group and group.root
		byId("text" .. i):setText(group and window.groupText(group, currentTime) or "")
		byId("row" .. i):setVisible(group ~= nil, false)
	end
	local rest = #current - ROWS
	byId("rest"):setText(#current == 0 and _("sm_none") or rest > 0 and tr("sm_more", rest) or "")
end

local function openWindow()
	local win = byId("window")
	if win and win:isVisible() then
		win:setVisible(false, false)
		return
	end
	if not win then
		local list = api.gui.layout.BoxLayout.new("VERTICAL")
		for i = 1, ROWS do
			local row = api.gui.layout.BoxLayout.new("HORIZONTAL")
			local button = api.gui.comp.Button.new(api.gui.comp.ImageView.new("ui/button/xxsmall/locate.tga"), false)
			button:setTooltip(_("sm_jump"))
			button:onClick(guarded(function() jumpTo(i) end))
			local text = api.gui.comp.TextView.new("")
			text:setId(ID .. "text" .. i)
			row:addItem(button)
			row:addItem(text)
			local comp = api.gui.comp.Component.new("StauMelderRow")
			comp:setId(ID .. "row" .. i)
			comp:setLayout(row)
			list:addItem(comp)
		end
		local rest = api.gui.comp.TextView.new("")
		rest:setId(ID .. "rest")
		list:addItem(rest)
		local content = api.gui.comp.Component.new("StauMelder")
		content:setLayout(list)
		win = api.gui.comp.Window.new(_("sm_title"), content)
		win:setId(ID .. "window")
		win:addHideOnCloseHandler()
		win:setPosition(990, 80) -- the Industrie-Arbeiter window opens on the left
	end
	fillWindow()
	win:setVisible(true, false)
end

-- Right of the game's exclamation mark (Industrie-Arbeiter sits on the left). Otherwise the
-- menu puts new parts in the middle of the screen. The width is only known one frame later.
local function placeButton()
	local button, icon = byId("button"), api.gui.util.getById("menu.warningsButton")
	if not button or not icon then return end
	local parent = icon:getParent()
	local layout, area = parent:getLayout(), parent:getContentRect()
	local own, at = button:getContentRect(), icon:getContentRect()
	if own.w == 0 or area.w <= own.w or area.h <= own.h then return end
	-- Without warnings the exclamation mark is hidden, then its usual spot counts
	local x = at.w > 0 and at.x + at.w or area.w / 2 + 18
	local y = at.w > 0 and at.y + (at.h - own.h) / 2 or 14
	for i = 0, layout:getNumItems() - 1 do
		if layout:getItem(i):getId() == ID .. "button" then
			layout:setAlignment(i, math.min(1, (x + 8) / (area.w - own.w)), y / (area.h - own.h))
			return
		end
	end
end

-- Called every frame: opens the window after a click and aligns the button
-- for a short while after a change
function window.settle()
	if toggle then
		toggle = false
		guarded(openWindow)()
	end
	if settle == 0 then return end
	settle = settle - 1
	placeButton()
end

-- Next to the game's exclamation mark, else in the info bar
local function createButton()
	local text = api.gui.comp.TextView.new("")
	text:setId(ID .. "count")
	local button = api.gui.comp.Button.new(text, false)
	button:setName("StauMelderButton")
	button:setId(ID .. "button")
	button:onClick(function() toggle = true end)
	local place = "Hinweise"
	local ok = pcall(function()
		api.gui.util.getById("menu.warningsButton"):getParent():getLayout():addItem(button)
	end)
	if not ok then
		place = "Infoleiste"
		game.gui.boxLayout_addItem("gameInfo.layout", ID .. "button")
	end
	print("[Stau-Melder] Button added: " .. place)
	return button
end

function window.show(groups, now)
	current, currentTime = groups, now
	local button = byId("button")
	-- No jam, no button
	if not button and #groups == 0 then return end
	button = button or createButton()
	byId("count"):setText(tr("sm_button", #groups))
	button:setTooltip(_("sm_tooltip"))
	button:setVisible(#groups > 0, false)
	settle = 5
	local win = byId("window")
	if win and win:isVisible() then fillWindow() end
end

return window
