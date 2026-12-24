import { district } from '../../board/arcades'
import type { Building } from '../../board/types'
import { looks, type Look } from '../scenery/shapes'
import { createRandom, type Random } from '../scenery/random'
import { cell, type Stage } from '../scenery/stage'
import { furnish, furnishHall } from './furniture'
import { drawIvy } from './vegetation'

const wallHeight = 1.1
const thickness = .26
const capColor = 0x9f917b
const woodwork = 0x6e4a30
const teal = 0x3f6f70

/** Une teinte par usage : le joueur reconnaît le bâtiment à sa façade. */
const facades: Record<Building['kind'], number[]> = {
  residence: [0xa58370, 0xa08a74, 0x977a6c],
  cafe: [0x6f918c, 0x66888a],
  shop: [0xa8664c, 0x9c6650],
  workshop: [0x838c80, 0x79857f],
}

type Segment = { x: number; z: number; turn: number; building: Building; door: boolean; front: boolean }

const plaster = (damage: number): Look => [.9, 0, damage, 0]

function drawSegment(stage: Stage, random: Random, { x, building, door, front }: Segment) {
  const { walls, props } = stage
  const tint = facades[building.kind][building.name.length % facades[building.kind].length]
  const damage = random.pick([.18, .28, .38, .5])

  /** Pan de mur de `from` à `to`, avec soubassement et couronnement. */
  function run(from: number, to: number, height = wallHeight, capped = true) {
    const width = to - from
    const middle = (from + to) / 2
    walls.box(width, height, thickness, tint, middle, 0, 0, { look: plaster(capped ? damage : Math.max(damage, .5)), bevel: capped ? 0 : .02 })
    walls.box(width, .16, thickness + .07, 0x6d675d, middle, 0, 0, { look: plaster(0), bevel: .02 })
    if (capped) walls.box(width + .02, .075, thickness + .1, capColor, middle, height, 0, { look: plaster(0), bevel: .025 })
  }

  if (door) {
    run(-1.3, -.96)
    run(.96, 1.3)
    const jamb = building.kind === 'workshop' ? 0x4a5558 : building.kind === 'residence' ? woodwork : teal
    for (const side of [-1, 1]) {
      props.box(.13, 2.08, thickness + .1, jamb, side * .96, 0, 0, { look: looks.satin })
      props.box(.2, .1, thickness + .18, jamb, side * .96, 0, 0, { look: looks.satin })
    }
    props.box(2.18, .17, thickness + .12, jamb, 0, 2.02, 0, { look: looks.satin })
    props.box(2.32, .06, thickness + .2, capColor, 0, 2.19, 0)
    props.box(1.86, .035, .44, 0x7d766a, 0, 0, .04, { bevel: .012 })
    return
  }

  const choice = random()
  const shopFront = front && (building.kind === 'shop' || building.kind === 'cafe')
  if (shopFront || (front && choice < .75) || choice < .2) {
    // Fenêtre coupée à hauteur d’appui : dormant, vitre brisée, volets.
    const half = shopFront ? .98 : .56
    const sill = shopFront ? .4 : .6
    run(-1.3, -half)
    run(half, 1.3)
    walls.box(half * 2, sill, thickness, tint, 0, 0, 0, { look: plaster(damage), bevel: 0 })
    walls.box(half * 2, .16, thickness + .07, 0x6d675d, 0, 0, 0, { look: plaster(0), bevel: .02 })
    walls.box(half * 2 + .1, .06, thickness + .16, capColor, 0, sill, 0, { look: plaster(0), bevel: .02 })
    const frame = building.kind === 'residence' ? 0x7a7565 : teal
    for (const side of [-1, 1]) props.box(.07, wallHeight - sill, .1, frame, side * (half - .035), sill + .05, 0)
    props.box(.05, wallHeight - sill - .1, .08, frame, shopFront ? -.3 : 0, sill + .05, 0)
    for (let shard = 0; shard < 7; shard++) {
      const width = random.range(.08, .2)
      const at = random.range(-half + .15, half - .15)
      const tall = .1 + shard % 4 * .07
      props.slab('éclat' + shard % 4, [[-.09, 0], [.1, 0], [.05, tall]], .012, 0x9ab8bd, at, sill + .05, 0, { look: looks.glass, bevel: 0 })
      props.box(width, .01, width * .6, 0x9ab8bd, at, .005, random.pick([-1, 1]) * random.range(.2, .42), { look: looks.glass, ry: random() * 3, bevel: 0 })
    }
    if (building.kind === 'residence') for (const side of [-1, 1]) {
      const hang = random.chance(.25) ? .16 : 0
      props.box(.5, .5, .045, teal, side * (half + .28), .58, thickness / 2 + .04, { rz: side * hang })
      for (let slat = 0; slat < 5; slat++) props.box(.42, .03, .06, 0x4a7c7c, side * (half + .28), .63 + slat * .09, thickness / 2 + .045, { rz: side * hang, bevel: 0 })
    }
    // Au sud, l’enseigne occupe la pièce de gauche : pas de store devant elle.
    if (shopFront && !(building.front > 0 && x === building.x)) awning(stage, random, building.kind === 'cafe' ? [teal, 0x8b8a7c] : [0x7a4238, 0x8b8a7c])
  } else if (choice > .84) {
    // Brèche : le mur descend en escalier, ses briques sont au sol.
    const start = random.range(-.7, -.2)
    run(-1.3, start)
    let at = start
    for (const height of [.92, .7, .46, .38, .56, .82]) {
      const width = random.range(.13, .22)
      run(at, at + width, height, false)
      at += width
    }
    run(at, 1.3)
    for (let brick = 0; brick < 20; brick++) {
      const outside = random.chance(.65) ? 1 : -1
      props.box(.17, .065, .085, random.pick([0x6d4336, 0x7a5040, 0x5f3b31, 0x857a6a]), start + .5 + random.range(-.6, .6), random.chance(.25) ? .06 : 0,
        outside * random.range(.2, .52), { ry: random() * 3, rz: random.chance(.2) ? .5 : 0, bevel: .01 })
    }
  } else {
    run(-1.3, 1.3)
    if (choice < .36) {
      props.cable([[-1, 1.06, .17], [-1, .5, .17], [-1, .06, .18], [-.9, .04, .32]], .035, 0x5c6260, { look: looks.metal })
      for (const y of [.3, .8]) props.box(.12, .03, .06, 0x4a5558, -1, y, .16, { look: looks.metal, bevel: 0 })
    } else if (choice < .5) {
      props.box(.34, .44, .13, 0x4a5558, .7, .34, .19, { look: looks.satin })
      props.box(.28, .38, .02, 0x56636a, .66, .37, .28, { look: looks.satin, ry: -.6 })
      props.cable([[.7, .34, .2], [.68, .12, .24], [.4, .02, .36], [.1, .015, .3]], .018, 0x2e3033)
      props.cable([[.78, .34, .2], [.84, .16, .26], [.95, .02, .4]], .014, 0x5f2f2a)
    } else if (choice < .62) {
      props.box(.56, .4, .28, 0x7d8482, 0, .5, .27, { look: looks.satin, bevel: .03 })
      props.ring(.13, .012, 0x3a4143, -.08, .7, .42, { look: looks.metal })
      props.cylinder(.03, .03, .02, 0x3a4143, -.08, .7, .41, { rx: Math.PI / 2, look: looks.metal })
      for (const side of [-.2, .2]) props.box(.03, .1, .26, 0x4a5558, side, .42, .26, { bevel: 0, look: looks.metal })
    } else if (choice < .74) {
      for (let poster = 0; poster < 3; poster++) props.box(.24, .32, .006, random.pick([0x8f8a7a, 0x6c7f80, 0x7d5a4e]), -.6 + poster * .32, .42 + random.range(-.05, .06), .135, { rz: random.range(-.09, .09), bevel: 0 })
    }
    if (choice > .7 || random.chance(.16)) drawIvy(stage, random, random.range(-.5, .5), random.range(.5, .95), 1.14, thickness / 2 + .03)
  }
}

