-- Sends the jams to the Notifier mod. Only used while that is active.
local window = require "stau_melder/window"

local notify = {}

-- A jam is only found again after the waiting limit. Until then the list after
-- loading is incomplete and must not withdraw the stored (maybe confirmed) jams
local LONGEST_AUTO, SPARE = 300000, 10000

function notify.send(run, config)
	run.started = run.started or run.now
	local complete = run.now - run.started >= (config.minutes and config.minutes * 60000 or LONGEST_AUTO) + SPARE
	local messages, signature, keys = {}, tostring(complete), {}
	for i, group in ipairs(run.groups) do
		local text = window.groupText(group, run.now)
		messages[i] = { key = tostring(group.root), level = "important", text = text, entity = group.root,
			sender = _("sm_title") }
		keys[messages[i].key] = true
		signature = signature .. "|" .. group.root .. " " .. text
	end
	if signature == run.sent then return end
	run.sent = signature
	local function send(name, param)
		param.source = "martincodes_stau_melder"
		api.cmd.sendCommand(api.cmd.make.sendScriptEvent("stau_melder.lua", "notifier", name, param))
	end
	-- Jams seen since loading and now gone are withdrawn right away
	for key in pairs(not complete and run.keys or {}) do
		if not keys[key] then send("remove", { key = key }) end
	end
	run.keys = keys
	send("sync", { messages = messages, complete = complete })
end

return notify
