import type { BoardTile } from '../../board/types'
import { boardCenter, buildingAt, grid, isAvenue, isMainStreet, plan } from '../../board/maps'
import { isStreet, painted } from '../scenery/groundPaint'
import { createRandom, type Random } from '../scenery/random'
import { looks } from '../scenery/shapes'
import { cell, type Stage } from '../scenery/stage'
import * as desert from './desertProps'
import * as props from './streetProps'
import { drawVehicle, type VehicleKind } from './vehicle'

type Spot = [number, number]
const edges = { west: boardCenter.x - grid.columns / 2, east: boardCenter.x + grid.columns / 2, north: boardCenter.z - grid.rows / 2, south: boardCenter.z + grid.rows / 2 }

/** Convoi dispersé par la tempête, au ras des cases. */
const wrecks: [VehicleKind, number, number, number, number?][] = [
  ['fourgon', 12.72, 5.42, .35], ['épave', 18.4, -3.62, .15, 0x9c7a52], ['brûlée', 9.4, 13.1, .12], ['berline', -5.2, 7.42, .2, 0xa98b5e], ['épave', 18.9, 11.05, 1.3, 0x8a6a45],
]
const palms: [number, number, number?][] = [
  [-3.7, -3.2, 1], [-5.6, -4.25, .9], [3.6, -3.7, .95], [-3.25, .3, 1], [-6.2, .1, .85], [2.6, 1.32, .9], [3.4, 3.75, .95], [-3.3, 4.25, 1], [9.7, .25, 1], [5, .3, .85], [10.3, 4.3, .95], [9.3, 5.3, .8],
  [13, 1.35, 1], [17.6, 1.25, 1.05], [17.9, .35, .85], [19.2, 3.1, .9], [3.3, 7.3, .9], [-6.2, 10.35, 1], [5.1, 10.6, .95], [9.6, 10.2, 1.05], [10.3, 10.75, .85], [2.5, 10.6, .9], [19.25, 12.6, .9],
]

/** Coins de rue adossés à un mur, là où personne ne s’arrête. */
function drawAlleys(stage: Stage, random: Random, tiles: BoardTile[]) {
  const reserved = new Set<string>([...plan.portals.map(({ cell: id }) => id), ...plan.barricades.flatMap(({ from, to }) => [from, to])])
  const doorsteps = new Set(plan.buildDoors().map(door => door.outside))
  const taken: Spot[] = []
  const lanterns: Spot[] = []
  const free = (list: Spot[], x: number, z: number, gap: number) => list.every(([tx, tz]) => Math.hypot(tx - x, tz - z) > gap)
  for (const tile of tiles) {
    if (tile.surface !== 'road' || reserved.has(tile.cell.id) || plan.isDune(tile.x, tile.z)) continue
    for (const [sx, sz] of [[-1, 0], [1, 0], [0, -1], [0, 1]] as Spot[]) {
      if (isStreet(tile.x + sx, tile.z + sz)) continue
      const building = buildingAt(tile.x + sx, tile.z + sz)
      if (building && building.front > 0 && sz < 0 && building.x === tile.x) continue
      for (const along of [-.4, .4]) {
        if (building && doorsteps.has(tile.cell.id)) continue
        const [x, z] = [tile.x + (sx ? sx * .4 : along), tile.z + (sz ? sz * .4 : along)]
        if (free(lanterns, x, z, 2.6) && random.chance(.55)) {
          desert.drawLantern(stage, random, x, z, Math.atan2(sz, -sx), random.chance(.75))
          lanterns.push([x, z])
          taken.push([x, z])
          continue
        }
        if (!free(taken, x, z, .7) || !random.chance(.45)) continue
        taken.push([x, z])
        const roll = random()
        if (roll < .42) desert.drawJars(stage, random, x, z, random.pick([2, 3, 4]))
        else if (roll < .62) desert.drawCrates(stage, random, x, z)
        else if (roll < .74) props.drawLuggage(stage, random, x, z)
        else if (roll < .86) props.drawRobotScrap(stage, random, x, z)
        else if (roll < .93) props.drawCharger(stage, x, z, Math.atan2(-sx, -sz), random.chance(.4))
        else desert.drawScrub(stage, random, x, z, .8)
      }
    }
  }
  for (const [x, z, turn] of [[-1.6, -2.3, .1], [6.2, 1.72, 0], [9, -2.28, .05], [-4.4, 6.3, .05], [2, 5.7, 1.5], [4.32, 3.6, 1.6]]) desert.drawRug(stage, random, x, z, turn)
}

