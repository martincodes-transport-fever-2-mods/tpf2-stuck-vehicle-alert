-- Finds standing vehicles. Only a few are checked per frame, so one round
-- over all vehicles is spread over many frames.
local chains = require "stau_melder/chains"
local patience = require "stau_melder/patience"

local scan = {}

scan.PER_FRAME = 4
local ROUND_GAME_MS = 5000 -- game time between two rounds, nothing happens while paused
local ROUND_REAL_S = 3     -- real time between two rounds, also on fast forward
local EDGES_AHEAD = 2      -- how many path edges ahead a road vehicle looks for the one in front
local TRACKS_AHEAD = 60    -- how many track pieces ahead a train is searched for
local MAX_LOG = 50
local SINGLE_TRAIN = 300000 -- automatic: a train waiting on its own is reported after this time
local CREEP = 30           -- only after this many metres does a vehicle count as having moved on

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
	-- Only en route: depot and stops at stations are left out
	for _, state in ipairs({ State.EN_ROUTE, State.GOING_TO_DEPOT }) do
		-- Copy numbers right away, the result itself is only valid in this frame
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

-- Returns the position if the vehicle is standing, else nil. Second value: it is moving
local function readStanding(id, config)
	local T, Carrier, State = api.type.ComponentType, api.type.enum.Carrier, api.type.enum.TransportVehicleState
	local tv = vehicle(id)
	if not tv or (tv.state ~= State.EN_ROUTE and tv.state ~= State.GOING_TO_DEPOT) then return end
	local carrier = tv.carrier
	if config.railOnly and carrier ~= Carrier.RAIL then return end
	local info = { rail = carrier == Carrier.RAIL, userStopped = tv.userStopped, noPath = tv.noPath, line = tv.line, ahead = {} }
	-- Ships and aircraft have no MOVE_PATH, a wrong query can upset the game
	if carrier == Carrier.AIR or carrier == Carrier.WATER then
		local move = api.engine.getComponent(id, T.MOVE_PATH_AIRCRAFT)
		if not move or move.speed >= 0.1 then return nil, move ~= nil end
		info.key, info.pos = "", 0
		return info
	end
	local move = api.engine.getComponent(id, T.MOVE_PATH)
	if not move or move.dyn.speed >= 0.1 then return nil, move ~= nil end
	local edges, at = move.path.edges, move.dyn.pathPos.edgeIndex + 1 -- the game counts from 0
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
		-- In a queue vehicles keep creeping a few metres: the time keeps running
		local stays = old and near(old.place, here)
		if info then
			-- Stopped or released by hand: the time starts over
			stays = stays and old.userStopped == info.userStopped
			info.since, info.place = stays and old.since or now, stays and old.place or here
		elseif stays and not old.userStopped then
			info = old
		end
	end
	-- Moving again: this wait was apparently normal for the line
	if old and not old.userStopped and not old.noPath and (not info or info.since ~= old.since) and vehicle(id) then
		patience.learn(run.lines, old.line, now - old.since)
	end
	run.standing[id] = info
end

-- The first other train on the tracks ahead of this train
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
	-- Queries the first count track pieces: a foreign train on them and how many there are.
	-- On large maps every query costs 1 to 2 ms, no matter how many pieces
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
	-- Several trains ahead: find the first occupied piece by halving
	local low, high = 1, #tracks
	while low < high do
		local middle = math.floor((low + high) / 2)
		local found = others(middle)
		if found then best, high = found, middle else low = middle + 1 end
	end
	return best
end

-- trainMoveSystem.getBlockedTrains() is no help here: trains waiting at a signal are missing.
-- One train per frame; true once all are checked
local function railStep(chain, standing)
	local id = table.remove(chain.todo)
	if not id then return true end
	if chain.done[id] then return false end
	chain.done[id] = true
	local ahead = trainAhead(id)
	chain.blockerOf[id] = ahead
	-- If the one in front is standing too, the chain continues there
	if ahead and standing[ahead] and not standing[ahead].userStopped then chain.todo[#chain.todo + 1] = ahead end
	return false
end

-- Road: the closest standing vehicle on the same or the following path edges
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
	-- For trains approachingStation is also true at a signal out on the line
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

-- All vehicles in front known: build chains and determine causes
local function conclude(run)
	local chain = run.chain
	local now = chain.now
	run.chain, run.now, run.groups = nil, now, {}
	if next(chain.stuck) then
		roadBlockers(run.standing, chain.blockerOf)
		run.groups = chains.group(chain.stuck, chain.blockerOf)
	end
	-- In cargo traffic trucks constantly wait alone for a free loading bay. In automatic mode
	-- that only counts if something queues behind (test: 21 of 23 reports were such trucks)
	local kept = {}
	for _, group in ipairs(run.groups) do
		group.cause = causeOf(group, run.standing)
		local normal = chain.auto and group.cause == "station" and #group.waiting == 0
		-- Trains often wait alone for a clear track or for the train in front
		-- (large map: 84 of 152 reports). The one in front may have stopped only just now
		local stuck = #group.waiting + (chain.stuck[group.root] and 1 or 0)
		if chain.auto and stuck == 1 and (group.cause == "signal" or group.cause == "moving") then
			normal = now - group.since < SINGLE_TRAIN
		end
		if not normal then kept[#kept + 1] = group end
	end
	run.groups = kept
	-- Log every chain only once, so that causes can be verified
	local logged = {}
	for _, group in ipairs(run.groups) do
		local text = group.root .. " " .. group.cause
		logged[text] = true
		if not (run.logged or {})[text] and (run.logCount or 0) < MAX_LOG then
			run.logCount = (run.logCount or 0) + 1
			local info = run.standing[group.root] or {}
			print("[Stau-Melder] Vehicle " .. text .. ", behind it: " .. table.concat(group.waiting, " ")
				.. ", blocked " .. tostring(info.blocked) .. ", timeStanding " .. tostring(info.timeStanding)
				.. ", selbst gemessen " .. tostring(info.since and now - info.since))
		end
	end
	run.logged = logged
end

-- One small step per frame. true if run.groups has just been recalculated
function scan.step(run, config)
	if run.chain then
		local ok, done = pcall(railStep, run.chain, run.standing)
		if not ok then
			run.chain.todo = {}
			if not run.railError then
				run.railError = true
				print("[Stau-Melder] Cannot read train chains: " .. tostring(done))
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
