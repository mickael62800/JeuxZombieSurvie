import type { BoardTile, Building, Screen, Spot } from './types.ts'

/** Toutes les cartes partagent la même grille : 26 colonnes de A à Z, 18 rangées. */
export const grid = { columns: 26, rows: 18, cellScale: 2.6 }
const firstColumn = -6
const firstRow = -4
const lastColumn = firstColumn + grid.columns - 1
const lastRow = firstRow + grid.rows - 1
export const boardCenter = { x: (firstColumn + lastColumn) / 2, z: (firstRow + lastRow) / 2 }
export const cellId = (x: number, z: number) => String.fromCharCode(65 + x - firstColumn) + (z - firstRow + 1)

export type PlanSource = {
  id: string
  title: string
  name: string
  summary: string
  buildings: Building[]
  /** Case de départ de l’équipe. */
  start: Spot
  exit: Spot
  isMainStreet: (x: number, z: number) => boolean
  isAvenue: (x: number, z: number) => boolean
  isPlaza: (x: number, z: number) => boolean
  isFlooded: (x: number, z: number) => boolean
  /** Sable mou : il ralentit les robots lourds. */
  isDune?: (x: number, z: number) => boolean
  zoneOf: (x: number, z: number, surface: BoardTile['surface']) => string
  portals: { name: string; cell: string }[]
  barricades: { from: string; to: string; cost: number }[]
  /** Rangées dont le bord sud n’est jamais au milieu d’une grande case. */
  splitRows?: number[]
  /** Crêtes de dune, tenues à x ou à z constant. */
  ridges?: { x?: number; z?: number; from: number; to: number }[]
  buildScreens: (tiles: BoardTile[]) => Screen[]
  /** Une manche sur `storm`, le sable bouche la vue dehors. */
  storm?: number
}

const rooms = ['Séjour', 'Entrée', 'Cuisine']

/** Complète la description d’une carte avec ses cases, ses portes et ses repères. */
export function createPlan(source: PlanSource) {
  const { buildings, isMainStreet, isAvenue, isPlaza } = source
  const isRoad = (x: number, z: number) => isMainStreet(x, z) || isAvenue(x, z)
  const isDune = source.isDune ?? (() => false)
  const buildingAt = (x: number, z: number) => buildings.find(building => x >= building.x && x < building.x + 3 && z === building.z)

  function buildTiles() {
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
          const surface = x === source.exit.x && z === source.exit.z ? 'exit' : source.isFlooded(x, z) ? 'water' : 'road'
          const zone = x === source.start.x && z === source.start.z ? 'Départ des survivants' : surface === 'exit' ? 'Sortie' : source.zoneOf(x, z, surface)
          tiles.push({ cell: { id, zone }, x, z, span: 1, surface })
          continue
        }
        const kindOf = (col: number, row: number) => isPlaza(col, row) ? 'plaza' : isDune(col, row) ? 'dune' : 'garden'
        const surface = kindOf(x, z)
        const block = [[x, z], [x + 1, z], [x, z + 1], [x + 1, z + 1]]
        const zone = source.zoneOf(x, z, surface)
        const canMerge = !source.splitRows?.includes(z) && block.every(([col, row]) =>
          col <= lastColumn && row <= lastRow && kindOf(col, row) === surface && !buildingAt(col, row) && !isRoad(col, row) && !covered.has(cellId(col, row)))
        if (canMerge) {
          block.forEach(([col, row]) => covered.add(cellId(col, row)))
          tiles.push({ cell: { id, zone }, x: x + .5, z: z + .5, span: 2, surface })
        } else tiles.push({ cell: { id, zone }, x, z, span: 1, surface })
      }
    }
    return tiles
  }

  const buildDoors = () => buildings.map(building => {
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

  return { ...source, isRoad, isDune, buildingAt, buildTiles, buildDoors, spawn: cellId(source.start.x, source.start.z) }
}

export type Plan = ReturnType<typeof createPlan>
export type Door = ReturnType<Plan['buildDoors']>[number]
