local cards, combat, portals, missions, progression, perception, classes, robots, specials = ...
local turns = {}
local action_interval_ms = 1800
local move_interval_ms = 900
local enemy_intro_ms = 3000
local paid_commands = { ["open-door"] = true, search = true, attack = true, craft = true, ["throw-item"] = true, ["give-item"] = true, interact = true }
local special_commands = { mark = true, revive = true, adrenaline = true, shove = true, fury = true, taunt = true, ["close-door"] = true }

-- Des robots se cachent derrière les haies et les dunes, pas derrière un rempart.
local hideouts = { hedge = "Haie", crest = "Dune" }

--- Une tempête revient toutes les `every` manches ; `rounds` dit dans combien de manches.
local function storm(board, round)
  if not board.storm then return end
  local rounds = -round % board.storm
  return { active = rounds == 0, rounds = rounds }
end

function turns.new(boards, random, mission_id)
  local mission = missions.new(mission_id, random)
  local board = boards[mission.map]
  local doors, team_spawn = board.doors, board.spawn
  local open_doors = {}
  for id in pairs(doors) do open_doors[id] = false end
  local actions_per_turn = progression.actions_per_turn(1)
  local state = {
    map = mission.map, storm = storm(board, 1),
    round = 1, active = 1, actions = actions_per_turn, actionLimit = actions_per_turn, revision = 0, phase = "setup",
    doors = open_doors, catalog = cards.catalog, classes = classes.catalog, combinations = cards.combinations,
    players = {
      cards.player(team_spawn, "basic_rifle"),
      cards.player(team_spawn, "pistol"),
      cards.player(team_spawn, "baton")
    },
    portals = portals.new(board.portals),
    robots = portals.robots, network = { ranged = 0, melee = 0 }, signals = {}, blasts = {},
    broken = {}, smashed = {}, explored = {},
    enemies = {}, noises = {}, fires = {}, recipes = cards.recipes, missions = missions.catalog, mission = mission
  }
  for index, class_id in ipairs({ "marksman", "medic", "brawler" }) do
    classes.initialize(state.players[index], class_id)
  end
  missions.update(state)
  return state
end

local function start_player(state, index, random)
  local player = state.players[index]
  local rush = player.buffs.rush or 0
  classes.begin_turn(player)
  if player.classId == "marksman" then specials.clear_marks(state) end
  state.phase = "players"
  state.active = index
  state.actionLimit = progression.actions_per_turn(player.level) + cards.bonus(player, "bonusActions") + rush
  state.actions = state.actionLimit
  portals.draw(state, random, false, progression.threat(state.players).multiplier)
end

local function next_player(state, after)
  for index = after + 1, #state.players do
    if state.players[index].hp > 0 then return index end
  end
end

local function movement(state, board, player, to)
  local neighbors, doors, terrain = board.neighbors, board.doors, board.terrain
  local from = player.cell
  local adjacent = false
  for _, cell in ipairs(neighbors[from]) do
    if cell == to then adjacent = true break end
  end
  if not adjacent then return nil, "invalid_move" end
  if not perception.can_cross(state, doors, from, to) then return nil, "door_closed" end

  local obstacle = robots.obstacle(state, terrain, from, to)
  local water = terrain.water[to] == true
  local base = math.max(obstacle and obstacle.cost or 1, water and 2 or 1)
  local enemies = 0
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == from then enemies = enemies + 1 end
  end
  local escape_multiplier = player.buffs.escape and 1 or math.max(1, enemies * 2)
  local hideout = obstacle and hideouts[obstacle.kind]
  local ambush = hideout and #robots.visible(state, board, to) == 0
  return {
    cell = to, cost = base * escape_multiplier, enemies = enemies,
    obstacle = obstacle and obstacle.kind, water = water, ambush = ambush == true
  }
end

local function nearby_ally(state, shooter)
  for index, player in ipairs(state.players) do
    if player ~= shooter and player.hp > 0 and player.cell == shooter.cell then
      return index, player
    end
  end
