import { buildingAt, buildDoors, buildTiles } from '../../../../../web/src/board/arcades.ts'

export function createNeighbors() {
  const tiles = buildTiles()
  const graph = Object.fromEntries(tiles.map(tile => [tile.cell.id, []]))
  const bounds = tile => ({
    left: tile.x - tile.span / 2, right: tile.x + tile.span / 2,
    top: tile.z - tile.span / 2, bottom: tile.z + tile.span / 2,
  })
  const doors = new Map(buildDoors().map(door => [door.inside, door.outside]))

  function connected(first, second) {
    const a = bounds(first)
    const b = bounds(second)
    const horizontalEdge = (a.left === b.right || a.right === b.left) && a.top < b.bottom && b.top < a.bottom
    const verticalEdge = (a.top === b.bottom || a.bottom === b.top) && a.left < b.right && b.left < a.right
    if (!horizontalEdge && !verticalEdge) return false

    const firstBuilding = buildingAt(first.x, first.z)
    const secondBuilding = buildingAt(second.x, second.z)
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


export function createSightGeometry() {
  const grid = {}
  const cells = {}
  for (const tile of buildTiles()) {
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