/** Cours intérieures et dunes : le milieu de chaque case reste libre. */
function drawOpenGround(stage: Stage, random: Random, tiles: BoardTile[]) {
  const busy = (x: number, z: number, gap: number) => wrecks.some(([, wx, wz]) => Math.hypot(wx - x, wz - z) < gap + .75) || palms.some(([px, pz]) => Math.hypot(px - x, pz - z) < gap + .1)
  for (const { x, z, span, surface } of tiles) {
    if (surface !== 'garden' && surface !== 'dune') continue
    const reach = span / 2 - .15
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const [px, pz] = [x + sx * (reach - random() * .08), z + sz * (reach - random() * .08)]
      if (busy(px, pz, .26)) continue
      const roll = random()
      if (surface === 'garden') {
        if (roll < .3) desert.drawJars(stage, random, px, pz)
        else if (roll < .42) desert.drawCrates(stage, random, px, pz)
        else if (roll < .62) desert.drawScrub(stage, random, px, pz)
        else if (roll < .7) desert.drawRocks(stage, random, px, pz, .8)
        else if (roll < .76) props.drawRobotScrap(stage, random, px, pz)
      } else if (roll < .24) desert.drawScrub(stage, random, px, pz, random.range(.8, 1.3))
      else if (roll < .38) desert.drawRocks(stage, random, px, pz, random.range(.7, 1.15))
      else if (roll < .42) props.drawRobotScrap(stage, random, px, pz)
      else if (roll < .45) desert.drawBones(stage, random, px, pz)
      else if (roll < .47) props.drawTyres(stage, random, px, pz, 1)
    }
  }
}

/** Une porte : deux tours, des battants et ses bannières. */
function drawGateway(stage: Stage, x: number, z: number, alongX: boolean, open: boolean, kind: number) {
  for (const side of [-1, 1]) {
    const [tx, tz] = alongX ? [x + side * .62, z] : [x, z + side * .62]
    desert.drawTower(stage, tx, tz, open ? 1.75 : 2.3, .62)
    desert.drawBanner(stage, tx + (alongX ? 0 : .02), tz + .14, open ? 1.55 : 2, kind)
  }
  desert.drawGate(stage, x, z, alongX, open)
}

/** L’enceinte suit les obstacles du plan au sud et à l’est, et ferme la ville au nord et à l’ouest, hors du plateau. */
function drawWalls(stage: Stage, random: Random) {
  const { east, south } = { east: 11.5, south: 6.5 }
  const [north, west] = [edges.north - .16, edges.west - .16]
  const low = 1.12
  const tall = 2
  desert.drawRampart(stage, random, { x: east, from: edges.north, to: 1.2, height: low })
  desert.drawRampart(stage, random, { x: east, from: 2.8, to: south, height: low })
  desert.drawRampart(stage, random, { z: south, from: edges.west, to: -2.5, height: low, broken: [false, true] })
  desert.drawRampart(stage, random, { z: south, from: -1.5, to: 3.2, height: low, broken: [true, false] })
  desert.drawRampart(stage, random, { z: south, from: 4.8, to: east, height: low })
  drawGateway(stage, east, 2, false, true, 0)
  drawGateway(stage, 4, south, true, true, 2)
  for (const [from, to] of [[edges.west, -2.8], [-1.2, 10.2], [11.45, east + .1]]) desert.drawRampart(stage, random, { z: north, from, to, height: tall })
  for (const [from, to] of [[edges.north, -2.72], [-1.28, 1.2], [2.8, 5.2], [6.4, south + .1]]) desert.drawRampart(stage, random, { x: west, from, to, height: tall })
  for (const x of [-2, 11]) drawGateway(stage, x, north, true, false, 1)
  for (const z of [2, 6]) drawGateway(stage, west, z, false, false, 3)
  for (const [x, z, height] of [[west, north, 2.7], [east, north, 2.5], [east, south, 1.7], [west, south, 1.7]]) desert.drawTower(stage, x, z, height, .82)
}

function drawSouk(stage: Stage, random: Random) {
  for (const [index, [x, z, turn]] of ([[.35, -1.24, 0], [1.5, -1.24, 0], [2.65, -1.24, 0], [3.26, -.1, -Math.PI / 2]] as const).entries()) desert.drawBazaar(stage, random, x, z, turn, index)
  desert.drawRug(stage, random, -.12, .22, .06)
  desert.drawRug(stage, random, 2.1, .24, -.05)
  desert.drawJars(stage, random, -.32, -1.02, 4)
  desert.drawLantern(stage, random, 1.5, .3, 0)
  // Générateur du souk, au bord de sa case.
  const k = stage.props
  stage.footprints.push({ x: 1.5, z: -.52, width: .34, depth: .42, strength: .8 })
  k.at({ x: 1.5 * cell, y: .065, z: -.52 * cell }, () => {
    k.box(.74, .5, .95, 0x7a6a3a, 0, .1, 0, { look: looks.armor, bevel: .05 })
    k.box(.8, .1, 1.02, 0x3a3f40, 0, 0, 0, { look: looks.metal })
    k.cylinder(.09, .09, .34, 0x4a5558, .2, .58, -.25, { sides: 12, look: looks.rust })
    for (let slat = 0; slat < 5; slat++) k.box(.02, .3, .08, 0x23292b, -.375, .2, -.3 + slat * .15, { bevel: 0, look: looks.metal })
    k.cable([[-.3, .3, .45], [-.5, .05, .7], [-.9, .02, .75], [-1.3, .02, .5]], .025, 0x2e3033)
  })
}

