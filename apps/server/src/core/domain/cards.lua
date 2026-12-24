local cards = {}

cards.catalog = {
  mug = { name = "Tasse à café", rarity = "common", hands = 0 },
  coffee_maker = { name = "Cafetière", rarity = "common", hands = 0 },
  torn_boot = { name = "Botte trouée", rarity = "common", hands = 0 },
  broken_remote = { name = "Télécommande cassée", rarity = "common", hands = 0 },
  empty_tin = { name = "Boîte de conserve vide", rarity = "common", hands = 0 },
  cracked_pot = { name = "Pot de fleurs fendu", rarity = "common", hands = 0 },
  scratched_record = { name = "Disque vinyle rayé", rarity = "common", hands = 0 },
  baton = { name = "Bâton", rarity = "common", hands = 1, mode = "melee", min = 0, max = 1, dice = 1, hit = 5, damage = 1 },
  pistol = { name = "Pistolet simple", rarity = "common", hands = 1, mode = "ranged", min = 0, max = 2, dice = 1, hit = 4, damage = 1 },
  basic_rifle = { name = "Fusil simple", rarity = "common", hands = 2, mode = "ranged", min = 0, max = 2, dice = 1, hit = 4, damage = 2 },
  smg = { name = "Pistolet-mitrailleur", rarity = "uncommon", hands = 1, mode = "ranged", min = 0, max = 2, dice = 2, hit = 5, damage = 1 },
  shield = { name = "Bouclier", rarity = "uncommon", hands = 1, defenseDice = 1 },
  rifle = { name = "Carabine", rarity = "rare", hands = 2, mode = "ranged", min = 0, max = 3, dice = 2, hit = 4, damage = 2 },
  focus = { name = "Module de visée", rarity = "rare", hands = 0, accessory = "ranged", bonusDice = 1 },
  stabilizer = { name = "Stabilisateur", rarity = "uncommon", hands = 0, accessory = "ranged", hitReduction = 1 },
  amplifier = { name = "Amplificateur", rarity = "rare", hands = 0, accessory = "weapon", bonusDamage = 1 },
  reactor = { name = "Réacteur de surcharge", rarity = "epic", hands = 0, accessory = "weapon", bonusDamage = 2 },
  boost = { name = "Module d’élan", rarity = "epic", hands = 1, bonusActions = 1 },
  pulse_rifle = { name = "Carabine à impulsion", rarity = "epic", hands = 2, mode = "ranged", min = 0, max = 3, dice = 3, hit = 4, damage = 3 },
  pipe_wrench = { name = "Clé à griffe", rarity = "common", hands = 1, mode = "melee", min = 0, max = 0, dice = 1, hit = 4, damage = 1 },
  baseball_bat = { name = "Batte de baseball", rarity = "common", hands = 1, mode = "melee", min = 0, max = 1, dice = 1, hit = 4, damage = 1 },
  crowbar = { name = "Pied-de-biche", rarity = "uncommon", hands = 1, mode = "melee", min = 0, max = 0, dice = 1, hit = 4, damage = 2 },
  scout_carbine = { name = "Carabine d’éclaireur", rarity = "rare", hands = 2, mode = "ranged", min = 0, max = 4, dice = 1, hit = 3, damage = 2 },
  crossbow = { name = "Arbalète de chasse", rarity = "uncommon", hands = 2, mode = "ranged", min = 0, max = 3, dice = 1, hit = 5, damage = 2 },
  shotgun = { name = "Fusil à pompe", rarity = "rare", hands = 2, mode = "ranged", min = 0, max = 1, dice = 2, hit = 4, damage = 3 },
  black_dawn = { name = "Aube noire", rarity = "legendary", hands = 2, mode = "ranged", min = 0, max = 4, dice = 3, hit = 3, damage = 3 },
  red_gel = { name = "Gel rouge", rarity = "common", hands = 0, component = true },
  heat_cell = { name = "Capsule thermique", rarity = "common", hands = 0, component = true },
  broken_clock = { name = "Réveil cassé", rarity = "common", hands = 0, component = true },
  battery = { name = "Pile", rarity = "common", hands = 0, component = true },
  fire_vial = { name = "Fiole incendiaire", rarity = "uncommon", hands = 0, throwable = true, description = "Inflige 2 dégâts aux robots encore sur la case à la fin de leur tour." },
  decoy = { name = "Leurre sonore", rarity = "uncommon", hands = 0, throwable = true, description = "Crée un bruit de niveau 3. Les robots qui voient un survivant gardent leur cible." }
}

cards.combinations = {
  { items = { "baseball_bat", "shield" }, name = "Batte + Bouclier", defenseDice = 1 }
}

cards.recipes = {
  { item = "fire_vial", components = { "red_gel", "heat_cell" } },
  { item = "decoy", components = { "broken_clock", "battery" } }
}

local loot_tiers = {
  { upper = 15, items = { "torn_boot", "broken_remote", "empty_tin", "cracked_pot", "scratched_record" } },
  { upper = 60, items = { "mug", "coffee_maker", "baton", "pistol", "pipe_wrench", "red_gel", "heat_cell", "broken_clock", "battery", "baseball_bat" } },
  { upper = 85, items = { "smg", "shield", "stabilizer", "crossbow", "crowbar" } },
  { upper = 97, items = { "rifle", "focus", "amplifier", "shotgun", "scout_carbine" } },
  { upper = 99, items = { "boost", "pulse_rifle", "reactor" } },
  { upper = 100, items = { "black_dawn" } }
}

