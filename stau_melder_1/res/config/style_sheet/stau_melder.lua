local ssu = require "stylesheetutil"

function data()
	local result = {}
	local a = ssu.makeAdder(result)
	a("StauMelderButton", {
		padding = { 4, 8, 4, 8 },
		backgroundColor = ssu.makeColor(170, 45, 35, 220),
	})
	a("StauMelderButton:hover", {
		backgroundColor = ssu.makeColor(205, 65, 50, 240),
	})
	return result
end