/** Au-delà du plateau : palmeraie au nord, erg partout ailleurs, et le colosse que la tempête a découvert. */
function drawHorizon(stage: Stage, random: Random) {
  desert.drawColossus(stage, 15.2, edges.north - 1.25, .35)
  const portals = plan.portals.map(({ cell: id }) => [id.charCodeAt(0) - 71, Number(id.slice(1)) - 5] as const)
  for (let index = 0; index < 95; index++) {
    const x = random.range(painted.x + .4, painted.x + painted.width - .4)
    const z = random.range(painted.z + .4, painted.z + painted.depth - .4)
    const away = Math.max(edges.west - x, x - edges.east, edges.north - z, z - edges.south)
    if (away < .55 || isStreet(Math.round(x), Math.round(z)) || portals.some(([px, pz]) => Math.hypot(px - x, pz - z) < 2)) continue
    if (Math.hypot(x - 15.2, z - edges.north + 1.25) < 1.7) continue
    const behind = x < edges.west || z < edges.north
    const roll = random()
    if (behind && roll < .3) desert.drawPalm(stage, random, x, z, random.range(.9, 1.2))
    else if (roll < .55) desert.drawRocks(stage, random, x, z, random.range(1, 2))
    else if (roll < .85) desert.drawScrub(stage, random, x, z, random.range(.9, 1.5))
    else if (roll < .9) desert.drawBones(stage, random, x, z)
  }
}

/** Piquets et corde autour des sables mouvants, roue à demi avalée. */
function drawQuicksand(stage: Stage, random: Random, { x, z }: BoardTile) {
  const k = stage.props
  const along = isMainStreet(x, z) && !isAvenue(x, z)
  for (const side of [-1, 1]) for (const step of [-.36, .36]) {
    const [px, pz] = along ? [x + step, z + side * .47] : [x + side * .47, z + step]
    k.cylinder(.025, .035, .5, 0x6e4f35, px * cell, .04, pz * cell, { sides: 6, rz: random.range(-.18, .18), rx: random.range(-.18, .18) })
    k.box(.16, .1, .012, 0xa5432c, px * cell + .07, .42, pz * cell, { look: looks.fabric, bevel: 0 })
  }
  k.ring(.24, .085, 0x1f1d1c, (x + (along ? .3 : -.28)) * cell, .06, (z + (along ? -.27 : .3)) * cell, { rx: .5, ry: random() * 3, look: looks.rubber })
}

/** Compose la Kasbah des Sables : médina serrée, enceinte crénelée, dunes et convoi perdu. */
export function drawDesertScenery(stage: Stage, tiles: BoardTile[]) {
  const random = createRandom('Kasbah des Sables')
  drawWalls(stage, random)
  drawAlleys(stage, random, tiles)
  drawOpenGround(stage, random, tiles)
  drawSouk(stage, random)
  for (const tile of tiles) if (tile.surface === 'water') drawQuicksand(stage, random, tile)
  for (const [kind, x, z, turn, tint] of wrecks) drawVehicle(stage, random, kind, x, z, turn, tint)
  for (const [x, z, size] of palms) desert.drawPalm(stage, random, x, z, size)
  desert.drawWell(stage, -4.95, .32)
  desert.drawWell(stage, 13.4, .62)
  desert.drawTent(stage, random, -3.3, 10.42, .1, 0)
  desert.drawTent(stage, random, 3.02, 11.02, 1.5, 2)
  desert.drawTent(stage, random, 12.9, 2.66, 0, 1)
  desert.drawSolar(stage, 5.2, 9.72, 0)
  desert.drawSolar(stage, 16.9, 6.75, .1)
  for (const [x, z] of [[-3, 12.05], [5.98, 7.02], [15.2, -2.1]] as Spot[]) desert.drawAntenna(stage, random, x, z)
  for (const [x, z] of [[1.05, 12.95], [12.95, 3.85], [18.7, 6.95]] as Spot[]) desert.drawCrates(stage, random, x, z, true)
  drawHorizon(stage, random)
}
