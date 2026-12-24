local perception, robots, progression = ...
local specials = {}

local max_rage = 5
local fury_cost = 3
local heavy_shove_cost = 2
local fury_dice = 2

local function robots_on(state, cell, kind)
  local count = 0
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == cell and (not kind or enemy.kind == kind) then count = count + 1 end
  end
  return count
end

local function sight(state, board, from, to)
  return perception.sight(state, board.neighbors, board.doors, board.geometry, from, to)
end

local function mark_targets(state, board, player)
  local cells, seen = {}, {}
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and not seen[enemy.cell] and sight(state, board, player.cell, enemy.cell) then
      seen[enemy.cell] = true
      cells[#cells + 1] = enemy.cell
    end
  end
  return cells
end

local function shove_targets(state, board, player)
  local light = robots_on(state, player.cell) - robots_on(state, player.cell, 3)
  if light == 0 and (robots_on(state, player.cell, 3) == 0 or player.rage < heavy_shove_cost) then return {} end
  local cells = {}
  for _, cell in ipairs(board.neighbors[player.cell]) do
    if perception.can_cross(state, board.doors, player.cell, cell) and not perception.has_hedge(board.geometry.edges, player.cell, cell) then
      cells[#cells + 1] = cell
    end
  end
  return cells
end

local function near_door(state, board, player)
  for id, door in pairs(board.doors) do
    if (door.inside == player.cell or door.outside == player.cell) and state.doors[id] and not state.smashed[id] then return id end
  end
end

--- Actions propres à la classe du survivant, avec leurs cibles et la raison d’une indisponibilité.
function specials.list(state, board, index)
  local player = state.players[index]
  local result = {}
  local function add(entry)
    if not entry.hint and state.actions < entry.cost then entry.hint = "Actions insuffisantes." end
    entry.available = entry.hint == nil
    result[#result + 1] = entry
  end
  local used = player.usedSpecials

  if player.classId == "marksman" then
    local targets = mark_targets(state, board, player)
    add({
      id = "mark", name = "Marquer", cost = 0, targets = targets,
      description = "Désigne le robot le plus solide d’une case visible : l’équipe le vise en premier, +1 dégât par touche, blindage ignoré.",
      hint = used.mark and "Déjà utilisé ce tour." or #targets == 0 and "Aucun robot en vue." or nil
    })
  elseif player.classId == "medic" then
    for other, ally in ipairs(state.players) do
      local name = state.classes[ally.classId].name
      if ally.hp <= 0 and ally.cell == player.cell then
        add({ id = "revive", destination = tostring(other), name = "Relever · " .. name, cost = 2, description = "Remet l’allié debout avec 1 PV." })
      elseif ally ~= player and ally.hp > 0 then
        local range = sight(state, board, player.cell, ally.cell)
        if range and range <= 1 then
          add({
            id = "adrenaline", destination = tostring(other), name = "Adrénaline · " .. name, cost = 1,
            description = "Donne 1 action de plus au prochain tour de l’allié.",
            hint = used.adrenaline and "Déjà utilisé ce tour." or ally.buffs.rush and "Effet déjà prêt." or nil
          })
        end
      end
    end
  elseif player.classId == "brawler" then
    local targets = shove_targets(state, board, player)
    add({
      id = "shove", name = "Repousser", cost = 1, targets = targets,
      description = "Projette les robots de ta case sur une case voisine et leur retire 1 action. Un Titan ne bouge que contre 2 points de rage.",
      hint = #targets == 0 and (robots_on(state, player.cell, 3) > 0 and "Il faut 2 points de rage contre un Titan." or "Aucun robot sur ta case.") or nil
    })
    add({
      id = "fury", name = "Fureur", cost = 0, description = "Dépense 3 points de rage : 2 dés de plus à ta prochaine attaque de mêlée.",
      hint = player.buffs.fury and "Effet déjà prêt." or player.rage < fury_cost and "Il faut 3 points de rage." or nil
    })
    add({
      id = "taunt", name = "Provoquer", cost = 0, description = "Les robots qui te voient te visent en premier. Bruit fort, 1 point de rage et 1 dé de défense.",
      hint = used.taunt and "Déjà utilisé ce tour." or nil
    })
  end

  local door = near_door(state, board, player)
  if door then
    add({ id = "close-door", destination = door, name = "Fermer la porte", cost = 1, description = "Seul un Titan peut enfoncer une porte fermée." })
  end
  return result
end

function specials.rage(player, amount)
  if player.rage then player.rage = math.min(max_rage, player.rage + amount) end
end

--- Le Médecin progresse en soignant : 1 niveau pour 2 PV rendus.
function specials.care(player, restored)
  if not player.care or restored <= 0 then return end
  player.care = player.care + restored
  progression.award(player, math.floor(player.care / 2))
  player.care = player.care % 2
end

local effects = {}

function effects.mark(state, _, player, cell)
  local best
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == cell and (not best or enemy.hp > best.hp) then best = enemy end
  end
  specials.clear_marks(state)
  best.marked = true
  player.usedSpecials.mark = true
end

function effects.revive(state, _, player, index)
  local ally = state.players[tonumber(index)]
  ally.hp, ally.buffs = 1, {}
  progression.award(player, 2)
end

function effects.adrenaline(state, _, player, index)
  state.players[tonumber(index)].buffs.rush = 1
  player.usedSpecials.adrenaline = true
end

function effects.shove(state, board, player, cell)
  local heavy = robots_on(state, player.cell, 3) > 0 and player.rage >= heavy_shove_cost
  if heavy then player.rage = player.rage - heavy_shove_cost end
  robots.shove(state, board, player.cell, cell, heavy)
end

function effects.fury(_, _, player)
  player.rage = player.rage - fury_cost
  player.buffs.fury = fury_dice
end

function effects.taunt(state, _, player)
  player.usedSpecials.taunt = true
  player.buffs.taunt = 1
  player.buffs.guard = (player.buffs.guard or 0) + 1
  specials.rage(player, 1)
  perception.noise(state, player.cell, 3)
end

effects["close-door"] = function(state, _, _, id)
  state.doors[id] = false
end

function specials.clear_marks(state)
  for _, enemy in ipairs(state.enemies) do enemy.marked = nil end
end

--- Joue une action de classe si elle figure parmi celles que le survivant peut utiliser maintenant.
function specials.use(state, board, index, id, destination)
  for _, entry in ipairs(specials.list(state, board, index)) do
    if entry.id == id and (not entry.destination or entry.destination == destination) then
      if not entry.available then return "special_unavailable" end
      if entry.targets then
        local valid = false
        for _, cell in ipairs(entry.targets) do if cell == destination then valid = true break end end
        if not valid then return "invalid_target" end
      end
      effects[id](state, board, state.players[index], destination)
      return nil, entry.cost, entry.name
    end
  end
  return "special_unavailable"
end

return specials
