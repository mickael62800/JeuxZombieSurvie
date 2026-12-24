local turns, board, portal_definitions, team_spawn, random = ...
local sessions = {}

local function snapshot(state)
  state.options = turns.options(state, board)
  return state
end

function new_game(id)
  sessions[id] = turns.new(board.doors, portal_definitions, team_spawn, random)
  return snapshot(sessions[id])
end

function game_state(id)
  local state = sessions[id]
  if state then return snapshot(state) end
end

function advance_enemies(id, now)
  local state = sessions[id]
  if not state then return end
  turns.advance_enemies(state, board, now, random)
  return state.enemyDueAt
end

function play_action(id, revision, player, command, destination, now)
  local state = sessions[id]
  if not state then return { error = "unknown_game" } end
  if revision ~= state.revision then return { error = "stale_state", state = snapshot(state) } end
  if command == "new-game" then
    if state.phase ~= "won" and state.phase ~= "lost" then return { error = "invalid_command", state = snapshot(state) } end
    local fresh = turns.new(board.doors, portal_definitions, team_spawn, random, state.mission.id)
    fresh.revision = state.revision + 1
    sessions[id] = fresh
    return { state = snapshot(fresh) }
  end
  local error_code, roll, loot, objective, movement_roll, ability = turns.apply(state, board, random, player, command, destination, now)
  return { error = error_code, state = snapshot(state), roll = roll, loot = loot, objective = objective, movementRoll = movement_roll, ability = ability }
end







