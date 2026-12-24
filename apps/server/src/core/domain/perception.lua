local perception = {}

function perception.can_cross(state, doors, from, to)
  local door = doors[from] or doors[to]
  if door and ((door.inside == from and door.outside == to) or (door.outside == from and door.inside == to)) then
    return state.doors[door.id]
  end
  return true
end

--- Haie, crête de dune ou rempart : tout ce qui bouche la vue entre deux cases voisines.
function perception.screened(edges, from, to)
  local obstacle = edges[from] and edges[from][to]
  return obstacle ~= nil and obstacle.kind ~= "barricade"
end

local function open_edge(state, neighbors, doors, edges, from, to)
  if not from or not to then return false end
  if from == to then return true end
  if perception.screened(edges, from, to) then return false end
  for _, adjacent in ipairs(neighbors[from]) do
    if adjacent == to then return perception.can_cross(state, doors, from, to) end
  end
  return false
end

local function trace(state, neighbors, doors, geometry, origin, destination, allow_diagonal)
  local dx, dz = destination.x - origin.x, destination.z - origin.z
  if dx ~= 0 and dz ~= 0 and (not allow_diagonal or math.abs(dx) ~= math.abs(dz)) then return end
  local length = math.max(math.abs(dx), math.abs(dz))
  if length == 0 then return 0 end
  local step_x, step_z = dx / length, dz / length
  local x, z = origin.x, origin.z
  local range, first = 0, nil

  local function at(col, row)
    return geometry.grid[string.format("%d,%d", col, row)]
  end

  local function cross(from, to)
    if from ~= to then
      range = range + 1
      first = first or to
    end
  end

  for _ = 1, length do
    local current = at(x, z)
    local next_cell = at(x + step_x, z + step_z)
    if step_x ~= 0 and step_z ~= 0 then
      local horizontal = at(x + step_x, z)
      local vertical = at(x, z + step_z)
      if not (open_edge(state, neighbors, doors, geometry.edges, current, horizontal)
        and open_edge(state, neighbors, doors, geometry.edges, current, vertical)
        and open_edge(state, neighbors, doors, geometry.edges, horizontal, next_cell)
        and open_edge(state, neighbors, doors, geometry.edges, vertical, next_cell)) then return end
      cross(current, horizontal)
      cross(horizontal, next_cell)
    else
      if not open_edge(state, neighbors, doors, geometry.edges, current, next_cell) then return end
      cross(current, next_cell)
    end
    x, z = x + step_x, z + step_z
  end
  return range, first
end

-- Dehors, une tempête de sable ne laisse voir qu’à deux cases.
local storm_sight = 2

function perception.sight(state, neighbors, doors, geometry, from, to)
  if from == to then return 0 end
  local origins, destinations = geometry.cells[from], geometry.cells[to]
  if not origins or not destinations then return end
  local diagonal = #origins > 1 or #destinations > 1
  local closest, first
  for _, origin in ipairs(origins) do
    for _, destination in ipairs(destinations) do
      local range, step = trace(state, neighbors, doors, geometry, origin, destination, diagonal)
      if range and (not closest or range < closest) then
        closest, first = range, step
      end
    end
  end
  if closest and closest > storm_sight and state.storm and state.storm.active
    and not (geometry.interiors[from] and geometry.interiors[to]) then return end
  return closest, first
end

function perception.noise(state, cell, level)
  for _, noise in ipairs(state.noises) do
    if noise.cell == cell then
      if level >= noise.level then
        noise.level, noise.revision = level, state.revision + 1
      end
      return
    end
  end
  state.noises[#state.noises + 1] = { cell = cell, level = level, revision = state.revision + 1 }
end

-- Portée d’écoute selon le niveau du bruit, en cases de trajet.
local hearing = { 5, 10, 18 }

function perception.loudest(noises, distances)
  local best
  for _, noise in ipairs(noises) do
    local distance = distances[noise.cell]
    if distance and distance <= hearing[noise.level] and (not best or noise.level > best.level
      or (noise.level == best.level and (distance < distances[best.cell]
      or (distance == distances[best.cell] and noise.revision > best.revision)))) then
      best = noise
    end
  end
  return best and best.cell
end

return perception


