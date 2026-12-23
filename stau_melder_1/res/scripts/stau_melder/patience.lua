-- Lernt je Linie, wie lange Fahrzeuge unterwegs ueblicherweise warten.
-- Reine Rechnung ohne Spiel-API, alle Zeiten in Millisekunden Spielzeit.
local patience = {}

patience.START = 90000      -- Grenze, solange die Linie noch kaum gemessen ist
local MIN, MAX = 60000, 300000
local FACTOR = 2.5          -- gemeldet wird ab dem Zweieinhalbfachen des Ueblichen
local ENOUGH = 5            -- so viele Wartezeiten braucht eine Linie
local SHORTEST = 10000      -- kurzes Abbremsen zaehlt nicht als Warten
local LONGEST = MAX / FACTOR -- ein einzelner langer Stau verzerrt den Durchschnitt so kaum
local WEIGHT = 1 / 20

-- Ein Fahrzeug ist nach duration wieder angefahren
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
