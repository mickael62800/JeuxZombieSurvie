local turns, boards, random = ...
local sessions = {}

local function snapshot(state)
  state.options = turns.options(state, boards[state.map])
  return state
end

function new_game(id)
  sessions[id] = turns.new(boards, random)
  return snapshot(sessions[id])
end

function game_state(id)
  local state = sessions[id]
  if state then return snapshot(state) end
end

function advance_enemies(id, now)
  local state = sessions[id]
  if not state then return end
  turns.advance_enemies(state, boards[state.map], now, random)
  return state.enemyDueAt
end

function play_action(id, revision, player, command, destination, now)
  local state = sessions[id]
  if not state then return { error = "unknown_game" } end
  if revision ~= state.revision then return { error = "stale_state", state = snapshot(state) } end
  -- Changer de mission peut changer de carte : la partie repart de zéro sur le bon plateau.
  local restart = command == "new-game" and (state.phase == "won" or state.phase == "lost")
  if command == "choose-mission" and state.phase == "setup" or restart then
    local fresh = turns.new(boards, random, restart and state.mission.id or destination)
    fresh.revision = state.revision + 1
    sessions[id] = fresh
    return { state = snapshot(fresh) }
  end
  local error_code, roll, loot, objective, movement_roll, ability = turns.apply(state, boards[state.map], random, player, command, destination, now)
  return { error = error_code, state = snapshot(state), roll = roll, loot = loot, objective = objective, movementRoll = movement_roll, ability = ability }
end







