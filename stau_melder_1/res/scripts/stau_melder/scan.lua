-- Findet stehende Fahrzeuge. Pro Bild werden nur wenige geprueft, eine Runde
-- ueber alle Fahrzeuge verteilt sich so auf viele Bilder.
local chains = require "stau_melder/chains"
local patience = require "stau_melder/patience"

local scan = {}

scan.PER_FRAME = 4
local ROUND_GAME_MS = 5000 -- Spielzeit zwischen zwei Runden, in der Pause ruht alles
local ROUND_REAL_S = 3     -- echte Zeit zwischen zwei Runden, auch im Schnelllauf
local EDGES_AHEAD = 2      -- so viele Wegstuecke voraus sucht ein Strassenfahrzeug seinen Vordermann
local TRACKS_AHEAD = 60    -- so viele Gleisstuecke voraus wird ein Zug gesucht
local MAX_LOG = 50
local CREEP = 30           -- erst nach so vielen Metern gilt ein Fahrzeug als weitergefahren

local function gameTime()
	return api.engine.getComponent(api.engine.util.getWorld(), api.type.ComponentType.GAME_TIME).gameTime
end

local function vehicle(id)
	if not api.engine.entityExists(id) then return end
	return api.engine.getComponent(id, api.type.ComponentType.TRANSPORT_VEHICLE)
end

local function edgeKey(edges, index)
	local edge = index <= #edges and edges[index]
	return edge and edge.edgeId.entity .. ":" .. edge.edgeId.index or nil
end

local function newRound(run, now)
	local State = api.type.enum.TransportVehicleState
	run.queue, run.index, run.seen = {}, 0, {}
	run.standing = run.standing or {}
	run.lines = run.lines or {}
	run.nextGame, run.nextReal = now + ROUND_GAME_MS, os.clock() + ROUND_REAL_S
	-- Nur unterwegs: Depot und Halt an der Station bleiben aussen vor
	for _, state in ipairs({ State.EN_ROUTE, State.GOING_TO_DEPOT }) do
		-- Zahlen sofort kopieren, das Ergebnis selbst gilt nur in diesem Bild
		local result = api.engine.system.transportVehicleSystem.getVehiclesWithState(state)
		for i = 1, #result do run.queue[#run.queue + 1] = result[i] end
	end
end

local function placeOf(id)
	local entity = game.interface.getEntity(id)
	local p = entity and entity.position
	return p and { p[1], p[2] } or nil
end

