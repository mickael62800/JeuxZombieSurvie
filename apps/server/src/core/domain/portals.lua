local portals = {}

local types = {
  { name = "Rôdeur", hp = 1, actions = 2, biteDamage = 1 },
  { name = "Rapide", hp = 2, actions = 1, biteDamage = 2 },
  { name = "Titan", hp = 3, actions = 1, biteDamage = 3 }
}
local function draw_card(random)
  local roll = random(100)
  local kind = 1
  if roll > 95 then
    kind = 3
  elseif roll > 65 then
    kind = 2
  end
  return { kind = kind, count = random(2) }
end

function portals.enemy(kind, cell)
  local enemy = types[kind]
  return {
    kind = kind, name = enemy.name, cell = cell, hp = enemy.hp, maxHp = enemy.hp,
    budget = enemy.actions, remaining = enemy.actions, biteDamage = enemy.biteDamage
  }
end

function portals.new(definitions)
  local result = {}
  for index, portal in ipairs(definitions) do
    result[index] = { name = portal.name, cell = portal.cell, reserve = { 0, 0, 0 } }
  end
  return result
end

local function spawn(state, location, mode, kind, count)
  if not state.pendingAppearance then
    state.pendingAppearance = { firstEnemy = #state.enemies + 1, cards = {} }
  end
  local cards = state.pendingAppearance.cards
  local card
  for _, existing in ipairs(cards) do
    if existing.name == location.name and existing.mode == mode then card = existing break end
  end
  if not card then
    card = { name = location.name, mode = mode, counts = { 0, 0, 0 } }
    cards[#cards + 1] = card
  end
  card.counts[kind] = card.counts[kind] + count
  for _ = 1, count do
    state.enemies[#state.enemies + 1] = portals.enemy(kind, location.cell)
  end
end

function portals.ambush(state, cell)
  spawn(state, { name = "Haie · " .. cell, cell = cell }, "ambush", 1, 1)
end

function portals.finish_appearance(state, now)
  local appearance = state.pendingAppearance
  if not appearance then return end
  state.pendingAppearance = nil
  appearance.cardDuration = 3000
  local delay = 0
  for _, card in ipairs(appearance.cards) do
    if card.mode == "building" or card.mode == "ambush" then delay = 1600 break end
  end
  appearance.startsAt = now + delay
  appearance.endsAt = appearance.startsAt + appearance.cardDuration * #appearance.cards
  state.appearance = appearance
end

function portals.draw(state, random, immediate, multiplier)
  local portal = state.portals[random(#state.portals)]
  local card = draw_card(random)
  local count = math.floor(card.count * multiplier)
  if count == 0 then return end
  if immediate then
    spawn(state, portal, "immediate", card.kind, count)

  else
    portal.reserve[card.kind] = portal.reserve[card.kind] + count
  end

end

function portals.trigger(state, cell)
  for _, portal in ipairs(state.portals) do
    if portal.cell == cell then
      for kind, count in ipairs(portal.reserve) do
        if count > 0 then
          spawn(state, portal, "horde", kind, count)
          portal.reserve[kind] = 0

        end
      end
      return
    end
  end
end

function portals.reveal_building(state, door, random)
  for _, cell in ipairs(door.spawnCells) do
    local card = draw_card(random)
    local room = { name = door.name, cell = cell }
    spawn(state, room, "building", card.kind, card.count)

  end
end

function portals.has_reserves(state)
  for _, portal in ipairs(state.portals) do
    for _, count in ipairs(portal.reserve) do
      if count > 0 then return true end
    end
  end
  return false
end

return portals