local function draw_loot(random)
  local roll = random(100)
  for _, tier in ipairs(loot_tiers) do
    if roll <= tier.upper then return tier.items[random(#tier.items)] end
  end
end

local capacity = 6

function cards.give(giver, recipient, slot)
  local item = slot and giver.bag[slot]
  if not item then return "unknown_card" end
  if #recipient.bag >= capacity then return "recipient_bag_full" end
  table.remove(giver.bag, slot)
  recipient.bag[#recipient.bag + 1] = item
end

function cards.player(cell, weapon)
  return { cell = cell, hp = 4, level = 1, kills = 0, searches = {}, bag = {}, left = weapon, right = false, attachments = { left = false, right = false } }
end

function cards.equipped(player)
  local result = {}
  if player.left then result[#result + 1] = cards.catalog[player.left] end
  if player.right then result[#result + 1] = cards.catalog[player.right] end
  return result
end

function cards.bonus(player, property)
  local total = 0
  for _, card in ipairs(cards.equipped(player)) do total = total + (card[property] or 0) end
  for _, combo in ipairs(cards.combinations) do
    local first, second = combo.items[1], combo.items[2]
    if (player.left == first and player.right == second) or (player.left == second and player.right == first) then
      total = total + (combo[property] or 0)
    end
  end
  return total
end

function cards.craft(player, item)
  for _, recipe in ipairs(cards.recipes) do
    if recipe.item == item then
      local first, second
      for index, component in ipairs(player.bag) do
        if component == recipe.components[1] then first = index end
        if component == recipe.components[2] then second = index end
      end
      if not first or not second then return "missing_components" end
      table.remove(player.bag, math.max(first, second))
      player.bag[math.min(first, second)] = item
      return nil, item
    end
  end
  return "invalid_command"
end

function cards.search_error(state, player, interiors)
  if not interiors[player.cell] then return "search_inside" end
  if player.searches[player.cell] == 0 then return "search_exhausted" end
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == player.cell then return "enemy_occupied" end
  end
end

function cards.consume_search(player, random)
  local remaining = player.searches[player.cell]
  if remaining == nil then remaining = random(5) end
  player.searches[player.cell] = remaining - 1
end

function cards.search(state, player, interiors, random)
  local error_code = cards.search_error(state, player, interiors)
  if error_code then return error_code end
  local item = draw_loot(random)
  cards.consume_search(player, random)
  return nil, item
end

function cards.resolve_loot(player, item, choice)
  if choice == "leave" then return end
  if choice == "keep" then
    if #player.bag >= capacity then return "bag_full" end
    player.bag[#player.bag + 1] = item
    return
  end
  local slot = tonumber(choice)
  if not slot or not player.bag[slot] then return "unknown_card" end
  player.bag[slot] = item
end

local function change_attachment(player, hand, destination)
  local weapon = cards.catalog[player[hand]]
  if not weapon or not weapon.mode then return "incompatible_accessory" end
  local installed = player.attachments[hand]
  if not destination then
    if not installed then return "missing_accessory" end
    if #player.bag >= capacity then return "bag_full" end
    player.bag[#player.bag + 1] = installed
    player.attachments[hand] = false
    return
  end
  local index = tonumber(destination)
  local item = index and player.bag[index]
  local accessory = cards.catalog[item]
  if not accessory or not (accessory.accessory == "weapon" or accessory.accessory == weapon.mode) then
    return "incompatible_accessory"
  end
  player.attachments[hand] = item
  if installed then player.bag[index] = installed else table.remove(player.bag, index) end
end

function cards.change(player, command, destination)
  local mount_hand = command:match("^mount%-(%a+)$")
  local unmount_hand = command:match("^unmount%-(%a+)$")
  if mount_hand == "left" or mount_hand == "right" then return change_attachment(player, mount_hand, destination) end
  if unmount_hand == "left" or unmount_hand == "right" then return change_attachment(player, unmount_hand) end
  if command == "unequip-left" or command == "unequip-right" then
    local hand = command == "unequip-left" and "left" or "right"
    if not player[hand] then return "empty_hand" end
    local installed = player.attachments[hand]
    if #player.bag + (installed and 2 or 1) > capacity then return "bag_full" end
    player.bag[#player.bag + 1] = player[hand]
    if installed then player.bag[#player.bag + 1] = installed end
    player.attachments[hand] = false
    player[hand] = false
    return
  end

  local index = tonumber(destination)
  local item = index and player.bag[index]
  if not item then return "unknown_card" end
  if command == "discard" then
    table.remove(player.bag, index)
    return
  end
  if command ~= "equip-left" and command ~= "equip-right" then return "invalid_command" end
  local hand = command == "equip-left" and "left" or "right"
  local card = cards.catalog[item]
  if card.hands == 0 then return "not_equippable" end
  local two_handed = player.left and cards.catalog[player.left].hands == 2
  if two_handed or player[hand] or (card.hands == 2 and (player.left or player.right)) then
    return "hands_full"
  end
  player[card.hands == 2 and "left" or hand] = item
  table.remove(player.bag, index)
end

return cards








