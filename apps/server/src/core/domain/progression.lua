local progression = {}

function progression.award(player, levels)
  player.level = math.min(20, player.level + levels)
end

function progression.actions_per_turn(level)
  return 3 + math.min(3, math.floor(level / 5))
end

function progression.threat(players)
  local highest = 1
  for _, player in ipairs(players) do
    highest = math.max(highest, player.level)
  end
  if highest >= 15 then return { milestone = 15, multiplier = 3 } end
  if highest >= 10 then return { milestone = 10, multiplier = 2 } end
  if highest >= 5 then return { milestone = 5, multiplier = 1 } end
  return { milestone = 0, multiplier = 0.5 }
end

return progression