/** Store rayé fixé au couronnement, affaissé d’un côté : il couvre le trottoir, jamais la rue. */
function awning({ props }: Stage, random: Random, [main, stripe]: number[]) {
  const sag = random.range(-.05, .05)
  const bands = 9
  for (let band = 0; band < bands; band++) {
    const x = (band - (bands - 1) / 2) * .235
    props.box(.236, .022, .5, band % 2 ? stripe : main, x, 1.16 + x * sag, .3, { rx: .42, rz: sag, bevel: 0, look: looks.fabric })
    props.box(.236, .1, .016, band % 2 ? stripe : main, x, .95 + x * sag, .53, { rz: sag, bevel: 0, look: looks.fabric })
  }
  for (const side of [-1, 1]) props.box(.025, .025, .46, 0x3a4143, side * 1.02, .98, .3, { look: looks.metal, bevel: 0, rx: -.12 })
}

const signs: Record<string, [string, number]> = {
  'Café du Square': ['CAFÉ DU SQUARE', 0xffb45e], 'Atelier municipal': ['ATELIER', 0x8fd6d2], 'Épicerie des Forges': ['ÉPICERIE', 0xff9d6b],
  'Garage des Verriers': ['GARAGE', 0x8fd6d2], 'Café du Jardin': ['CAFÉ', 0xffb45e], 'Supérette du Levant': ['SUPÉRETTE', 0x9fe0c4],
  'Dépôt des Quais': ['DÉPÔT', 0x8fd6d2], 'Buvette de la Promenade': ['BUVETTE', 0xffb45e], 'Halle du Marché': ['HALLE', 0xff9d6b],
  'Atelier des Écluses': ['ÉCLUSES', 0x8fd6d2], 'Comptoir des Pêcheurs': ['COMPTOIR', 0x9fe0c4], 'Hangar de la Digue': ['HANGAR', 0x8fd6d2],
}

