local turns, neighbors, doors, interiors, portal_definitions, team_spawn, terrain, geometry, random = ...
local sessions = {}

local function snapshot(state)
  state.options = turns.options(state, neighbors, doors, interiors, terrain, geometry)
  return state
end

function new_game(id)
  sessions[id] = turns.new(doors, portal_definitions, team_spawn)
  return snapshot(sessions[id])
end

function game_state(id)
  local state = sessions[id]
  if state then return snapshot(state) end
end

function advance_enemies(id, now)
  local state = sessions[id]
  if not state then return end
  turns.advance_enemies(state, neighbors, doors, geometry, now, random)
  return state.enemyDueAt
end

function play_action(id, revision, player, command, destination, now)
  local state = sessions[id]
  if not state then return { error = "unknown_game" } end
  if revision ~= state.revision then return { error = "stale_state", state = snapshot(state) } end
  local error_code, roll, loot, objective, movement_roll, ability = turns.apply(state, neighbors, doors, interiors, terrain, geometry, random, player, command, destination, now)
  return { error = error_code, state = snapshot(state), roll = roll, loot = loot, objective = objective, movementRoll = movement_roll, ability = ability }
end







