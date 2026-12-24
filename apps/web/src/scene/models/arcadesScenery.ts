import { barricades, buildDoors, buildingAt, buildHedges, district, isMainStreet, portalDefinitions } from '../../board/arcades'
import type { BoardTile } from '../../board/types'
import { isStreet, margin, painted, sidewalk } from '../scenery/groundPaint'
import { createRandom, type Random } from '../scenery/random'
import { looks } from '../scenery/shapes'
import { cell, setDown, type Stage } from '../scenery/stage'
import * as props from './streetProps'
import { drawBush, drawHedge, drawTree, drawTuft } from './vegetation'
import { drawVehicle, type VehicleKind } from './vehicle'

type Spot = [number, number]

/** Épaves garées dans les grands jardins, au ras d’un bord : le milieu de la case reste libre. */
const wrecks: [VehicleKind, number, number, number, number?][] = [
  ['berline', -5.35, -.1, .08, 0x5d8583], ['fourgon', -2.28, 2.92, .05], ['brûlée', 1.5, -1.1, 3.05], ['épave', 7.55, -1.1, -.07, 0x7b6a5c],
  ['berline', 6.12, 3.4, 1.5, 0x73574f], ['fourgon', 13.55, -1.08, 3.1], ['épave', 18.55, -1.1, .05, 0x5f7480], ['brûlée', 18.5, 2.92, .08],
  ['berline', 14.55, 4.9, 3.2, 0x687259], ['épave', -5.4, 6.92, .06, 0x5d6f7c], ['fourgon', 13.5, 6.92, -.04], ['épave', -5.5, 10.9, 3.1, 0x7a5a50],
  ['berline', 19.08, 7.5, 1.62, 0x7c7665], ['épave', 9.9, 11.1, 1.52, 0x5d8583],
]

/** Bouchons figés au bout des rues, juste derrière le bord du plateau. */
const roadblocks: [VehicleKind, number, number, number, number?][] = [
  ['berline', -7.75, 2.1, 1.1, 0x73574f], ['épave', -7.7, 5.85, .5, 0x687259], ['fourgon', 20.75, -2.05, 1.95], ['épave', 20.6, 9.1, .9, 0x5d6f7c],
  ['berline', 3.85, -5.5, .5, 0x5f7480], ['brûlée', 10.1, -5.55, 2.5], ['épave', -2.9, -5.6, 1.2, 0x5d8583], ['épave', 21.4, 2.9, .3, 0x7b6a5c],
]

const trees: [number, number, number?][] = [
  [-6.25, 1.25, 1], [.72, .22, .8], [2.32, .25, .85], [4.72, -1.2, 1], [6.2, .3, .85], [8.35, .3, 1], [10.75, -1.25, 1], [12.3, .3, .9], [14.8, .28, 1.05], [16.2, .3, .9],
  [19.3, .35, .9], [-1.2, 2.75, .8], [4.75, 2.75, .95], [17.75, 4.2, .85], [11.8, 4.8, 1], [13.3, 6.2, .85], [16.2, 4.75, 1], [19.25, 5.2, .9], [-6.25, 8.2, 1], [-3.2, 6.8, .95], [-1.75, 8.2, .85],
  [.75, 6.8, 1], [2.25, 8.2, .8], [10.75, 6.8, .9], [15, 6.8, 1.05], [17.75, 8.2, .8], [-6.25, 9.1, .9], [-3.2, 8.8, 1], [8.8, 9.75, .9], [19.2, 9.9, 1], [17.8, 11.8, .85], [19.25, 13.1, .9], [-6.3, 12.3, .8], [5.8, -4.2, 1], [14.2, 12.7, .8],
]

const benches: [number, number, number][] = [[2.6, -.62, 0], [5.25, .92, 0], [11.4, .92, Math.PI], [-1.2, 8.15, Math.PI], [5.1, 9.66, 0], [8.1, 9.66, 0], [15.3, 7.02, 0], [2.4, 6.98, 0]]
const containers: [number, number, number, boolean?][] = [[-4.32, -1.5 + .98, 0, true], [.62, 1.2, 1.57], [15.6, -.35, 1.57, true], [10.55, 4.4, 1.57], [.68, 5.35, 0], [12.4, 10.72, 0, true], [-2.3, 12.75, 0]]

