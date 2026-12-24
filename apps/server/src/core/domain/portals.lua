local portals = {}

local types = {
  { name = "Rôdeur", hp = 1, actions = 2, hit = 5, biteDamage = 1, trait = "Relais du réseau",
    description = "S’il te voit, il transmet ta position aux robots à dix cases. Détruis-le avant la fin de la manche pour couper le signal. À plusieurs sur une case, ils touchent à 4+." },
  { name = "Rapide", hp = 2, actions = 3, hit = 4, biteDamage = 2, trait = "Chasseur",
    description = "Saute haies, dunes, remparts et barricades, court sur l’eau et le sable. Vise le survivant isolé, frappe une fois puis se replie." },
  { name = "Titan", hp = 5, actions = 1, hit = 3, biteDamage = 2, trait = "Forteresse",
    description = "Blindé de face : 1 dégât de moins par touche, sauf au contact ou dans le dos. Frappe toute la case, enfonce portes et barricades. À 2 PV ou moins, son réacteur explose à la fin du tour des robots." }
}
local reserve_limit = 4

portals.robots = types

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
    budget = enemy.actions, remaining = enemy.actions, hit = enemy.hit, biteDamage = enemy.biteDamage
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

function portals.ambush(state, cell, place)
  spawn(state, { name = place .. " · " .. cell, cell = cell }, "ambush", 1, 1)
end

function portals.finish_appearance(state, now)
  local appearance = state.pendingAppearance
  if not appearance then return end
  state.pendingAppearance = nil
  -- Une grosse vague ne bloque pas l’écran : ses cartes se partagent six secondes.
  appearance.cardDuration = math.max(700, math.min(2400, 6000 // #appearance.cards))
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
  if portal.closed then return end
  local card = draw_card(random)
  local count = math.ceil(card.count * multiplier)
  if immediate then
    spawn(state, portal, "immediate", card.kind, count)

  else
    local held = portal.reserve[1] + portal.reserve[2] + portal.reserve[3]
    portal.reserve[card.kind] = portal.reserve[card.kind] + math.min(count, reserve_limit - held)
  end

end

--- Fait surgir des robots par une rue tirée au sort : la balise allumée attire ceux qui rôdent autour.
function portals.converge(state, random, streets, multiplier)
  local cell = streets[random(#streets)]
  local card = draw_card(random)
  spawn(state, { name = "Rue · " .. cell, cell = cell }, "immediate", card.kind, math.ceil(card.count * multiplier))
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








