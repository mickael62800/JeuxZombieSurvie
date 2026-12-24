local classes = {}

local function skill(name, description, effect, value, ally)
  return { name = name, description = description, effect = effect, value = value, ally = ally == true }
end

classes.catalog = {
  medic = { name = "Médecin", description = "Relève les alliés tombés, leur donne des actions et gagne 1 niveau pour 2 PV rendus.", skills = {
    skill("Pansement", "Rend 1 PV au survivant proche le plus blessé, à une case maximum.", "heal", 1, true),
    skill("Garde rapprochée", "Ajoute 1 dé à la prochaine défense d’un survivant proche.", "guard", 1, true),
    skill("Trousse de secours", "Rend 2 PV au survivant proche le plus blessé.", "heal", 2, true),
    skill("Mise à couvert", "Annule une touche sur le prochain jet de défense d’un survivant proche.", "parry", 1, true),
    skill("Soin intensif", "Rend 3 PV au survivant proche le plus blessé.", "heal", 3, true),
    skill("Protection renforcée", "Ajoute 2 dés à la prochaine défense d’un survivant proche.", "guard", 2, true),
    skill("Stabilisation", "Rend jusqu’à 4 PV au survivant proche le plus blessé.", "heal", 4, true),
    skill("Bouclier humain", "Annule jusqu’à 2 touches sur la prochaine défense d’un survivant proche.", "parry", 2, true),
  } },
  brawler = { name = "Combattant de mêlée", description = "Accumule de la rage en frappant et en encaissant, repousse les robots et ouvre les portes sans jet.", skills = {
    skill("Coup de poing", "Prépare une attaque de mêlée : 1 dé, 4+, 1 dégât.", "strike", 1),
    skill("Esquive", "Ajoute 1 dé à ta prochaine défense.", "guard", 1),
    skill("Percée", "Annule le surcoût lié aux robots lors de ta prochaine fuite.", "escape", 1),
    skill("Coup de coude", "Prépare une attaque de mêlée : 1 dé, 4+, 2 dégâts.", "strike", 2),
    skill("Balayage", "Prépare une attaque de mêlée : 2 dés, 4+, 1 dégât par touche.", "sweep", 2),
    skill("Parade", "Annule une touche lors de ta prochaine défense.", "parry", 1),
    skill("Coup décisif", "Prépare une attaque de mêlée : 1 dé, 4+, 3 dégâts.", "strike", 3),
    skill("Enchaînement", "Prépare une attaque de mêlée : 3 dés, 4+, 1 dégât par touche.", "sweep", 3),
  } },
  marksman = { name = "Tireuse", description = "Marque une cible, vise jambes, arme ou capteur. Un tir sans avoir bougé touche plus facilement.", skills = {
    skill("Visée appliquée", "Abaisse de 1 le seuil de ton prochain tir.", "accuracy", 1),
    skill("Tir rapide", "Ajoute 1 dé à ton prochain tir.", "dice", 1),
    skill("Prendre appui", "Augmente de 1 la portée maximale de ton prochain tir.", "range", 1),
    skill("Tir appuyé", "Ajoute 1 dégât par touche à ton prochain tir, avec un maximum de 3.", "damage", 1),
    skill("Rafale maîtrisée", "Ajoute 2 dés à ton prochain tir.", "dice", 2),
    skill("Tir précis", "Abaisse de 2 le seuil de ton prochain tir, avec un minimum de 2+.", "accuracy", 2),
    skill("Tir de couverture", "Ajoute 3 dés à ton prochain tir.", "dice", 3),
    skill("Tir longue portée", "Augmente de 2 la portée maximale de ton prochain tir.", "range", 2),
  } },
}

local levels = { 1, 5, 10, 15 }

function classes.initialize(player, class_id)
  player.classId = class_id
  player.skills = { false, false, false, false }
  player.usedSkills = { false, false, false, false }
  player.buffs = {}
  player.usedSpecials = {}
  player.moved = false
  if class_id == "brawler" then player.rage = 0 end
  if class_id == "medic" then player.care = 0 end
end

function classes.begin_turn(player)
  local guard, parry = player.buffs.guard, player.buffs.parry
  player.usedSkills = { false, false, false, false }
  player.usedSpecials = {}
  player.moved = false
  player.buffs = { guard = guard, parry = parry }
end

function classes.choose(player, value)
  local slot = tonumber(value)
  local tier = slot and math.ceil(slot / 2)
  local class = classes.catalog[player.classId]
  if not class or not tier or not levels[tier] or not class.skills[slot]
    or player.level < levels[tier] or player.skills[tier] then return "skill_unavailable" end
  player.skills[tier] = slot
end

function classes.use(state, player, value, allies)
  local tier = tonumber(value)
  local class = classes.catalog[player.classId]
  local slot = tier and player.skills[tier]
  if not class or not slot or player.usedSkills[tier] then return "skill_unavailable" end
  local cost = tier == 1 and 0 or 1
  if state.actions < cost then return "not_enough_actions" end
  local ability = class.skills[slot]
  local target = player
  if ability.ally then
    target = nil
    for _, ally in ipairs(allies) do
      local eligible = ability.effect == "heal" and ally.hp < 4
        or ability.effect ~= "heal" and not ally.buffs[ability.effect]
      if eligible and (not target or ally.hp < target.hp) then target = ally end
    end
    if not target then return "no_skill_target" end
  end
  if ability.effect == "heal" then
    target.hp = math.min(4, target.hp + ability.value)
  else
    if target.buffs[ability.effect] then return "skill_already_prepared" end
    if (ability.effect == "strike" or ability.effect == "sweep") and (target.buffs.strike or target.buffs.sweep) then
      return "skill_already_prepared"
    end
    target.buffs[ability.effect] = ability.value
  end
  player.usedSkills[tier] = true
  return nil, cost, ability.name
end

return classes


