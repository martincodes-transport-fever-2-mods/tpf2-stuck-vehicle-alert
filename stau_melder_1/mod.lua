function data()
	return {
		info = {
			minorVersion = 0,
			severityAdd = "NONE",
			severityRemove = "NONE",
			name = _("sm_name"),
			description = _("sm_desc"),
			tags = { "Script Mod", "Vehicle", "Misc" },
			authors = { { name = "martincodes", role = "CREATOR" } },
			params = {
				{
					key = "waitTime",
					name = _("sm_param_wait"),
					values = { _("sm_wait_auto"), "1 min", "2 min", "3 min", "5 min", "10 min" },
					defaultIndex = 0,
					tooltip = _("sm_param_wait_tip"),
				},
				{
					key = "vehicles",
					name = _("sm_param_vehicles"),
					values = { _("sm_vehicles_all"), _("sm_vehicles_rail") },
					defaultIndex = 0,
					tooltip = _("sm_param_vehicles_tip"),
				},
			},
		},
		runFn = function(settings, modParams)
			local own = modParams and modParams[getCurrentModId()] or {}
			-- Das Spielskript liest die Einstellung von hier
			game.config.stauMelder = {
				-- false: automatisch, je Linie gemessen
				minutes = ({ false, 1, 2, 3, 5, 10 })[(own.waitTime or 0) + 1] or false,
				railOnly = own.vehicles == 1,
			}
		end,
	}
end