/** Une place libre au coin d’une case de rue, sur le trottoir. */
function kerbSpots(tiles: BoardTile[]) {
  const reserved = new Set<string>([...portalDefinitions.map(({ cell: id }) => id), ...barricades.flatMap(({ from, to }) => [from, to])])
  const doorsteps = new Map(buildDoors().map(door => [door.outside, door]))
  const spots: { x: number; z: number; side: Spot; tile: BoardTile; walled: boolean }[] = []
  for (const tile of tiles) {
    if (tile.surface !== 'road' || reserved.has(tile.cell.id)) continue
    for (const side of [[-1, 0], [1, 0], [0, -1], [0, 1]] as Spot[]) {
      if (isStreet(tile.x + side[0], tile.z + side[1])) continue
      const reach = .5 - sidewalk * .62
      const building = buildingAt(tile.x + side[0], tile.z + side[1])
      const walled = !!building
      // Rien devant une enseigne accrochée au mur de rue.
      if (building && building.kind !== 'residence' && building.front > 0 && side[1] < 0 && building.x === tile.x) continue
      const door = doorsteps.get(tile.cell.id)
      for (const along of [-.4, .4]) {
        if (door && walled && Math.abs(along) < .38) continue
        spots.push({ x: tile.x + (side[0] ? side[0] * reach : along), z: tile.z + (side[1] ? side[1] * reach : along), side, tile, walled })
      }
    }
  }
  return spots
}

function drawStreets(stage: Stage, random: Random, tiles: BoardTile[]) {
  const taken: Spot[] = []
  const free = (x: number, z: number, gap: number) => taken.every(([tx, tz]) => Math.hypot(tx - x, tz - z) > gap)
  const lamps: Spot[] = []
  for (const { x, z, side, tile, walled } of kerbSpots(tiles)) {
    const inward = Math.atan2(side[1], -side[0])
    const facing = Math.atan2(-side[0], -side[1])
    if (lamps.every(([lx, lz]) => Math.hypot(lx - x, lz - z) > 2.75) && random.chance(.6)) {
      props.drawLamp(stage, random, x, z, inward, random.chance(.66), random.chance(.4))
      lamps.push([x, z])
      taken.push([x, z])
      continue
    }
    if (!free(x, z, .62) || !random.chance(.5)) continue
    taken.push([x, z])
    const crossing = isMainStreet(tile.x, tile.z) && [-1, 1].some(step => isStreet(tile.x + step, tile.z - 1) || isStreet(tile.x + step, tile.z + 1))
    const roll = random()
    if (crossing && roll < .4) props.drawTrafficLight(stage, random, x, z, facing)
    else if (roll < .5) props.drawBin(stage, x, z, random.chance(.35), random() * 6)
    else if (roll < .58) props.drawTyres(stage, random, x, z, random.pick([1, 2, 3, 3]))
    else if (roll < .66) props.drawLooseWheel(stage, random, x, z, random.chance(.3))
    else if (roll < .75) props.drawLuggage(stage, random, x, z)
    else if (roll < .81 && walled) props.drawCabinet(stage, x, z, facing)
    else if (roll < .87) props.drawCharger(stage, x, z, facing, random.chance(.4))
    else if (roll < .94) props.drawRobotScrap(stage, random, x, z)
    else props.drawCone(stage, x, z, random.chance(.6), random() * 6)
  }
  for (const [x, z] of [[2.96, -2], [8.96, -2], [18, -2]]) {
    props.drawShelter(stage, x, z - .375, 0)
  }
  for (const [x, z, turn] of [[-4.62, 1.63, .1], [11.35, -1.64, 0], [5.4, 6.36, .05], [-1.45, 5.65, 3.1], [13.3, 11.64, .1]]) props.drawBicycle(stage, x, z, turn)
  for (const [x, z, turn] of [[-3.38, -1.38, -.4], [3.62, 1.4, .3], [10.38, 1.4, 3.4], [16.6, 8.62, .4], [4.38, 8.6, 3.5], [.36, 8.64, 3.2]]) props.drawScreen(stage, random, x, z, turn)
  for (const { x, z } of tiles.filter(tile => tile.surface === 'road')) {
    if (!random.chance(.24)) continue
    const alongX = isMainStreet(x, z)
    const side = random.pick([-1, 1])
    if (alongX ? isStreet(x, z + side) : isStreet(x + side, z)) continue
    props.drawCable(stage.props, random, x + (alongX ? 0 : side * .385), z + (alongX ? side * .385 : 0), random.range(.5, .95), alongX, .125)
  }
}

function drawFloodedStreet(stage: Stage, random: Random, { x, z }: BoardTile) {
  const k = stage.props
  for (let slab = 0; slab < 9; slab++) {
    const angle = slab / 9 * Math.PI * 2 + random.range(-.2, .2)
    const reach = random.range(.4, .47)
    const [dx, dz] = [Math.cos(angle) * reach, Math.sin(angle) * reach]
    k.box(random.range(.35, .62), .1, random.range(.28, .45), random.pick([0x5e5b55, 0x6b6760, 0x55524d]), (x + dx) * cell, .02, (z + dz) * cell,
      { ry: random() * 3, rx: random.range(-.22, .22), rz: random.range(-.2, .2), bevel: .015 })
  }
  k.cable([[(x - .42) * cell, .02, (z + .3) * cell], [(x - .36) * cell, .3, (z + .33) * cell], [(x - .25) * cell, .02, (z + .38) * cell]], .03, 0x6b4a3c, { look: looks.rust })
}

