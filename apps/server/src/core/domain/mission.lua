local missions = {}

-- Une mission réunit des lieux à visiter, un quota d’éliminations facultatif, puis une sortie ou une position à tenir.
-- `waves` : tirages de renforts par fin de manche (1.5 : un, puis deux, en alternance) ; `hold.waves` : ceux qui s’y ajoutent tant que la position est tenue.
local catalog = {
  {
    id = "evacuation", map = "arcades", name = "Évacuation des Arcades", difficulty = 1, par = 16, waves = 1.75,
    summary = "Une batterie, cinq robots, une sortie.",
    briefing = "Le camion d’évacuation attend au bout de la digue, batterie à plat. Celle de l’atelier municipal fera l’affaire. Dégagez la route, puis montez tous à bord.",
    requiredKills = 5, exit = "X18",
    objects = { { name = "Batterie de secours", building = "Atelier municipal", cell = "G4", action = "search" } }
  },
  {
    id = "disparus", map = "arcades", name = "Les Disparus", difficulty = 2, par = 20, waves = 1.5,
    summary = "Trois habitants piégés, trois immeubles.",
    briefing = "Trois habitants répondent encore à la radio. Ils se cachent dans des immeubles que les machines fouillent pièce par pièce. Trouvez-les et ramenez tout le monde à la sortie.",
    requiredKills = 0, exit = "X18", draw = 3,
    objects = {
      { name = "Nora, l’électricienne", building = "Café du Square", cell = "G2" },
      { name = "Malik, le livreur", building = "Épicerie des Forges", cell = "J8" },
      { name = "Mme Aubry", building = "Résidence des Forges", cell = "H2" },
      { name = "Le petit Sacha", building = "Loge du Gardien", cell = "N12" },
      { name = "Inès, l’infirmière", building = "Logements des Quais", cell = "J15" },
      { name = "Paul, le vigile", building = "Supérette du Levant", cell = "U8" }
    },
    verb = "Secourir"
  },
  {
    id = "signal", map = "arcades", name = "Couper le signal", difficulty = 3, par = 26, waves = 1,
    summary = "Saboter les trois portails, un par un.",
    briefing = "Les machines arrivent par trois accès de service. Chaque accès saboté se tait pour de bon, mais sa réserve sort dès que vous posez le pied dessus. Coupez les trois, puis disparaissez.",
    requiredKills = 0, exit = "X18", verb = "Saboter",
    objects = {
      { name = "Portail des Arcades", building = "Accès nord-ouest", cell = "A3", steps = 1, portal = true },
      { name = "Portail des Quais", building = "Accès sud-ouest", cell = "C18", steps = 1, portal = true },
      { name = "Portail du Levant", building = "Accès est", cell = "Z7", steps = 1, portal = true }
    }
  },
  {
    id = "balise", map = "arcades", name = "La Balise", difficulty = 2, par = 18, waves = 2.5,
    summary = "Allumer la balise et tenir la place.",
    briefing = "Un hélicoptère survole la zone, mais il lui faut un repère. Récupérez l’émetteur au dépôt, branchez-le place du Marché et tenez cinq manches. Toutes les machines du quartier vont l’entendre.",
    requiredKills = 0, verb = "Brancher",
    objects = {
      { name = "Émetteur radio", building = "Dépôt des Quais", cell = "C10", action = "search" },
      { name = "Balise d’appel", building = "Place du Marché", cell = "L15", steps = 2, requires = 1 }
    },
    hold = { cell = "L15", name = "Place du Marché", rounds = 5, waves = 6, streets = { "K10", "G14", "G17", "T17" } }
  },
  {
    id = "puits", map = "sables", name = "L’Eau du Puits", difficulty = 1, par = 18, waves = 1.2,
    summary = "Une vanne, une pompe, puis la piste du sud.",
    briefing = "La Kasbah n’a plus d’eau : les machines ont coupé la station de pompage. La vanne de rechange dort à l’Entrepôt des Sels. Remontez-la, relancez la pompe, puis rejoignez le convoi au bout de la piste.",
    requiredKills = 4, exit = "V18", verb = "Réparer",
    objects = {
      { name = "Vanne de rechange", building = "Entrepôt des Sels", cell = "M10", action = "search" },
      { name = "Pompe principale", building = "Station de pompage", cell = "L8", steps = 2, requires = 1 }
    }
  },
  {
    id = "convoi", map = "sables", name = "Le Convoi perdu", difficulty = 2, par = 20, waves = 1.5,
    summary = "Trois caisses éparpillées par la tempête.",
    briefing = "Un convoi de secours a disparu dans la tempête. Trois de ses balises répondent encore, en ville ou sous les dunes. Récupérez les caisses avant que le sable ne les avale.",
    requiredKills = 0, exit = "V18", draw = 3, verb = "Récupérer",
    objects = {
      { name = "Caisse de vivres", building = "Dunes du Sud", cell = "G17" },
      { name = "Caisse de vaccins", building = "Campement des Fouilles", cell = "H15" },
      { name = "Caisse radio", building = "Relais du Désert", cell = "U6" },
      { name = "Caisse d’outils", building = "Hangar du Convoi", cell = "X13" },
      { name = "Caisse de carburant", building = "Grand Erg", cell = "S8" },
      { name = "Caisse de batteries", building = "Observatoire", cell = "P15" }
    }
  },
  {
    id = "siege", map = "sables", name = "Le Siège du Souk", difficulty = 2, par = 18, waves = 2.5,
    summary = "Rallumer le souk et tenir la place.",
    briefing = "Les derniers habitants se sont réfugiés sous le souk. Le générateur peut rallumer leurs défenses, mais il lui manque un fusible, resté à la Caserne. Branchez-le et tenez la place cinq manches.",
    requiredKills = 0, verb = "Démarrer",
    objects = {
      { name = "Fusible militaire", building = "Caserne", cell = "C10", action = "search" },
      { name = "Générateur du souk", building = "Souk", cell = "G4", steps = 2, requires = 1 }
    },
    hold = { cell = "G4", name = "Souk", rounds = 5, waves = 5, streets = { "E7", "E1", "K7", "N3" } }
  },
  {
    id = "oeil", map = "sables", name = "L’Œil du Désert", difficulty = 3, par = 24, waves = 2.25,
    summary = "Trois antennes à abattre au milieu des dunes.",
    briefing = "Les machines ne se perdent jamais dans la tempête : trois antennes plantées dans les dunes les guident. Montez les démonter une par une, éclaircissez leurs rangs, puis filez avant la prochaine rafale.",
    requiredKills = 12, exit = "V18", verb = "Démonter",
    objects = {
      { name = "Antenne du Sud", building = "Dunes du Sud", cell = "C17", steps = 2 },
      { name = "Antenne du Rempart", building = "Dunes du Rempart", cell = "L12", steps = 2 },
      { name = "Antenne du Levant", building = "Dunes du Levant", cell = "U3", steps = 2 }
    }
  }
}

