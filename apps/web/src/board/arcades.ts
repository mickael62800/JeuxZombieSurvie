import { createPlan } from './plan.ts'
import type { BoardTile, Screen } from './types.ts'

const isMainStreet = (x: number, z: number) => Math.abs(z) === 2 || (z === 6 && x <= 10)
  || (z === 9 && x >= 0) || (z === 12 && x >= -4 && x <= 17)
const isAvenue = (x: number, z: number) => (x === 4 && z <= 12) || (x === 10 && z <= 6) || (x === 17 && z >= -2)
  || (x === -3 && z <= 2) || (x === 15 && z === -3)
  || (x === -4 && z >= 6) || (x === 0 && z >= 6 && z <= 9)

function zoneOf(x: number, z: number, surface: BoardTile['surface']) {
  if (surface === 'plaza') return 'Place du Marché'
  if (surface === 'garden') return z > 4 ? (x < 5 ? 'Verger des Quais' : 'Jardin de la Digue') : 'Jardin'
  if (surface === 'water') return z === 9 ? 'Promenade inondée' : 'Chaussée effondrée'
  if (isMainStreet(x, z) && isAvenue(x, z)) return 'Carrefour'
  if (x === 15 && z === -3) return 'Impasse des Verriers'
  if (z > 4) return z === 9 ? 'Promenade des Écluses' : z === 12 ? 'Route de la Digue' : 'Rue des Quais'
  if (x >= 7) return isMainStreet(x, z) ? 'Rue du Levant' : 'Avenue des Verriers'
  return isMainStreet(x, z) ? 'Rue des Forges' : 'Rue des Tilleuls'
}

const hedgeGaps = new Set([
  'C1:D1', 'L4:M3', 'A5:B7', 'E5:D6', 'G6:G7', 'J5:K5', 'D8:E7', 'L8:K8',
  'P4:P3', 'R6:Q6', 'U6:U7', 'Y8:Z7',
  'D12:E11', 'Q12:Q14', 'W15:X15', 'R16:R17',
])

function buildHedges(tiles: BoardTile[]) {
  const edges: Screen[] = []
  const gardens = tiles.filter(tile => tile.surface === 'garden')
  const streets = tiles.filter(tile => tile.surface === 'road' || tile.surface === 'water' || tile.surface === 'exit')

  for (const garden of gardens) {
    for (const street of streets) {
      const gardenHalf = garden.span / 2
      const streetHalf = street.span / 2
      const reach = gardenHalf + streetHalf
      const bounds = { kind: 'hedge' as const, cost: 2, from: garden.cell.id, to: street.cell.id }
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

/** Quartier de ville envahi par la végétation. */
export const arcades = createPlan({
  id: 'arcades',
  title: 'Zone 04',
  name: 'Quartier des Arcades',
  summary: 'Rues étroites, haies qui cachent la vue, immeubles à fouiller.',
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
  ],
  start: { x: -6, z: 2 },
  exit: { x: 17, z: 13 },
  splitRows: [4],
  isMainStreet,
  isAvenue,
  isPlaza: (x, z) => x >= 5 && x <= 8 && z >= 10 && z <= 11,
  isFlooded: (x, z) => (x === 3 && z === 2) || (z === 9 && x >= 12 && x <= 14),
  zoneOf,
  portals: [
    { name: 'Arcades', cell: 'A3' },
    { name: 'Levant', cell: 'Z7' },
    { name: 'Quais', cell: 'C18' },
  ],
  barricades: [
    { from: 'B7', to: 'C7', cost: 2 },
    { from: 'G3', to: 'H3', cost: 2 },
    { from: 'T7', to: 'U7', cost: 2 },
    { from: 'F11', to: 'G11', cost: 2 },
  ],
  buildScreens: buildHedges,
})
