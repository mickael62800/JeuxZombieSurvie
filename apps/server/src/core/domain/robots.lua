local perception, combat = ...
local robots = {}

local signal_reach = 10
local reactor_limit = 2
local blast_damage = { center = 2, around = 1, robots = 3 }

local function center(board, cell)
  local footprint = board.geometry.cells[cell]
  local first, last = footprint[1], footprint[#footprint]
  return (first.x + last.x) / 2, (first.z + last.z) / 2
end

local function edge_key(from, to)
  return from < to and from .. ":" .. to or to .. ":" .. from
end

--- Obstacle encore debout entre deux cases : une barricade enfoncée par un Titan ne compte plus.
function robots.obstacle(state, terrain, from, to)
  local obstacle = terrain.edges[from] and terrain.edges[from][to]
  if obstacle and obstacle.kind == "barricade" and state.broken[edge_key(from, to)] then return end
  return obstacle
end

-- Le Rôdeur contourne tout, le Rapide saute tous les obstacles, le Titan enfonce portes et barricades. L’eau et le sable mou freinent les deux lourds.
local function crossing(state, board, kind, from, to)
  if not perception.can_cross(state, board.doors, from, to) then return kind == 3 and 2 or nil, "door" end
  if kind == 2 then return 1 end
  local obstacle = robots.obstacle(state, board.terrain, from, to)
  if obstacle and obstacle.kind ~= "barricade" then return end
  if obstacle then return kind == 3 and 2 or nil, "barricade" end
  if board.terrain.water[to] or board.terrain.sand[to] then return 2, "soft" end
  return 1
end

local function paths(state, board, kind, start)
  local distance, step, buckets, done = { [start] = 0 }, {}, { [0] = { start } }, {}
  local range, last = 0, 0
  while range <= last do
    for _, cell in ipairs(buckets[range] or {}) do
      if not done[cell] then
        done[cell] = true
        for _, next_cell in ipairs(board.neighbors[cell]) do
          local cost = crossing(state, board, kind, cell, next_cell)
          local total = cost and range + cost
          if total and (not distance[next_cell] or total < distance[next_cell]) then
            distance[next_cell] = total
            step[next_cell] = step[cell] or next_cell
            buckets[total] = buckets[total] or {}
            table.insert(buckets[total], next_cell)
            last = math.max(last, total)
          end
        end
      end
    end
    range = range + 1
  end
  return distance, step
end

function robots.visible(state, board, cell)
  local result = {}
  for index, player in ipairs(state.players) do
    if player.hp > 0 then
      local range = perception.sight(state, board.neighbors, board.doors, board.geometry, cell, player.cell)
      if range then result[#result + 1] = { index = index, player = player, range = range } end
    end
  end
  return result
end

local function company(state, player)
  local count = 0
  for _, ally in ipairs(state.players) do
    if ally ~= player and ally.hp > 0 and ally.cell == player.cell then count = count + 1 end
  end
  return count
end

-- Le Rapide préfère le survivant isolé puis le plus blessé, le Titan le plus gros groupe, le Rôdeur le plus proche.
local function preference(state, kind, entry)
  local together = company(state, entry.player)
  if kind == 2 then return together * 100 + entry.player.hp * 10 + entry.range end
  if kind == 3 then return entry.range * 10 - together end
  return entry.range
end

local function choose(state, kind, visible)
  local best, score
  for _, entry in ipairs(visible) do
    local value = preference(state, kind, entry) - (entry.player.buffs.taunt and 1000 or 0)
    if not best or value < score then best, score = entry, value end
  end
  return best
end

--- Rôdeurs qui voient un survivant : à la phase des robots, ils donnent sa position au réseau.
function robots.relays(state, board)
  local result = {}
  for index, enemy in ipairs(state.enemies) do
    if enemy.kind == 1 and enemy.hp > 0 and not enemy.blind then
      local seen = choose(state, 1, robots.visible(state, board, enemy.cell))
      if seen then result[#result + 1] = { cell = enemy.cell, target = seen.player.cell, relay = index } end
    end
  end
  return result
end

local function signal(state, distances)
  local best
  for _, entry in ipairs(state.signals) do
    local distance = distances[entry.target]
    if distance and distance <= signal_reach and state.enemies[entry.relay].hp > 0
      and (not best or distance < distances[best.target]) then best = entry end
  end
  return best and best.target
end

local function patrol(enemy, distances, landmarks, random)
  if not enemy.patrol or enemy.patrol == enemy.cell or not distances[enemy.patrol] then
    enemy.patrol = landmarks[random(#landmarks)]
  end
  return enemy.patrol
end

function robots.begin_phase(state, board)
  state.signals = robots.relays(state, board)
  for _, enemy in ipairs(state.enemies) do
    enemy.remaining = enemy.hp > 0 and math.max(0, enemy.budget - (enemy.stunned and 1 or 0)) or 0
    enemy.struck = nil
  end
end

function robots.end_phase(state)
  state.signals = {}
  for _, enemy in ipairs(state.enemies) do
    enemy.stunned, enemy.lame, enemy.disarmed, enemy.blind = nil, nil, nil, nil
  end
end

--- Retire des PV ; rend les PV perdus et si le robot vient de tomber. Un Titan presque détruit perd le contrôle de son réacteur.
function robots.hurt(enemy, amount)
  local dealt = math.min(enemy.hp, amount)
  enemy.hp = enemy.hp - dealt
  enemy.overheat = enemy.kind == 3 and enemy.hp > 0 and enemy.hp <= reactor_limit or nil
  return dealt, dealt > 0 and enemy.hp == 0
end

--- Le blindage couvre le côté vers lequel le Titan avance ; il ne couvre pas son dos ni ses flancs.
function robots.armoured(board, enemy, from)
  if enemy.kind ~= 3 then return false end
  if from == enemy.cell or not enemy.facing then return from ~= enemy.cell end
  local x, z = center(board, enemy.cell)
  local from_x, from_z = center(board, from)
  return (from_x - x) * enemy.facing.x + (from_z - z) * enemy.facing.z > 0
end

local function face(board, enemy, cell)
  if enemy.cell == cell then return end
  local from_x, from_z = center(board, enemy.cell)
  local x, z = center(board, cell)
  x, z = x - from_x, z - from_z
  local length = math.max(math.abs(x), math.abs(z))
  if length > 0 then enemy.facing = { x = x / length, z = z / length } end
end

local function strike(state, enemy, target, random)
  local group = 0
  for _, other in ipairs(state.enemies) do
    if other.kind == 1 and other.hp > 0 and other.cell == enemy.cell then group = group + 1 end
  end
  local victims = {}
  if enemy.kind == 3 then
    for index, player in ipairs(state.players) do
      if player.hp > 0 and player.cell == enemy.cell then victims[#victims + 1] = { index = index, player = player } end
    end
  else
    victims[1] = target
  end
  state.combat = combat.enemy_attack(enemy, victims, enemy.kind == 1 and group > 1, random)
  state.combat.sequence = state.revision + 1
end

local function advance(state, board, enemy, cell)
  local cost, obstacle = crossing(state, board, enemy.kind, enemy.cell, cell)
  if not cost then return false end
  face(board, enemy, cell)
  if obstacle == "door" then
    local door = board.doors[enemy.cell] or board.doors[cell]
    if not (door.inside == enemy.cell and door.outside == cell or door.outside == enemy.cell and door.inside == cell) then door = board.doors[cell] end
    state.doors[door.id] = true
    state.smashed[door.id] = true
  elseif obstacle == "barricade" then
    state.broken[edge_key(enemy.cell, cell)] = true
  end
  if obstacle == "door" or obstacle == "barricade" then
    perception.noise(state, enemy.cell, 2)
    state.enemyIntent = "break"
    enemy.remaining = 1
    return true
  end
  enemy.cell = cell
  if obstacle == "soft" then enemy.remaining = math.min(enemy.remaining, 1) end
  return true
end

local function retreat(state, board, enemy)
  local best, score
  for _, cell in ipairs(board.neighbors[enemy.cell]) do
    if crossing(state, board, enemy.kind, enemy.cell, cell) then
      local seen, taken = robots.visible(state, board, cell), false
      local value = 0
      for _, entry in ipairs(seen) do
        if entry.range == 0 then taken = true end
        value = value - 10 + math.min(entry.range, 5)
      end
      if not taken and (not best or value > score) then best, score = cell, value end
    end
  end
  return best
end

--- Vrai si la prochaine action du robot est un coup porté à un survivant de sa case.
function robots.strikes(state, board, enemy)
  if enemy.blind or enemy.struck or enemy.disarmed then return false end
  local target = choose(state, enemy.kind, robots.visible(state, board, enemy.cell))
  return target ~= nil and target.range == 0
end

--- Distance à vol d’oiseau jusqu’au survivant debout le plus proche.
function robots.nearest_survivor(state, board, cell)
  local x, z = center(board, cell)
  local best = math.huge
  for _, player in ipairs(state.players) do
    if player.hp > 0 then
      local player_x, player_z = center(board, player.cell)
      best = math.min(best, (player_x - x) ^ 2 + (player_z - z) ^ 2)
    end
  end
  return math.sqrt(best)
end

--- Joue une action d’un robot : `enemyMoved` vaut vrai (déplacé), faux (immobile) ou rien (combat).
function robots.act(state, board, enemy, landmarks, random)
  state.enemyMoved, state.enemyIntent = false, nil
  local target = not enemy.blind and choose(state, enemy.kind, robots.visible(state, board, enemy.cell)) or nil
  if enemy.blind then
    state.enemyIntent = "blind"
    enemy.remaining = 1
    return
  end
  local here = target and target.range == 0
  if here and not enemy.struck and not enemy.disarmed then
    state.enemyMoved, state.enemyIntent = nil, "sight"
    strike(state, enemy, target, random)
    if enemy.kind == 3 then enemy.remaining = 1 end
    enemy.struck = enemy.kind ~= 1 or nil
    return
  end
  if enemy.lame then
    state.enemyIntent = "lame"
    enemy.remaining = 1
    return
  end
  if enemy.struck then
    local cell = retreat(state, board, enemy)
    state.enemyIntent = "retreat"
    state.enemyMoved = cell ~= nil and advance(state, board, enemy, cell)
    enemy.remaining = 1
    return
  end
  if here then
    state.enemyIntent = "disarmed"
    enemy.remaining = 1
    return
  end
  local distances, step = paths(state, board, enemy.kind, enemy.cell)
  local goal = target and target.player.cell
  state.enemyIntent = goal and "sight"
  if not goal or not step[goal] then
    goal = signal(state, distances)
    state.enemyIntent = goal and "signal"
  end
  if not goal or goal == enemy.cell then
    goal = perception.loudest(state.noises, distances)
    state.enemyIntent = goal and goal ~= enemy.cell and "noise" or nil
  end
  if not goal or goal == enemy.cell then
    goal = patrol(enemy, distances, landmarks, random)
    state.enemyIntent = "patrol"
    enemy.remaining = 1
  end
  state.enemyMoved = step[goal] ~= nil and advance(state, board, enemy, step[goal])
end

--- Un réacteur instable explose à la fin de la phase des robots, si personne ne l’a achevé.
function robots.blow_reactors(state, board)
  state.blasts = {}
  local unstable = {}
  for _, enemy in ipairs(state.enemies) do
    if enemy.overheat and enemy.hp > 0 then unstable[#unstable + 1] = enemy end
  end
  for _, enemy in ipairs(unstable) do
    if enemy.hp > 0 then
      local reach = { [enemy.cell] = blast_damage.center }
      for _, cell in ipairs(board.neighbors[enemy.cell]) do
        if perception.sight(state, board.neighbors, board.doors, board.geometry, enemy.cell, cell) then reach[cell] = blast_damage.around end
      end
      local victims = {}
      for index, player in ipairs(state.players) do
        if player.hp > 0 and reach[player.cell] then
          local damage = math.min(player.hp, reach[player.cell])
          player.hp = player.hp - damage
          victims[#victims + 1] = { player = index, damage = damage }
        end
      end
      enemy.hp, enemy.overheat = 0, nil
      for _, other in ipairs(state.enemies) do
        if other.hp > 0 and reach[other.cell] then robots.hurt(other, blast_damage.robots) end
      end
      state.blasts[#state.blasts + 1] = { cell = enemy.cell, victims = victims, sequence = state.revision + 1 }
    end
  end
end

--- Repousse les robots d’une case ; un Titan ne bouge que si `heavy` est vrai.
function robots.shove(state, board, from, to, heavy)
  local moved = 0
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == from and (enemy.kind ~= 3 or heavy) then
      enemy.cell, enemy.stunned = to, true
      moved = moved + 1
    end
  end
  return moved
end

-- Le réseau observe les attaques d’une manche, annonce sa parade, puis l’applique à la manche suivante.
local study_threshold = 3
function robots.adapt(state)
  local network = state.network
  local ranged, melee = network.ranged, network.melee
  network.active = network.next
  network.next = nil
  if ranged >= study_threshold and ranged > melee then network.next = "ranged"
  elseif melee >= study_threshold and melee > ranged then network.next = "melee" end
  network.ranged, network.melee = 0, 0
end

return robots