function drawGardens(stage: Stage, random: Random, tiles: BoardTile[]) {
  const gardens = tiles.filter(tile => tile.surface === 'garden')
  const busy = (x: number, z: number, gap: number) => wrecks.some(([, wx, wz]) => Math.abs(wx - x) < gap + .75 && Math.abs(wz - z) < gap + .4)
    || trees.some(([tx, tz]) => Math.hypot(tx - x, tz - z) < gap) || benches.some(([tx, tz]) => Math.hypot(tx - x, tz - z) < gap + .2)
    || containers.some(([tx, tz]) => Math.hypot(tx - x, tz - z) < gap + .25)
  for (const { x, z, span } of gardens) {
    const edge = span / 2 - .13
    for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      const [px, pz] = [x + sx * (edge - random() * .06), z + sz * (edge - random() * .06)]
      if (busy(px, pz, .24)) continue
      const roll = random()
      if (roll < .24) drawBush(stage, random, px, pz, random.range(.55, .85))
      else if (roll < .29) props.drawRobotScrap(stage, random, px, pz)
      else if (roll < .33) props.drawTyres(stage, random, px, pz, random.pick([1, 2]))
      else if (roll < .37) props.drawLuggage(stage, random, px, pz)
      else if (roll < .39) props.drawDrone(stage, random, px, pz)
      else if (roll < .47) for (let stone = 0; stone < 4; stone++) {
        stage.props.ball(random.range(.07, .17), random.pick([0x77716a, 0x6a665f, 0x827b6f]), px * cell + random.range(-.25, .25), .08, pz * cell + random.range(-.25, .25), { ry: random() * 3, rx: random() })
      }
    }
    for (let tuft = 0; tuft < span * span * 24; tuft++) {
      const [px, pz] = [x + (random() - .5) * span, z + (random() - .5) * span]
      const central = Math.hypot(px - x, pz - z) < .42
      if (central && random.chance(.8)) continue
      drawTuft(stage, random, px, pz, central ? .1 : random.range(.13, .3))
    }
  }
}

function drawPlaza(stage: Stage, random: Random) {
  props.drawFountain(stage, 6.5, 10.5)
  props.drawStall(stage, random, 5.42, 11.23, 0)
  props.drawStall(stage, random, 7.6, 11.23, 0, 0x7a4238)
  props.drawStall(stage, random, 8.2, 9.86, .06, 0x5f6b5a)
  for (const [x, z] of [[4.68, 11.3], [8.32, 11.32]]) drawBush(stage, random, x, z, .8)
  props.drawLamp(stage, random, 4.72, 9.74, 0, true)
  props.drawLamp(stage, random, 8.3, 10.5, Math.PI, true, true)
  props.drawLuggage(stage, random, 4.72, 10.5, true)
  props.drawDrone(stage, random, 6.5, 9.78)
}

/** Abords : assez pour que la ville continue, trop sombres et trop encombrés pour sembler jouables. */
function drawOutskirts(stage: Stage, random: Random) {
  const west = painted.x + margin
  const north = painted.z + margin
  const east = west + district.columns
  const south = north + district.rows
  for (const [kind, x, z, turn, tint] of roadblocks) drawVehicle(stage, random, kind, x, z, turn, tint)
  for (const [x, z] of [[west - .16, 1.82], [west - .16, 6.1], [east + .16, -1.9], [east + .16, 9.1]] as Spot[]) props.drawConcreteBlock(stage, x, z, Math.PI / 2 + random.range(-.12, .12), 1.7)
  for (const [x, z] of [[4.05, north - .16], [10, north - .16], [-2.95, north - .16]] as Spot[]) props.drawConcreteBlock(stage, x, z, random.range(-.12, .12), 1.7)
  drawFence(stage, random, west, east, north, south)
  for (let index = 0; index < 130; index++) {
    const x = random.range(painted.x + .4, painted.x + painted.width - .4)
    const z = random.range(painted.z + .4, painted.z + painted.depth - .4)
    const outX = Math.max(west - x, x - east)
    const outZ = Math.max(north - z, z - south)
    const away = Math.max(outX, outZ)
    if (away < .3 || isStreet(Math.round(x), Math.round(z)) || roadblocks.some(([, rx, rz]) => Math.hypot(rx - x, rz - z) < 1)) continue
    if (portalDefinitions.length && (Math.hypot(x - west, z + 2) < 1.3 || Math.hypot(x - east, z - 2) < 1.4 || Math.hypot(x + 4, z - south) < 1.4 || Math.hypot(x - 17, z - south) < 1.4)) continue
    // Au sud et à l’est, devant la caméra, rien de haut.
    const behind = x < west || z < north
    const roll = random()
    if (behind && roll < .3) drawTree(stage, random, x, z, random.range(.75, 1.05), random.chance(.4))
    else if (roll < .55) drawBush(stage, random, x, z, random.range(.7, 1.1))
    else if (roll < .62) props.drawTyres(stage, random, x, z, 2)
    else if (roll < .8) ruin(stage, random, x, z)
    for (let tuft = 0; tuft < 7; tuft++) drawTuft(stage, random, x + random.range(-.5, .5), z + random.range(-.4, .4), .26)
  }
}

