-- Laeuft nur in der Oberflaeche: liest das Spiel, aendert nichts daran und
-- speichert nichts im Spielstand. Deshalb gibt es weder update noch save/load.
local scan = require "stau_melder/scan"
local window = require "stau_melder/window"

local run = {}
local errors = 0

function data()
	return {
		guiUpdate = function()
			local config = game.config.stauMelder
			-- Nach mehreren Fehlern lieber abschalten als das Log fuellen
			if not config or errors >= 5 then return end
			local ok, err = pcall(function()
				window.settle()
				if scan.step(run, config) then window.show(run.groups, run.now) end
			end)
			if not ok then
				errors = errors + 1
				run = {}
				print("[Stau-Melder] Fehler: " .. tostring(err))
			end
		end,
	}
end
