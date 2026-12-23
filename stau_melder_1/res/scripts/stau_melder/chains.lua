-- Reine Rechnung ohne Spiel-API: fasst Wartende zu Ketten zusammen.
local chains = {}

-- stuck: { [Fahrzeug] = steht seit }, blockerOf: { [Fahrzeug] = steht wegen }
-- Ergebnis: Liste aus { root, mutual, since, waiting = { Fahrzeuge, naechstes zuerst } }
function chains.group(stuck, blockerOf)
	local byRoot, list = {}, {}
	for id, since in pairs(stuck) do
		local seen, order, current = { [id] = 1 }, { id }, id
		local mutual = nil
		while blockerOf[current] do
			local ahead = blockerOf[current]
			if seen[ahead] then
				-- Kreis: alle darin blockieren sich gegenseitig, kleinste Nummer vertritt ihn
				mutual, current = {}, ahead
				for i = seen[ahead], #order do
					mutual[order[i]] = true
					current = math.min(current, order[i])
				end
				break
			end
			order[#order + 1] = ahead
			seen[ahead] = #order
			current = ahead
		end
		local group = byRoot[current]
		if not group then
			group = { root = current, mutual = mutual, since = since, waiting = {}, depth = {} }
			byRoot[current] = group
			list[#list + 1] = group
		end
		group.since = math.min(group.since, since)
		if id ~= current then
			group.waiting[#group.waiting + 1] = id
			group.depth[id] = mutual and mutual[id] and 0 or #order
		end
	end
	for _, group in ipairs(list) do
		table.sort(group.waiting, function(a, b)
			if group.depth[a] ~= group.depth[b] then return group.depth[a] < group.depth[b] end
			return a < b
		end)
		group.depth = nil
	end
	-- Groesste Staus zuerst, danach die aeltesten
	table.sort(list, function(a, b)
		if #a.waiting ~= #b.waiting then return #a.waiting > #b.waiting end
		if a.since ~= b.since then return a.since < b.since end
		return a.root < b.root
	end)
	return list
end

return chains