end

local function can_throw(state, neighbors, doors, geometry, player, cell)
  local range = perception.sight(state, neighbors, doors, geometry, player.cell, cell)
  return range and range <= 2
end

function turns.options(state, board)
  local neighbors, doors, interiors, geometry = board.neighbors, board.doors, board.interiors, board.geometry
  local options = { targets = {}, moves = {}, throwTargets = {}, specials = {}, relays = {}, canSearch = false, threat = progression.threat(state.players) }
  if state.phase == "players" then options.relays = robots.relays(state, board) end
  if state.phase ~= "players" or state.pendingLoot then return options end
  options.specials = specials.list(state, board, state.active)
  if state.actions < 1 then return options end
  local player = state.players[state.active]
  options.searchError = cards.search_error(state, player, interiors)
  options.canSearch = not options.searchError
  options.objective = missions.interaction(state, player)
  for _, item in ipairs(player.bag) do
    if cards.catalog[item].throwable then
      for cell in pairs(geometry.cells) do
        if can_throw(state, neighbors, doors, geometry, player, cell) then
          options.throwTargets[#options.throwTargets + 1] = cell
        end
      end
      table.sort(options.throwTargets)
      break
    end
  end
  for _, destination in ipairs(neighbors[player.cell]) do
    local option = movement(state, board, player, destination)
    if option then options.moves[#options.moves + 1] = option end
  end
  local target_cells = {}
  for _, enemy in ipairs(state.enemies) do
    local range = perception.sight(state, neighbors, doors, geometry, player.cell, enemy.cell)
    if enemy.hp > 0 and range then
      local target = target_cells[enemy.cell]
      if target then
        target.count = target.count + 1
        target.armoured = target.armoured or not enemy.marked and robots.armoured(board, enemy, player.cell)
      else
        local weapons = combat.weapons(player, range, state.network)
        if #weapons > 0 then
          local ally_present = range == 0 and nearby_ally(state, player) ~= nil
          for _, weapon in ipairs(weapons) do
            weapon.friendlyFire = ally_present and weapon.mode == "ranged"
          end
          target = { cell = enemy.cell, count = 1, range = range, weapons = weapons, defenseDice = combat.defense_dice(player),
            canAim = player.classId == "marksman", armoured = not enemy.marked and robots.armoured(board, enemy, player.cell) }
          target_cells[enemy.cell] = target
          options.targets[#options.targets + 1] = target
        end
      end
    end
  end
  return options
end

local function resolve_fires(state)
  for _, fire in ipairs(state.fires) do
    local owner = state.players[fire.player]
    local previous_kills = state.mission.kills
    for _, enemy in ipairs(state.enemies) do
      if enemy.cell == fire.cell and enemy.hp > 0 then
        local _, destroyed = robots.hurt(enemy, 2)
        if destroyed then
          progression.award(owner, 1)
          owner.kills = owner.kills + 1
        end
      end
    end
    missions.update(state)
    if previous_kills < state.mission.requiredKills and state.mission.kills >= state.mission.requiredKills then
      progression.award(owner, 3)
    end
  end
  state.fires = {}
end

local function lost(state)
  if next_player(state, 0) then return false end
  state.phase = "lost"
  state.enemyDueAt, state.activeEnemy, state.enemyMoved, state.enemyIntent, state.enemyMovers = nil, nil, nil, nil, nil
  return true
end

-- Une ronde passe par les accès des robots et les lieux que l’équipe finira par visiter.
local function landmarks(state)
  local cells = { state.mission.exit or state.mission.hold.cell }
  for _, portal in ipairs(state.portals) do cells[#cells + 1] = portal.cell end
  for _, item in ipairs(state.mission.objects) do cells[#cells + 1] = item.cell end
  return cells
end

local function finish_round(state, board, now, random)
  resolve_fires(state)
  robots.blow_reactors(state, board)
  missions.update(state)
  if lost(state) then return end
  robots.end_phase(state)
  robots.adapt(state)
  local multiplier = progression.threat(state.players).multiplier
  local waves = state.mission.waves
  for _ = 1, math.floor(waves * state.round) - math.floor(waves * (state.round - 1)) do portals.draw(state, random, true, multiplier) end
  state.noises = {}
  if missions.hold_round(state) then
    for _ = 1, state.mission.hold.waves do portals.converge(state, random, state.mission.hold.streets, math.max(1, multiplier)) end
    perception.noise(state, state.mission.hold.cell, 3)
  end
  portals.finish_appearance(state, now)
  state.round = state.round + 1
  state.storm = storm(board, state.round)
  start_player(state, next_player(state, 0), random)
  state.activeEnemy, state.enemyDueAt, state.enemyMoved, state.enemyIntent, state.enemyMovers = nil, nil, nil, nil, nil
end

--- Fait bouger d’un pas tous les robots de la liste ; rend le nombre de déplacements.
-- La caméra suit celui qui finit le plus près d’un survivant.
local function move_together(state, board, group, random)
  local places = landmarks(state)
  local movers, focus, intent, nearest = 0, nil, nil, nil
  for _, index in ipairs(group) do
    local enemy = state.enemies[index]
    robots.act(state, board, enemy, places, random)
    enemy.remaining = enemy.remaining - 1
    if state.enemyMoved then
      movers = movers + 1
      local distance = robots.nearest_survivor(state, board, enemy.cell)
      if not nearest or distance < nearest then focus, intent, nearest = index, state.enemyIntent, distance end
    end
  end
  if movers == 0 then return 0 end
  state.activeEnemy, state.enemyMoved, state.enemyIntent, state.enemyMovers = focus, true, intent, movers
  return movers
end

--- Un temps de la phase des robots : ils avancent tous ensemble, puis frappent un par un, puis se replient ensemble.
function turns.advance_enemies(state, board, now, random)
  if state.phase ~= "enemies" or now < state.enemyDueAt then return end
  state.enemyIntro, state.enemyMovers = nil, nil

  local played
  while not played do
    local approaching, retreating, striker = {}, {}, nil
    for index, enemy in ipairs(state.enemies) do
      if enemy.hp > 0 and enemy.remaining > 0 then
        if robots.strikes(state, board, enemy) then striker = striker or index
        elseif enemy.struck then retreating[#retreating + 1] = index
        else approaching[#approaching + 1] = index end
      end
    end
    if #approaching > 0 then
      played = move_together(state, board, approaching, random) > 0
    elseif striker then
      local enemy = state.enemies[striker]
      state.activeEnemy = striker
      robots.act(state, board, enemy, {}, random)
      enemy.remaining = enemy.remaining - 1
      played = true
    elseif #retreating > 0 then
      played = move_together(state, board, retreating, random) > 0
    else break end
  end

  if played then
    state.enemyDueAt = now + (state.enemyMoved and move_interval_ms or action_interval_ms)
    lost(state)
  else
    finish_round(state, board, now, random)
  end
  missions.update(state)
  state.revision = state.revision + 1
end

local function finish_turn(state, board, now, random)
  local next_index = next_player(state, state.active)
  if next_index then
    start_player(state, next_index, random)
    return
  end
  local first_enemy, nearest
  robots.begin_phase(state, board)
  for index, enemy in ipairs(state.enemies) do
    local distance = enemy.hp > 0 and robots.nearest_survivor(state, board, enemy.cell)
    if distance and (not nearest or distance < nearest) then first_enemy, nearest = index, distance end
  end
  state.phase = "enemies"
  state.enemyIntro = true
  state.actions = 0
  state.activeEnemy = first_enemy
  state.enemyDueAt = now + enemy_intro_ms
end

local function open_door(state, doors, player, destination, random)
  local door = doors[destination]
  if not door or (player.cell ~= door.inside and player.cell ~= door.outside) then return "door_out_of_reach" end
  if state.doors[door.id] then return "door_already_open" end
  -- Le Combattant enfonce la porte d’un coup d’épaule : pas de jet.
  local forced = player.classId == "brawler"
  local value = forced and 6 or random(6)
  local opened = value >= door.threshold
  state.doors[door.id] = opened
  if opened and not state.explored[door.id] then
    state.explored[door.id] = true
    portals.reveal_building(state, door, random)
  end
  return nil, { value = value, opened = opened, forced = forced or nil }
end

local function attack(state, board, player, destination, weapon, aim, random)
  local occupied = false
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == destination then occupied = true break end
  end
  if not occupied then return "invalid_target" end
  local range = perception.sight(state, board.neighbors, board.doors, board.geometry, player.cell, destination)
  if not range then return "no_line_of_sight" end
  if aim and player.classId ~= "marksman" then return "invalid_command" end
  local result = combat.attack(player, state.enemies, destination, range, weapon, {
    network = state.network, aim = aim, hurt = robots.hurt, armoured = function(enemy) return robots.armoured(board, enemy, player.cell) end
  }, random)
  if not result then return "out_of_range" end
  if range == 0 and result.ranged and result.dice[1] == 1 then
    local index, ally = nearby_ally(state, player)
    if ally then
      ally.hp = ally.hp - 1
      result.friendlyFire = { player = index, damage = 1 }
    end
  end
  result.sequence = state.revision + 1
  state.combat = result
  local mode = result.ranged and "ranged" or "melee"
  state.network[mode] = state.network[mode] + 1
  if result.ranged then
    perception.noise(state, player.cell, 3)
  elseif result.hits > 0 then
    specials.rage(player, 1 + (result.eliminated > 0 and 1 or 0))
  end
  if result.eliminated > 0 then
    progression.award(player, result.eliminated)
    player.kills = player.kills + result.eliminated
  end
end

local function search(state, player, interiors, random)
  local item = missions.object_at(state, player.cell, "search")
  if not item then return cards.search(state, player, interiors, random) end
  local error_code = cards.search_error(state, player, interiors)
  if error_code then return error_code end
  item.found = true
  progression.award(player, 3)
  cards.consume_search(player, random)
  return nil, nil, item.name
end

function turns.apply(state, board, random, player_index, command, destination, now)
  local neighbors, doors, interiors, geometry = board.neighbors, board.doors, board.interiors, board.geometry
  if command == "start-game" then
    if state.phase ~= "setup" or player_index ~= state.active then return "invalid_command" end
    state.phase = "players"
    portals.draw(state, random, false, progression.threat(state.players).multiplier)
    state.revision = state.revision + 1
    return
  end
  if state.appearance and now < state.appearance.endsAt then return "appearance_in_progress" end
  if state.phase ~= "players" then return "not_player_phase" end
  if player_index ~= state.active then return "wrong_turn" end
  if state.pendingLoot and command ~= "resolve-loot" then return "loot_pending" end
  if paid_commands[command] and state.actions < 1 then return "not_enough_actions" end

  local player = state.players[player_index]
  local error_code, door_roll, loot, objective, movement_roll, ability
  local action_cost = 1
  local previous_budget = progression.actions_per_turn(player.level)
  if command == "move" or command == "confirm-move" or command == "cross-barricade" then
    local option, invalid = movement(state, board, player, destination)
    if invalid then return invalid end
    if option.cost > 1 and command == "move" then return "confirm_crossing" end
    if state.actions < option.cost then return "not_enough_actions" end
    action_cost = option.cost
    if option.enemies > 0 then player.buffs.escape = nil end
    player.cell, player.moved = destination, true
    if option.ambush then
      local value = random(6)
      movement_roll = { value = value, spawned = value == 1 }
      if movement_roll.spawned then portals.ambush(state, destination, hideouts[option.obstacle]) end
    end
    portals.trigger(state, destination)
  elseif command == "open-door" then
    error_code, door_roll = open_door(state, doors, player, destination, random)
  elseif command == "search" then
    error_code, loot, objective = search(state, player, interiors, random)
    if loot then state.pendingLoot = loot end
  elseif command == "interact" then
    error_code, objective = missions.interact(state, player)
    if objective then progression.award(player, 3) end
  elseif command == "resolve-loot" then
    if not state.pendingLoot then return "no_pending_loot" end
    action_cost = 0
    error_code = cards.resolve_loot(player, state.pendingLoot, destination)
    if not error_code then state.pendingLoot = nil end
  elseif command == "attack" then
    local weapon, cell = destination:match("^(%a+):([A-Z]%d+)")
    if not weapon then return "invalid_command" end
    error_code = attack(state, board, player, cell, weapon, destination:match("^%a+:%w+:(%a+)$"), random)
  elseif command == "craft" then
    error_code, loot = cards.craft(player, destination)
  elseif command == "give-item" then
    local slot, recipient_id = destination:match("^([1-6]):([1-3])$")
    local recipient = recipient_id and state.players[tonumber(recipient_id)]
    if not recipient or recipient == player or recipient.hp <= 0 or recipient.cell ~= player.cell then
      return "invalid_recipient"
    end
    error_code = cards.give(player, recipient, tonumber(slot))
  elseif command == "throw-item" then
    local index, cell = destination:match("^([1-6]):([A-Z]%d+)$")
    index = tonumber(index)
    local item = index and player.bag[index]
    if not item or not cards.catalog[item].throwable then return "unknown_card" end
    if not can_throw(state, neighbors, doors, geometry, player, cell) then return "invalid_throw" end
    if item == "fire_vial" then
      for _, fire in ipairs(state.fires) do
        if fire.cell == cell then return "fire_exists" end
      end
      state.fires[#state.fires + 1] = { cell = cell, player = player_index }
    else
      perception.noise(state, cell, 3)
    end
    table.remove(player.bag, index)
  elseif command == "choose-skill" then
    action_cost = 0
    error_code = classes.choose(player, destination)
  elseif command == "use-skill" then
    local allies = {}
    for _, ally in ipairs(state.players) do
      if ally.hp > 0 then
        local range = perception.sight(state, neighbors, doors, geometry, player.cell, ally.cell)
        if range and range <= 1 then allies[#allies + 1] = ally end
      end
    end
    local before = 0
    for _, ally in ipairs(allies) do before = before - ally.hp end
    error_code, action_cost, ability = classes.use(state, player, destination, allies)
    for _, ally in ipairs(allies) do before = before + ally.hp end
    specials.care(player, before)
  elseif special_commands[command] then
    error_code, action_cost, ability = specials.use(state, board, player_index, command, destination)
  elseif command == "end-turn" then
    action_cost = 0
  else
    action_cost = 0
    error_code = cards.change(player, command, destination)
  end
  if error_code then return error_code end
  if command == "move" or command == "confirm-move" or command == "cross-barricade" or command == "search" then
    perception.noise(state, player.cell, 1)
  elseif command == "open-door" or command == "interact" or command == "close-door" then
    perception.noise(state, player.cell, door_roll and door_roll.forced and 3 or 2)
  end
  state.actions = state.actions - action_cost
  local previous_kills = state.mission.kills
  missions.update(state)
  if previous_kills < state.mission.requiredKills and state.mission.kills >= state.mission.requiredKills then
    progression.award(player, 3)
  end
  local gained_actions = progression.actions_per_turn(player.level) - previous_budget
  state.actionLimit = state.actionLimit + gained_actions
  state.actions = state.actions + gained_actions
  if state.phase == "players" and command == "end-turn" then
    finish_turn(state, board, now, random)
  end
  state.revision = state.revision + 1
  portals.finish_appearance(state, now)
  if state.enemyDueAt and state.appearance and now < state.appearance.endsAt then
    state.enemyDueAt = state.appearance.endsAt + action_interval_ms
  end
  return nil, door_roll, loot, objective, movement_roll, ability
end

return turns




















