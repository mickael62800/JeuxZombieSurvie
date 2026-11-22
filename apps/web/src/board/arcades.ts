import type { BoardTile, Building, Figurine } from './types'

const teamStart = { x: -6, z: 2 }

export const district = {
  title: 'Zone 04',
  name: 'Quartier des Arcades',
  columns: 26,
  rows: 18,
  cellScale: 2.6,
  buildings: [
    { name: 'Immeuble des Arcades', x: -6, z: -3, front: 1, kind: 'residence', color: 0xb87965 },
    { name: 'Café du Square', x: -2, z: -3, front: 1, kind: 'cafe', color: 0x719297 },
    { name: 'Résidence des Forges', x: 1, z: -3, front: 1, kind: 'residence', color: 0x998a73 },
    { name: 'Maison du Pommier', x: -6, z: -1, front: -1, kind: 'residence', color: 0xa590b0 },
    { name: 'Atelier municipal', x: -2, z: -1, front: -1, kind: 'workshop', color: 0x899689 },
    { name: 'Logements du Marché', x: -6, z: 3, front: -1, kind: 'residence', color: 0x889cb0 },
    { name: 'Épicerie des Forges', x: 1, z: 3, front: -1, kind: 'shop', color: 0xb98d62 },
    { name: 'Logements du Levant', x: 7, z: -3, front: 1, kind: 'residence', color: 0xb08f78 },
    { name: 'Garage des Verriers', x: 12, z: -3, front: 1, kind: 'workshop', color: 0x7f9296 },
    { name: 'Résidence du Levant', x: 16, z: -3, front: 1, kind: 'residence', color: 0xa58492 },
    { name: 'Remise de l’impasse', x: 14, z: -4, front: 1, kind: 'workshop', color: 0x777e75 },
    { name: 'Café du Jardin', x: 7, z: 3, front: -1, kind: 'cafe', color: 0x779a92 },
    { name: 'Logements des Verriers', x: 11, z: 3, front: -1, kind: 'residence', color: 0xb78d69 },
    { name: 'Supérette du Levant', x: 14, z: 3, front: -1, kind: 'shop', color: 0xb17763 },
    { name: 'Dépôt des Quais', x: -6, z: 5, front: 1, kind: 'workshop', color: 0x7a858b },
    { name: 'Buvette de la Promenade', x: -2, z: 5, front: 1, kind: 'cafe', color: 0x8c9b76 },
    { name: 'Loge du Gardien', x: 5, z: 7, front: -1, kind: 'residence', color: 0xb39978 },
    { name: 'Halle du Marché', x: 7, z: 8, front: 1, kind: 'shop', color: 0xa56d52 },
    { name: 'Atelier des Écluses', x: 11, z: 10, front: -1, kind: 'workshop', color: 0x718387 },
    { name: 'Logements des Quais', x: 1, z: 10, front: -1, kind: 'residence', color: 0x91889f },
    { name: 'Maison du Verger', x: -3, z: 11, front: 1, kind: 'residence', color: 0xbfa77f },
    { name: 'Comptoir des Pêcheurs', x: 14, z: 11, front: 1, kind: 'shop', color: 0x7e999c },
    { name: 'Hangar de la Digue', x: 6, z: 13, front: -1, kind: 'workshop', color: 0x9b8570 },
  ] satisfies Building[],
  figurines: [
    { x: teamStart.x - .15, z: teamStart.z, kind: 'survivor' },
    { x: teamStart.x + .15, z: teamStart.z, kind: 'survivor' },
    { x: teamStart.x, z: teamStart.z + .22, kind: 'survivor' },
  ] satisfies Figurine[],
}

export function isMainStreet(x: number, z: number) {
  return Math.abs(z) === 2 || (z === 6 && x <= 10)
    || (z === 9 && x >= 0) || (z === 12 && x >= -4 && x <= 17)
}

export function isAvenue(x: number, z: number) {
  return (x === 4 && z <= 12) || (x === 10 && z <= 6) || (x === 17 && z >= -2)
    || (x === -3 && z <= 2) || (x === 15 && z === -3)
    || (x === -4 && z >= 6) || (x === 0 && z >= 6 && z <= 9)
}

export function isRoad(x: number, z: number) {
  return isMainStreet(x, z) || isAvenue(x, z)
}

const isPlaza = (x: number, z: number) => x >= 5 && x <= 8 && z >= 10 && z <= 11
const firstColumn = -6
const firstRow = -4
const lastColumn = firstColumn + district.columns - 1
const lastRow = firstRow + district.rows - 1
export const boardCenter = { x: (firstColumn + lastColumn) / 2, z: (firstRow + lastRow) / 2 }
const rooms = ['Séjour', 'Entrée', 'Cuisine']
const cellId = (x: number, z: number) => String.fromCharCode(65 + x - firstColumn) + (z - firstRow + 1)
export const teamSpawn = cellId(teamStart.x, teamStart.z)

export const buildingAt = (x: number, z: number) => district.buildings.find(building =>
  x >= building.x && x < building.x + 3 && z === building.z)