local function near(a, b)
	if not a or not b then return false end
	return (a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2 < CREEP ^ 2
end

-- Steht das Fahrzeug, kommt seine Lage zurueck, sonst nil. Zweiter Wert: es faehrt gerade
local function readStanding(id, config)
	local T, Carrier, State = api.type.ComponentType, api.type.enum.Carrier, api.type.enum.TransportVehicleState
	local tv = vehicle(id)
	if not tv or (tv.state ~= State.EN_ROUTE and tv.state ~= State.GOING_TO_DEPOT) then return end
	local carrier = tv.carrier
	if config.railOnly and carrier ~= Carrier.RAIL then return end
	local info = { rail = carrier == Carrier.RAIL, userStopped = tv.userStopped, noPath = tv.noPath, line = tv.line, ahead = {} }
	-- Schiffe und Flugzeuge haben keinen MOVE_PATH, eine falsche Abfrage kann das Spiel stoeren
	if carrier == Carrier.AIR or carrier == Carrier.WATER then
		local move = api.engine.getComponent(id, T.MOVE_PATH_AIRCRAFT)
		if not move or move.speed >= 0.1 then return nil, move ~= nil end
		info.key, info.pos = "", 0
		return info
	end
	local move = api.engine.getComponent(id, T.MOVE_PATH)
	if not move or move.dyn.speed >= 0.1 then return nil, move ~= nil end
	local edges, at = move.path.edges, move.dyn.pathPos.edgeIndex + 1 -- das Spiel zaehlt ab 0
	info.key, info.pos = edgeKey(edges, at) or "", move.dyn.pathPos.pos01
	info.approaching = move.dyn.approachingStation
	info.blocked, info.timeStanding = move.blocked, move.dyn.timeStanding
	if not info.rail and info.key ~= "" then
		for i = 1, EDGES_AHEAD do info.ahead[i] = edgeKey(edges, at + i) end
	end
	return info
end

local function check(run, config, id, now)
	local info, moving = readStanding(id, config)
	local old = run.standing[id]
	run.seen[id] = true
	if info or (moving and old) then
		local here = placeOf(id)
		-- In einer Schlange ruecken Fahrzeuge immer wieder ein paar Meter vor: die Zeit laeuft weiter
		local stays = old and near(old.place, here)
		if info then
			-- Von Hand angehalten oder wieder freigegeben: die Zeit beginnt neu
			stays = stays and old.userStopped == info.userStopped
			info.since, info.place = stays and old.since or now, stays and old.place or here
		elseif stays and not old.userStopped then
			info = old
		end
	end
	-- Wieder angefahren: diese Wartezeit war fuer die Linie offenbar normal
	if old and not old.userStopped and not old.noPath and (not info or info.since ~= old.since) and vehicle(id) then
		patience.learn(run.lines, old.line, now - old.since)
	end
	run.standing[id] = info
end

-- Der erste andere Zug auf den Gleisen, die vor diesem Zug liegen
local function trainAhead(id)
	local tv, move = vehicle(id), api.engine.getComponent(id, api.type.ComponentType.MOVE_PATH)
	if not tv or not move then return end
	local edges, at = move.path.edges, move.dyn.pathPos.edgeIndex + 1
	local own = edges[at] and edges[at].edgeId.entity
	local tracks, known = {}, { [own or -1] = true }
	for i = at + 1, math.min(#edges, at + TRACKS_AHEAD) do
		local track = edges[i].edgeId.entity
		if not known[track] then
			known[track] = true
			tracks[#tracks + 1] = track
		end
	end
	-- Fragt die ersten count Gleisstuecke ab: ein fremder Zug darauf und wie viele es sind.
	-- Auf grossen Karten kostet jede Abfrage 1 bis 2 ms, egal wie viele Stuecke
	local function others(count)
		local list, first, number = {}, nil, 0
		for i = 1, count do list[i] = tracks[i] end
		local found = api.engine.system.transportVehicleSystem.getVehicles(list, false)
		for i = 1, #found do
			if found[i] ~= id then first, number = first or found[i], number + 1 end
		end
		return first, number
	end
	if #tracks == 0 then return end
	local best, number = others(#tracks)
	if number <= 1 then return best end
	-- Mehrere Zuege voraus: durch Halbieren das vorderste belegte Stueck finden
	local low, high = 1, #tracks
	while low < high do
		local middle = math.floor((low + high) / 2)
		local found = others(middle)
		if found then best, high = found, middle else low = middle + 1 end
	end
	return best
end

-- trainMoveSystem.getBlockedTrains() hilft hier nicht: am Signal wartende Zuege fehlen dort.
-- Ein Zug pro Bild; true, wenn alle geprueft sind
local function railStep(chain, standing)
	local id = table.remove(chain.todo)
	if not id then return true end
	if chain.done[id] then return false end
	chain.done[id] = true
	local ahead = trainAhead(id)
	chain.blockerOf[id] = ahead
	-- Steht auch der Vordermann, geht die Kette dort weiter
	if ahead and standing[ahead] and not standing[ahead].userStopped then chain.todo[#chain.todo + 1] = ahead end
	return false
end

-- Strasse: der naechste Stehende auf demselben oder den folgenden Wegstuecken
local function roadBlockers(standing, blockerOf)
	local byEdge = {}
	for id, info in pairs(standing) do
		if not info.rail and info.key ~= "" then
			byEdge[info.key] = byEdge[info.key] or {}
			table.insert(byEdge[info.key], id)
		end
	end
	local function nearest(key, minPos, own)
		local best = nil
		for _, id in ipairs(byEdge[key] or {}) do
			local pos = standing[id].pos
			if id ~= own and pos > minPos and (not best or pos < standing[best].pos) then best = id end
		end
		return best
	end
	for id, info in pairs(standing) do
		if not info.rail and info.key ~= "" then
			local ahead = nearest(info.key, info.pos, id)
			for i = 1, EDGES_AHEAD do
				if ahead or not info.ahead[i] then break end
				ahead = nearest(info.ahead[i], -1, id)
			end
			blockerOf[id] = ahead
		end
	end
end

local function causeOf(group, standing)
	if group.mutual then return "mutual" end
	local tv = vehicle(group.root)
	if not tv then return "unknown" end
	if tv.noPath then return "nopath" end
	if tv.userStopped then return "stopped" end
	if tv.state == api.type.enum.TransportVehicleState.AT_TERMINAL then return "terminal" end
	local info = standing[group.root]
	if not info then return "moving" end
	-- Bei Zuegen steht approachingStation auch am Signal auf der Strecke auf true
	if info.rail then return "signal" end
	return info.approaching and "station" or "unknown"
end

local function finish(run, config, now)
	for id in pairs(run.standing) do
		if not run.seen[id] then run.standing[id] = nil end
	end
	local chain = { stuck = {}, blockerOf = {}, todo = {}, done = {}, now = now, auto = not config.minutes }
	for id, info in pairs(run.standing) do
		local limit = config.minutes and config.minutes * 60000 or patience.limit(run.lines, info.line)
		if now - info.since >= limit and not info.userStopped then
			chain.stuck[id] = info.since
			if info.rail then chain.todo[#chain.todo + 1] = id end
		end
	end
	run.queue, run.chain = nil, chain
end

-- Alle Vordermaenner bekannt: Ketten bilden und Ursachen bestimmen
local function conclude(run)
	local chain = run.chain
	local now = chain.now
	run.chain, run.now, run.groups = nil, now, {}
	if next(chain.stuck) then
		roadBlockers(run.standing, chain.blockerOf)
		run.groups = chains.group(chain.stuck, chain.blockerOf)
	end
	-- Lkw warten im Gueterverkehr staendig einzeln auf einen freien Ladeplatz. In der Automatik
	-- zaehlt das nur, wenn sich dahinter etwas staut (Test: 21 von 23 Meldungen waren solche Lkw)
	local kept = {}
	for _, group in ipairs(run.groups) do
		group.cause = causeOf(group, run.standing)
		local normal = chain.auto and group.cause == "station" and #group.waiting == 0
		if not normal then kept[#kept + 1] = group end
	end
	run.groups = kept
	-- Jede Kette nur einmal ins Log, damit sich Ursachen nachpruefen lassen
	local logged = {}
	for _, group in ipairs(run.groups) do
		local text = group.root .. " " .. group.cause
		logged[text] = true
		if not (run.logged or {})[text] and (run.logCount or 0) < MAX_LOG then
			run.logCount = (run.logCount or 0) + 1
			local info = run.standing[group.root] or {}
			print("[Stau-Melder] Fahrzeug " .. text .. ", dahinter: " .. table.concat(group.waiting, " ")
				.. ", blocked " .. tostring(info.blocked) .. ", timeStanding " .. tostring(info.timeStanding)
				.. ", selbst gemessen " .. tostring(info.since and now - info.since))
		end
	end
	run.logged = logged
end

-- Ein kleiner Schritt pro Bild. true, wenn run.groups gerade neu berechnet wurde
function scan.step(run, config)
	if run.chain then
		local ok, done = pcall(railStep, run.chain, run.standing)
		if not ok then
			run.chain.todo = {}
			if not run.railError then
				run.railError = true
				print("[Stau-Melder] Zugketten nicht lesbar: " .. tostring(done))
			end
		end
		if ok and not done then return false end
		conclude(run)
		return true
	end
	if not run.queue then
		if os.clock() < (run.nextReal or 0) then return false end
		local now = gameTime()
		if now < (run.nextGame or 0) then return false end
		newRound(run, now)
		return false
	end
	local now = gameTime()
	for _ = 1, scan.PER_FRAME do
		run.index = run.index + 1
		local id = run.queue[run.index]
		if not id then
			finish(run, config, now)
			return false
		end
		check(run, config, id, now)
	end
	return false
end

return scan