missions.catalog = {}
for index, entry in ipairs(catalog) do
  missions.catalog[index] = {
    id = entry.id, map = entry.map, name = entry.name, difficulty = entry.difficulty, summary = entry.summary, briefing = entry.briefing
  }
end

local function find(id)
  for _, entry in ipairs(catalog) do
    if entry.id == id then return entry end
  end
end

function missions.new(id, random)
  local entry = find(id) or catalog[1]
  local pool, objects = {}, {}
  for index in ipairs(entry.objects) do pool[index] = index end
  while entry.draw and #pool > entry.draw do table.remove(pool, random(#pool)) end
  for index, source in ipairs(pool) do
    local item = entry.objects[source]
    objects[index] = {
      name = item.name, building = item.building, cell = item.cell, found = false,
      action = item.action or "interact", verb = item.action == "search" and "Fouiller" or entry.verb,
      steps = item.steps or 1, progress = 0, requires = item.requires, portal = item.portal
    }
  end
  return {
    id = entry.id, map = entry.map, name = entry.name, briefing = entry.briefing, difficulty = entry.difficulty, par = entry.par, waves = entry.waves,
    objects = objects, requiredKills = entry.requiredKills, exit = entry.exit,
    hold = entry.hold and { cell = entry.hold.cell, name = entry.hold.name, rounds = entry.hold.rounds, waves = entry.hold.waves, streets = entry.hold.streets, progress = 0, active = false }
  }
end

local function locked(mission, item)
  return item.requires and not mission.objects[item.requires].found
end

function missions.object_at(state, cell, action)
  for _, item in ipairs(state.mission.objects) do
    if not item.found and item.cell == cell and item.action == action and not locked(state.mission, item) then return item end
  end
end

local function occupied(state, cell)
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp > 0 and enemy.cell == cell then return true end
  end
end

function missions.interaction(state, player)
  local item = missions.object_at(state, player.cell, "interact")
  if not item then return end
  return { name = item.name, verb = item.verb, steps = item.steps, progress = item.progress, blocked = occupied(state, player.cell) == true }
end

function missions.interact(state, player)
  local item = missions.object_at(state, player.cell, "interact")
  if not item then return "no_objective" end
  if occupied(state, player.cell) then return "enemy_occupied" end
  item.progress = item.progress + 1
  if item.progress < item.steps then return end
  item.found = true
  if item.portal then
    for _, portal in ipairs(state.portals) do
      if portal.cell == item.cell then portal.closed, portal.reserve = true, { 0, 0, 0 } end
    end
  end
  if state.mission.hold and state.mission.hold.cell == item.cell then state.mission.hold.active = true end
  return nil, item.name
end

-- La position compte une manche si un survivant l’occupe encore après le tour des robots.
function missions.hold_round(state)
  local hold = state.mission.hold
  if not hold or not hold.active then return false end
  for _, player in ipairs(state.players) do
    if player.hp > 0 and player.cell == hold.cell then
      hold.progress = hold.progress + 1
      break
    end
  end
  return true
end

function missions.update(state)
  local mission = state.mission
  local kills, remaining = 0, 0
  for _, enemy in ipairs(state.enemies) do
    if enemy.hp == 0 then kills = kills + 1 else remaining = remaining + 1 end
  end

  local living, at_exit = 0, 0
  for _, player in ipairs(state.players) do
    if player.hp > 0 then
      living = living + 1
      if player.cell == mission.exit then at_exit = at_exit + 1 end
    end
  end

  mission.kills, mission.remaining = kills, remaining
  mission.survivors, mission.atExit = living, at_exit
  local complete = kills >= mission.requiredKills
  for _, item in ipairs(mission.objects) do
    if not item.found then complete = false break end
  end
  if mission.hold and mission.hold.progress < mission.hold.rounds then complete = false end
  mission.ready = complete
  mission.exitBlocked = mission.exit ~= nil and occupied(state, mission.exit) == true
  -- La sortie doit seulement être libre : de nouveaux robots arrivent à chaque manche ailleurs sur le plateau.
  if state.phase == "players" and complete and living > 0
    and (not mission.exit or at_exit == living and not mission.exitBlocked) then
    state.phase = "won"
  end
end

return missions