export function buildTiles() {
  const tiles: BoardTile[] = []
  const covered = new Set<string>()
  for (let z = firstRow; z <= lastRow; z++) {
    for (let x = firstColumn; x <= lastColumn; x++) {
      const id = cellId(x, z)
      if (covered.has(id)) continue

      const building = buildingAt(x, z)
      if (building) {
        const room = x - building.x
        const name = building.kind === 'residence' ? rooms[room] : 'Zone intérieure'
        tiles.push({ cell: { id, zone: building.name + ' · ' + name }, x, z, span: 1, surface: 'interior', room })
        continue
      }
      if (isRoad(x, z)) {
        const exit = x === 17 && z === lastRow
        let zone = x === 15 && z === -3 ? 'Impasse des Verriers'
          : z > 4 ? z === 9 ? 'Promenade des Écluses' : z === 12 ? 'Route de la Digue' : 'Rue des Quais'
          : x >= 7 ? (isMainStreet(x, z) ? 'Rue du Levant' : 'Avenue des Verriers')
          : isMainStreet(x, z) ? 'Rue des Forges' : 'Rue des Tilleuls'
        if (id === teamSpawn) zone = 'Départ des survivants'
        const flooded = id === 'J7' || (z === 9 && x >= 12 && x <= 14)
        if (flooded) zone = z === 9 ? 'Promenade inondée' : 'Chaussée effondrée'
        if (exit) zone = 'Sortie'
        else if (!flooded && isMainStreet(x, z) && isAvenue(x, z)) zone = 'Carrefour'
        tiles.push({ cell: { id, zone }, x, z, span: 1, surface: exit ? 'exit' : flooded ? 'water' : 'road' })
        continue
      }

      const block = [[x, z], [x + 1, z], [x, z + 1], [x + 1, z + 1]]
      const plaza = isPlaza(x, z)
      const surface = plaza ? 'plaza' : 'garden'
      const zone = plaza ? 'Place du Marché' : z > 4 ? (x < 5 ? 'Verger des Quais' : 'Jardin de la Digue') : 'Jardin'
      const canMerge = block.every(([col, row]) =>
        col <= lastColumn && row <= lastRow && (z > 4 || row <= 4) && isPlaza(col, row) === plaza
        && !buildingAt(col, row) && !isRoad(col, row) && !covered.has(cellId(col, row)))
      if (canMerge) {
        block.forEach(([col, row]) => covered.add(cellId(col, row)))
        tiles.push({ cell: { id, zone }, x: x + .5, z: z + .5, span: 2, surface })
      } else {
        tiles.push({ cell: { id, zone }, x, z, span: 1, surface })
      }
    }
  }
  return tiles
}



export function buildDoors() {
  return district.buildings.map(building => {
    const x = building.x + 1
    const row = building.z
    const inside = cellId(x, row)
    return {
      id: inside,
      name: building.name,
      inside,
      outside: cellId(x, row + building.front),
      x,
      z: row + building.front * .5,
      threshold: 4,
      spawnCells: [cellId(x - 1, row), cellId(x + 1, row)],
    }
  })
}

export type Door = ReturnType<typeof buildDoors>[number]

export const portalDefinitions = [
  { name: 'Arcades', cell: 'A3' },
  { name: 'Levant', cell: 'Z7' },
  { name: 'Quais', cell: 'C18' },
]




export const barricades = [
  { from: 'B7', to: 'C7', cost: 2 },
  { from: 'G3', to: 'H3', cost: 2 },
  { from: 'T7', to: 'U7', cost: 2 },
  { from: 'F11', to: 'G11', cost: 2 },
]


const hedgeGaps = new Set([
  'C1:D1', 'L4:M3', 'A5:B7', 'E5:D6', 'G6:G7', 'J5:K5', 'D8:E7', 'L8:K8',
  'P4:P3', 'R6:Q6', 'U6:U7', 'Y8:Z7',
  'D12:E11', 'Q12:Q14', 'W15:X15', 'R16:R17',
])

export function buildHedges(tiles = buildTiles()) {
  const edges: { from: string; to: string; x: number; z: number; width: number; depth: number }[] = []
  const gardens = tiles.filter(tile => tile.surface === 'garden')
  const streets = tiles.filter(tile => tile.surface === 'road' || tile.surface === 'water' || tile.surface === 'exit')

  for (const garden of gardens) {
    for (const street of streets) {
      const gardenHalf = garden.span / 2
      const streetHalf = street.span / 2
      const reach = gardenHalf + streetHalf
      const bounds = { from: garden.cell.id, to: street.cell.id }
      if (hedgeGaps.has(bounds.from + ':' + bounds.to)) continue
      if (Math.abs(garden.x - street.x) === reach) {
        const low = Math.max(garden.z - gardenHalf, street.z - streetHalf)
        const high = Math.min(garden.z + gardenHalf, street.z + streetHalf)
        if (high > low) edges.push({
          ...bounds, x: street.x + Math.sign(garden.x - street.x) * streetHalf,
          z: (low + high) / 2, width: .14, depth: high - low,
        })
      }
      if (Math.abs(garden.z - street.z) === reach) {
        const low = Math.max(garden.x - gardenHalf, street.x - streetHalf)
        const high = Math.min(garden.x + gardenHalf, street.x + streetHalf)
        if (high > low) edges.push({
          ...bounds, x: (low + high) / 2, z: street.z + Math.sign(garden.z - street.z) * streetHalf,
          width: high - low, depth: .14,
        })
      }
    }
  }
  return edges
}

