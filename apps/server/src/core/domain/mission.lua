local missions = {}

local configuration = {
  name = "Évacuation des Arcades",
  objects = {
    { name = "Batterie de secours", building = "Atelier municipal", cell = "G4" }
  },
  requiredKills = 5,
  exit = "X18"
}

function missions.new()
  local objects = {}
  for index, item in ipairs(configuration.objects) do
    objects[index] = { name = item.name, building = item.building, cell = item.cell, found = false }
  end
  return {
    name = configuration.name, objects = objects, requiredKills = configuration.requiredKills,
    exit = configuration.exit
  }
end

function missions.object_at(state, cell)
  for _, item in ipairs(state.mission.objects) do
    if not item.found and item.cell == cell then return item end
  end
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
  local complete = true
  for _, item in ipairs(mission.objects) do
    if not item.found then complete = false break end
  end
  mission.ready = complete and kills >= mission.requiredKills and remaining == 0
  if state.phase == "players" and mission.ready and living > 0 and at_exit == living then
    state.phase = "won"
  end
end

return missions
