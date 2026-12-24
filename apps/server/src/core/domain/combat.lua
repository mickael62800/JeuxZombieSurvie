local cards = ...
local combat = {}
local defense_threshold = 5

-- Tenir sa position aide la Tireuse ; le réseau, lui, protège ses robots contre l’attaque qu’il a étudiée.
function combat.weapons(player, distance, network)
  local steady = player.classId == "marksman" and not player.moved and 1 or 0
  local function threshold(base, mode)
    return math.min(6, math.max(2, base) + (network and network.active == mode and 1 or 0))
  end
  local buffs = player.buffs
  local weapons = {}
  if distance <= 1 and (buffs.strike or buffs.sweep) then
    weapons[#weapons + 1] = { id = "skill", name = "Frappe de mêlée", mode = "melee", dice = (buffs.sweep or 1) + (buffs.fury or 0), hit = threshold(4, "melee"), damage = buffs.strike or 1, min = 0, max = 1 }
  end
  for _, hand in ipairs({ "left", "right" }) do
    local card = cards.catalog[player[hand]]
    if card and card.mode and distance >= card.min and distance <= card.max + (card.mode == "ranged" and (buffs.range or 0) or 0) then
      local accessory = cards.catalog[player.attachments[hand]]
      local ranged = card.mode == "ranged"
      weapons[#weapons + 1] = {
        id = hand, name = card.name, mode = card.mode,
        min = card.min, max = card.max + (ranged and (buffs.range or 0) or 0),
        dice = card.dice + (accessory and accessory.bonusDice or 0) + (ranged and (buffs.dice or 0) or (buffs.fury or 0)),
        hit = threshold(card.hit - (accessory and accessory.hitReduction or 0) - (ranged and (buffs.accuracy or 0) + steady or 0), card.mode),
        damage = math.min(3, card.damage + (accessory and accessory.bonusDamage or 0) + (ranged and (buffs.damage or 0) or 0))
      }
    end
  end
  return weapons
end

local function throw(dice, count, threshold, random)
  local hits = 0
  for _ = 1, count do
    local face = random(6)
    dice[#dice + 1] = face
    if face >= threshold then hits = hits + 1 end
  end
  return hits
end

combat.aims = { legs = "lame", weapon = "disarmed", sensor = "blind" }

--- Attaque d’une case. `context` donne l’état du réseau, la partie visée, le blindage et la perte de PV d’un robot.
function combat.attack(player, enemies, cell, distance, weapon_id, context, random)
  local weapon
  for _, available in ipairs(combat.weapons(player, distance, context.network)) do
    if available.id == weapon_id then weapon = available break end
  end
  if not weapon then return nil end

  local targets = {}
  for index, enemy in ipairs(enemies) do
    if enemy.cell == cell and enemy.hp > 0 then targets[#targets + 1] = { enemy = enemy, index = index } end
  end
  table.sort(targets, function(first, second)
    local a, b = first.enemy, second.enemy
    if (a.marked == true) ~= (b.marked == true) then return a.marked == true end
    if a.hp ~= b.hp then return a.hp < b.hp end
    if a.kind ~= b.kind then return a.kind < b.kind end
    return first.index < second.index
  end)

  local dice, damage, eliminated = {}, 0, 0
  local target_index = 1
  local buffs = player.buffs
  local ranged = weapon.mode == "ranged"
  local hit = context.aim and math.min(6, weapon.hit + 1) or weapon.hit
  local hits, blocked = 0, 0
  for _ = 1, weapon.dice do
    local face = random(6)
    dice[#dice + 1] = face
    local target = targets[target_index] and targets[target_index].enemy
    if target and face >= hit then
      hits = hits + 1
      if context.aim then target[combat.aims[context.aim]] = true end
      local power = weapon.damage + (target.marked and 1 or 0)
      if not target.marked and context.armoured(target) then power, blocked = power - 1, blocked + 1 end
      local dealt, destroyed = context.hurt(target, math.max(0, power))
      damage = damage + dealt
      if destroyed then
        eliminated = eliminated + 1
        target_index = target_index + 1
      end
    end
  end
  if ranged then
    buffs.accuracy, buffs.damage, buffs.dice, buffs.range = nil, nil, nil, nil
  else
    buffs.fury = nil
    if weapon.id == "skill" then buffs.strike, buffs.sweep = nil, nil end
  end
  return {
    attacker = weapon.name, target = "Case " .. cell, dice = dice, threshold = hit, damage = damage, eliminated = eliminated, ranged = ranged,
    hits = hits, armour = blocked > 0 and blocked or nil, aim = hits > 0 and context.aim or nil
  }
end

function combat.defense_dice(player)
  return 1 + cards.bonus(player, "defenseDice") + (player.buffs.guard or 0)
end

--- Un robot frappe chacune de ses victimes ; une meute de Rôdeurs touche plus facilement.
function combat.enemy_attack(enemy, victims, pack, random)
  local dice, defense, names, wounds, total = {}, {}, {}, {}, 0
  local threshold = enemy.hit - (pack and 1 or 0)
  local hits = throw(dice, 1, threshold, random)
  for _, victim in ipairs(victims) do
    local player = victim.player
    local blocked = throw(defense, combat.defense_dice(player), defense_threshold, random)
    local damage = hits > blocked + (player.buffs.parry or 0) and math.min(player.hp, enemy.biteDamage) or 0
    player.hp = player.hp - damage
    player.buffs.guard, player.buffs.parry = nil, nil
    if player.rage and damage > 0 then player.rage = math.min(5, player.rage + 1) end
    total = total + damage
    names[#names + 1] = victim.index
    wounds[#wounds + 1] = { player = victim.index, damage = damage }
  end
  return {
    attacker = enemy.name, target = (#names > 1 and "Joueurs " or "Joueur ") .. table.concat(names, " et "),
    dice = dice, threshold = threshold, defense = defense, defenseThreshold = defense_threshold, damage = total, victims = wounds
  }
end

return combat
