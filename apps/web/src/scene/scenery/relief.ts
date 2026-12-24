import type { BoardTile } from '../../board/types'
import { boardCenter, buildingAt, grid, plan } from '../../board/maps'
import { isStreet, margin, painted } from './groundPaint'

/** Hauteur du sable au-dessus du sol plat, en unités du monde ; la place se donne en cases. */
export type HeightAt = (x: number, z: number) => number

const samples = 12
const smooth = (from: number, to: number, value: number) => {
  const step = Math.min(1, Math.max(0, (value - from) / (to - from)))
  return step * step * (3 - 2 * step)
}
const hash = (x: number, z: number) => {
  const wave = Math.sin(x * 127.1 + z * 311.7) * 43758.5453
  return wave - Math.floor(wave)
}
/** Bruit doux entre 0 et 1. */
function drift(x: number, z: number) {
  const [col, row] = [Math.floor(x), Math.floor(z)]
  const [u, v] = [smooth(0, 1, x - col), smooth(0, 1, z - row)]
  const top = hash(col, row) * (1 - u) + hash(col + 1, row) * u
  const bottom = hash(col, row + 1) * (1 - u) + hash(col + 1, row + 1) * u
  return top * (1 - v) + bottom * v
}

const ridgeHeight = 1.32
/** Pente douce du côté du vent, raide de l’autre, en cases. */
const slopes = { windward: .66, leeward: .44 }

/** Modèle les dunes du plan. Le centre des cases, les pistes et la ville restent plats : les pions y tiennent debout. */
export function createRelief(tiles: BoardTile[]): HeightAt | undefined {
  if (!plan.ridges) return
  const [west, east] = [boardCenter.x - grid.columns / 2, boardCenter.x + grid.columns / 2]
  const [north, south] = [boardCenter.z - grid.rows / 2, boardCenter.z + grid.rows / 2]
  const tileAt = new Map<string, BoardTile>()
  for (const tile of tiles) {
    const inset = (tile.span - 1) / 2
    for (let col = 0; col < tile.span; col++) for (let row = 0; row < tile.span; row++) tileAt.set(`${tile.x - inset + col},${tile.z - inset + row}`, tile)
  }
  const outside = (x: number, z: number) => Math.max(west - x, x - east, north - z, z - south)
  const soft = (col: number, row: number) => !isStreet(col, row) && !buildingAt(col, row) && (outside(col, row) > 0 || plan.isDune(col, row))
  const ridges = plan.ridges.map(({ x, z, from, to }) => {
    const at = (x ?? z)!
    const middle = (from + to) / 2
    const paved = (side: number) => x === undefined ? isStreet(Math.round(middle), at + side) : isStreet(at + side, Math.round(middle))
    // Une dune qui borde une piste recule pour la laisser libre.
    return { along: x === undefined, at: at + (paved(.5) ? -.16 : 0) + (paved(-.5) ? .16 : 0), from, to }
  })

  /** 0 contre un mur, 1 dès qu’on s’en éloigne : une dune ne soulève jamais un bâtiment. */
  function clearOfWalls(x: number, z: number) {
    let away = 1
    for (const building of plan.buildings) {
      away = Math.min(away, Math.hypot(Math.max(0, Math.abs(x - building.x - 1) - 1.5), Math.max(0, Math.abs(z - building.z) - .5)))
    }
    return smooth(.08, .4, away)
  }

  function sample(x: number, z: number) {
    const [col, row] = [Math.round(x), Math.round(z)]
    let firm = 1
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      if (soft(col + dx, row + dz)) continue
      firm = Math.min(firm, Math.hypot(Math.max(0, Math.abs(x - col - dx) - .5), Math.max(0, Math.abs(z - row - dz) - .5)))
    }
    const loose = smooth(0, .42, firm)
    const away = outside(x, z)
    let height = 0
    if (loose) {
      const tile = tileAt.get(`${col},${row}`)
      const rim = tile ? smooth(.34, .95, Math.max(Math.abs(x - tile.x), Math.abs(z - tile.z)) / (tile.span / 2)) : 1
      height += loose * rim * (.12 + .58 * drift(x * 1.1 + 4, z * 1.1))
      if (away > 0) {
        // Au sud et à l’est, devant la caméra, les dunes restent basses.
        const tall = x < west || z < north ? 3.1 : .95
        const crest = 1 - Math.abs(2 * drift(x * .34 + z * .12, z * .42 + 7) - 1)
        height += loose * smooth(.1, margin * .75, away) * tall * crest ** 1.4
      }
    }
    for (const { along, at, from, to } of ridges) {
      const [place, across] = along ? [x, z - at] : [z, x - at]
      if (place < from || place > to) continue
      const shifted = across + .055 * Math.sin(place * 2.4 + at)
      const fall = Math.max(0, 1 - (shifted < 0 ? -shifted / slopes.windward : shifted / slopes.leeward))
      const ends = smooth(from, from + .5, place) * smooth(to, to - .5, place)
      height = Math.max(height, ridgeHeight * ends * (.82 + .36 * drift(place * 1.3, at)) * fall ** 1.35 + height * (1 - fall))
    }
    return height && height * clearOfWalls(x, z)
  }

  const [width, depth] = [painted.width * samples + 1, painted.depth * samples + 1]
  const heights = new Float32Array(width * depth)
  for (let row = 0; row < depth; row++) for (let col = 0; col < width; col++) heights[row * width + col] = sample(painted.x + col / samples, painted.z + row / samples)
  return (x, z) => {
    const px = Math.min(width - 1.001, Math.max(0, (x - painted.x) * samples))
    const pz = Math.min(depth - 1.001, Math.max(0, (z - painted.z) * samples))
    const [col, row] = [Math.floor(px), Math.floor(pz)]
    const at = row * width + col
    const top = heights[at] + (heights[at + 1] - heights[at]) * (px - col)
    const bottom = heights[at + width] + (heights[at + width + 1] - heights[at + width]) * (px - col)
    return top + (bottom - top) * (pz - row)
  }
}