/** L’enseigne regarde toujours la caméra de départ : sur le mur de rue au sud, sur portique au nord. */
function drawSign(stage: Stage, building: Building) {
  const sign = signs[building.name]
  if (!sign) return
  const { props } = stage
  const [text, tint] = sign
  const width = .34 + text.length * .19
  const phase = .08 + building.name.length % 9 * .1
  const x = building.x * cell
  const south = building.front > 0
  const z = (building.z + building.front * .5) * cell + (south ? .2 : 0)
  const y = south ? .3 : 1.32
  const board = { x, y, z }
  props.at(board, () => {
    props.box(width + .14, .5, .07, 0x23292b, 0, 0, 0, { look: looks.satin })
    props.box(width + .2, .04, .1, 0x4a5558, 0, .49, 0, { look: looks.metal })
    props.box(width + .2, .04, .1, 0x4a5558, 0, -.03, 0, { look: looks.metal })
    if (!south) for (const side of [-1, 1]) props.box(.05, .34, .05, 0x3a4143, side * width * .4, -.2, -.03, { look: looks.metal, bevel: 0 })
  })
  stage.signs.push({ text, x, y: y + .25, z: z + .045, width, height: .46, tint, phase })
  stage.lights.push({ x, y: 1.1, z: z + .7, color: tint, power: 8, phase })
  if (south) stage.glows.pool(x, .13, z + .35, 1.8, tint, .55, phase)
  else stage.glows.pool(x, .085, z + .95, 1.6, tint, .36, phase)
}

/** Bâtiments sans toit, coupés à hauteur de taille ; un mur mitoyen n’est dessiné qu’une fois. */
export function drawBuildings(stage: Stage) {
  const segments = new Map<string, Segment>()
  function claim(segment: Segment) {
    const key = `${segment.x}:${segment.z}`
    const known = segments.get(key)
    if (!known || segment.door || (segment.front && !known.door)) segments.set(key, segment)
  }
  const corners = new Map<string, Building>()
  for (const building of district.buildings as Building[]) {
    for (let room = 0; room < 3; room++) {
      const x = building.x + room
      for (const side of [-1, 1]) {
        const front = side === building.front
        claim({ x, z: building.z + side * .5, turn: side > 0 ? 0 : Math.PI, building, front, door: front && room === 1 })
      }
    }
    claim({ x: building.x - .5, z: building.z, turn: -Math.PI / 2, building, front: false, door: false })
    claim({ x: building.x + 2.5, z: building.z, turn: Math.PI / 2, building, front: false, door: false })
    for (const x of [building.x - .5, building.x + 2.5]) for (const side of [-.5, .5]) corners.set(`${x}:${building.z + side}`, building)
  }

  for (const [key, segment] of segments) {
    const place = { x: segment.x * cell, y: .06, z: segment.z * cell, ry: segment.turn }
    const random = createRandom('mur ' + key)
    stage.walls.at(place, () => stage.props.at(place, () => stage.leaves.at(place, () => drawSegment(stage, random, segment))))
    const across = Math.abs(Math.sin(segment.turn)) > .5
    stage.footprints.push({ x: segment.x, z: segment.z, width: across ? .16 : 1.05, depth: across ? 1.05 : .16, strength: .85 })
  }
  for (const [key, building] of corners) {
    const [x, z] = key.split(':').map(Number)
    const tint = facades[building.kind][building.name.length % facades[building.kind].length]
    stage.walls.box(.37, 1.2, .37, tint, x * cell, .06, z * cell, { look: plaster(.12), bevel: .03 })
    stage.walls.box(.45, .09, .45, capColor, x * cell, 1.25, z * cell, { look: plaster(0), bevel: .03 })
  }

  for (const building of district.buildings as Building[]) {
    const random = createRandom(building.name)
    const tint = facades[building.kind][building.name.length % facades[building.kind].length]
    for (const side of [-1, 1] as const) {
      const x = (building.x + 1 + side * .5) * cell
      const z = (building.z - building.front * .27) * cell
      stage.walls.box(.17, 1, .43 * cell, tint, x, .06, z, { look: plaster(.3), bevel: 0 })
      stage.walls.box(.23, .06, .43 * cell + .05, capColor, x, 1.06, z, { look: plaster(0), bevel: .02 })
      stage.footprints.push({ x: x / cell, z: z / cell, width: .12, depth: .45, strength: .8 })
      stage.props.at({ x: (building.x + 1 + side) * cell, y: .065, z: building.z * cell }, () =>
        furnish(stage, random, building, side, building.name === 'Atelier municipal'))
      stage.footprints.push({ x: building.x + 1 + side, z: building.z - .36, width: .84, depth: .2, strength: .6 })
    }
    stage.props.at({ x: (building.x + 1) * cell, y: .065, z: building.z * cell }, () => furnishHall(stage.props, random, building))
    drawSign(stage, building)
  }
}
