/** Cases voisines de chaque case d’une carte ; un mur sépare un bâtiment de tout, sauf devant sa porte. */
function createNeighbors(plan, tiles) {
  const graph = Object.fromEntries(tiles.map(tile => [tile.cell.id, []]))
  const bounds = tile => ({
    left: tile.x - tile.span / 2, right: tile.x + tile.span / 2,
    top: tile.z - tile.span / 2, bottom: tile.z + tile.span / 2,
  })
  const doors = new Map(plan.buildDoors().map(door => [door.inside, door.outside]))

  function connected(first, second) {
    const a = bounds(first)
    const b = bounds(second)
    const horizontalEdge = (a.left === b.right || a.right === b.left) && a.top < b.bottom && b.top < a.bottom
    const verticalEdge = (a.top === b.bottom || a.bottom === b.top) && a.left < b.right && b.left < a.right
    if (!horizontalEdge && !verticalEdge) return false

    const firstBuilding = plan.buildingAt(first.x, first.z)
    const secondBuilding = plan.buildingAt(second.x, second.z)
    if (firstBuilding === secondBuilding) return true
    if (firstBuilding && secondBuilding) return false

    const inside = firstBuilding ? first : second
    const outside = firstBuilding ? second : first
    return doors.get(inside.cell.id) === outside.cell.id
  }

  for (const [index, first] of tiles.entries()) {
    for (const second of tiles.slice(index + 1)) {
      if (!connected(first, second)) continue
      graph[first.cell.id].push(second.cell.id)
      graph[second.cell.id].push(first.cell.id)
    }
  }
  return graph
}


function createSightGeometry(tiles) {
  const grid = {}
  const cells = {}
  for (const tile of tiles) {
    const footprint = []
    const inset = (tile.span - 1) / 2
    for (let row = 0; row < tile.span; row++) {
      for (let col = 0; col < tile.span; col++) {
        const x = tile.x - inset + col
        const z = tile.z - inset + row
        footprint.push({ x, z })
        grid[[x, z].join(',')] = tile.cell.id
      }
    }
    cells[tile.cell.id] = footprint
  }
  return { grid, cells }
}

/** Traduit le plan d’une carte en plateau pour les règles. */
export function createBoard(plan) {
  const tiles = plan.buildTiles()
  const neighbors = createNeighbors(plan, tiles)
  const cellsOf = surface => Object.fromEntries(tiles.filter(tile => tile.surface === surface).map(tile => [tile.cell.id, true]))
  const edges = {}
  const obstacles = [...plan.barricades.map(edge => ({ ...edge, kind: 'barricade' })), ...plan.buildScreens(tiles)]
  for (const { from, to, cost, kind } of obstacles) {
    if (!neighbors[from]?.includes(to)) throw new Error('Obstacle hors passage : ' + from + ' / ' + to)
    const fromEdges = edges[from] ??= {}
    const toEdges = edges[to] ??= {}
    fromEdges[to] = toEdges[from] = { kind, cost }
  }
  const interiors = cellsOf('interior')
  return {
    neighbors,
    doors: Object.fromEntries(plan.buildDoors().map(door => [door.id, door])),
    interiors,
    terrain: { edges, water: cellsOf('water'), sand: cellsOf('dune') },
    geometry: { ...createSightGeometry(tiles), edges, interiors },
    portals: plan.portals,
    spawn: plan.spawn,
    storm: plan.storm,
  }
}