/** Grillage de quarantaine : il dit clairement où s’arrête le plateau. */
function drawFence({ props: k }: Stage, random: Random, west: number, east: number, north: number, south: number) {
  const runs: [Spot, Spot][] = [[[west, north], [east, north]], [[west, south], [east, south]], [[west, north], [west, south]], [[east, north], [east, south]]]
  for (const [[x0, z0], [x1, z1]] of runs) {
    const alongX = z0 === z1
    const length = alongX ? x1 - x0 : z1 - z0
    const out = alongX ? (z0 === north ? -.07 : .07) : x0 === west ? -.07 : .07
    for (let step = 0; step < length; step++) {
      const [x, z] = alongX ? [x0 + step + .5, z0 + out] : [x0 + out, z0 + step + .5]
      const inside: Spot = alongX ? [x, z0 + (z0 === north ? .5 : -.5)] : [x0 + (x0 === west ? .5 : -.5), z]
      if (isStreet(...inside) || random.chance(.1)) continue
      const lean = random.range(-.12, .12)
      k.at({ x: x * cell, y: .05, z: z * cell, ry: alongX ? 0 : Math.PI / 2, rx: lean }, () => {
        for (const side of [-1, 1]) k.box(.05, .92, .05, 0x4d5354, side * 1.25, 0, 0, { look: looks.rust, bevel: 0 })
        for (const y of [.12, .46, .82]) k.box(2.5, .018, .018, 0x6a7070, 0, y, 0, { look: looks.metal, bevel: 0 })
        for (let wire = 0; wire < 9; wire++) for (const tilt of [-.72, .72]) k.box(.009, .94, .009, 0x767c7a, -1.12 + wire * .28, .12, 0, { rz: tilt * (wire > 1 && wire < 7 ? 1 : .2), look: looks.metal, bevel: 0 })
      })
    }
  }
}

function ruin(stage: Stage, random: Random, x: number, z: number) {
  const turn = random.pick([0, Math.PI / 2])
  const tint = random.pick([0xa58370, 0x838c80, 0x977a6c])
  setDown(stage, x, z, turn, [1.7, .3], () => {
    let at = -.8
    let height = random.range(.5, .9)
    while (at < .8) {
      const width = random.range(.18, .4)
      stage.walls.box(width, height, .24, tint, at + width / 2, 0, 0, { look: [.9, 0, .62, 0], bevel: .02 })
      at += width
      height = Math.max(.15, height + random.range(-.35, .25))
    }
    for (let brick = 0; brick < 12; brick++) stage.props.box(.17, .065, .085, random.pick([0x6d4336, 0x7a5040, 0x5f3b31]), random.range(-1, 1), 0, random.range(-.5, .5), { ry: random() * 3, bevel: .01 })
  })
}

/** Compose tout le décor du quartier à partir du plan, sans toucher aux règles. */
export function drawArcadesScenery(stage: Stage, tiles: BoardTile[]) {
  const random = createRandom('quartier des Arcades')
  for (const hedge of buildHedges(tiles)) drawHedge(stage, random, hedge)
  drawStreets(stage, random, tiles)
  for (const tile of tiles) if (tile.surface === 'water') drawFloodedStreet(stage, random, tile)
  drawGardens(stage, random, tiles)
  for (const [kind, x, z, turn, tint] of wrecks) drawVehicle(stage, random, kind, x, z, turn, tint)
  for (const [index, [x, z, size]] of trees.entries()) drawTree(stage, random, x, z, size, index % 9 === 5)
  for (const [x, z, turn] of benches) props.drawBench(stage, x, z, turn)
  for (const [x, z, turn, open] of containers) props.drawContainer(stage, x, z, turn, random.pick([0x4c6152, 0x465a63, 0x5f5a4a]), open)
  drawPlaza(stage, random)
  drawOutskirts(stage, random)
}
