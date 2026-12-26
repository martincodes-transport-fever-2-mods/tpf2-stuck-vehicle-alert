-- Learns per line how long vehicles usually wait on the way.
-- Pure computation without game API, all times in milliseconds of game time.
local patience = {}

patience.START = 90000      -- limit while the line has hardly been measured
local MIN, MAX = 60000, 300000
local FACTOR = 2.5          -- reported from two and a half times the usual
local ENOUGH = 5            -- number of waits a line needs
local SHORTEST = 10000      -- briefly slowing down does not count as waiting
local LONGEST = MAX / FACTOR -- so a single long jam hardly distorts the average
local WEIGHT = 1 / 20

-- A vehicle started moving again after duration
function patience.learn(lines, line, duration)
	if line < 0 or duration < SHORTEST then return end
	local entry = lines[line] or { n = 0, average = 0 }
	entry.n = entry.n + 1
	entry.average = entry.average + (math.min(duration, LONGEST) - entry.average) * math.max(1 / entry.n, WEIGHT)
	lines[line] = entry
end

function patience.limit(lines, line)
	local entry = lines[line]
	if not entry or entry.n < ENOUGH then return patience.START end
	return math.max(MIN, math.min(MAX, entry.average * FACTOR))
end

return patience
