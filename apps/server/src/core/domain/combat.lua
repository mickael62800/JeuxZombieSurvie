local cards = ...
local combat = {}

function combat.weapons(player, distance)
  local buffs = player.buffs
  local weapons = {}
  if distance <= 1 and (buffs.strike or buffs.sweep) then
    weapons[#weapons + 1] = { id = "skill", name = "Frappe de mêlée", mode = "melee", dice = buffs.sweep or 1, hit = 4, damage = buffs.strike or 1, min = 0, max = 1 }
  end
  for _, hand in ipairs({ "left", "right" }) do
    local card = cards.catalog[player[hand]]
    if card and card.mode and distance >= card.min and distance <= card.max + (card.mode == "ranged" and (buffs.range or 0) or 0) then
      local accessory = cards.catalog[player.attachments[hand]]
      local ranged = card.mode == "ranged"
      weapons[#weapons + 1] = {
        id = hand, name = card.name, mode = card.mode,
        min = card.min, max = card.max + (ranged and (buffs.range or 0) or 0),
        dice = card.dice + (accessory and accessory.bonusDice or 0) + (ranged and (buffs.dice or 0) or 0),
        hit = math.max(2, card.hit - (accessory and accessory.hitReduction or 0) - (ranged and (buffs.accuracy or 0) or 0)),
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

function combat.attack(player, enemies, cell, distance, weapon_id, random)
  local weapon
  for _, available in ipairs(combat.weapons(player, distance)) do
    if available.id == weapon_id then weapon = available break end
  end
  if not weapon then return nil end

  local targets = {}
  for kind = 1, 3 do
    for _, enemy in ipairs(enemies) do
      if enemy.kind == kind and enemy.cell == cell and enemy.hp > 0 then
        enemy.hp = enemy.maxHp
        targets[#targets + 1] = enemy
      end
    end
  end

  local dice, damage, eliminated = {}, 0, 0
  local target_index = 1
  local buffs = player.buffs
  local ranged = weapon.mode == "ranged"
  for _ = 1, weapon.dice do
    local face = random(6)
    dice[#dice + 1] = face
    local target = targets[target_index]
    if target and face >= weapon.hit then
      local dealt = math.min(target.hp, weapon.damage)
      damage = damage + dealt
      target.hp = target.hp - dealt
      if target.hp == 0 then
        eliminated = eliminated + 1
        target_index = target_index + 1
      end
    end
  end
  if ranged then
    buffs.accuracy, buffs.damage, buffs.dice, buffs.range = nil, nil, nil, nil
  elseif weapon.id == "skill" then
    buffs.strike, buffs.sweep = nil, nil
  end
  return { attacker = weapon.name, target = "Case " .. cell, dice = dice, damage = damage, eliminated = eliminated, ranged = ranged }
end

function combat.defense_dice(player)
  return 1 + cards.bonus(player, "defenseDice") + (player.buffs.guard or 0)
end

function combat.enemy_attack(enemy, player, player_index, random)
  local dice, defense = {}, {}
  local hits = throw(dice, 1, 5, random)
  local blocked = throw(defense, combat.defense_dice(player), 5, random)
  local damage = hits > blocked + (player.buffs.parry or 0) and math.min(player.hp, enemy.biteDamage) or 0
  player.hp = player.hp - damage
  player.buffs.guard, player.buffs.parry = nil, nil
  return { attacker = enemy.name, target = "Joueur " .. player_index, dice = dice, defense = defense, damage = damage }
end

return combat




