-- Runs in the UI only: reads the game, changes nothing and
-- stores nothing in the savegame. Hence no update and no save/load.
local scan = require "stau_melder/scan"
local window = require "stau_melder/window"
local notify = require "stau_melder/notify"

local run = {}
local errors = 0

function data()
	return {
		guiUpdate = function()
			local config = game.config.stauMelder
			-- After several errors, rather switch off than flood the log
			if not config or errors >= 5 then return end
			local ok, err = pcall(function()
				window.settle()
				if not scan.step(run, config) then return end
				-- With the Notifier active the jams show there, not behind an own button
				if game.config.notifier then notify.send(run, config) else window.show(run.groups, run.now) end
			end)
			if not ok then
				errors = errors + 1
				run = {}
				print("[Stau-Melder] Error: " .. tostring(err))
			end
		end,
	}
end
