import { glow, looks, type Assembly } from '../scenery/shapes'
import type { Random } from '../scenery/random'
import { cell, setDown, type Stage } from '../scenery/stage'
import { robotArm, suitcase, tyre, } from './furniture'

const iron = 0x3a4346
const teal = 0x3f6f70
const wood = 0x6e4f35
const technical = 0x4a5558
const cable = 0x2e3033
const lampColor = 0xffb765

/** Décalage d’un point du repère local d’un objet vers les cases du plateau. */
function offset(x: number, z: number, turn: number, dx: number, dz: number) {
  return { x: x * cell + dx * Math.cos(turn) + dz * Math.sin(turn), z: z * cell - dx * Math.sin(turn) + dz * Math.cos(turn) }
}

/** Lampadaire de fonte : la crosse avance vers la chaussée (axe x local). */
export function drawLamp(stage: Stage, random: Random, x: number, z: number, turn: number, lit: boolean, camera = false) {
  const k = stage.props
  const phase = random.chance(.4) ? random.range(.1, .95) : 0
  setDown(stage, x, z, turn, [.3, .3], () => {
    k.cylinder(.1, .15, .22, iron, 0, 0, 0, { sides: 10, look: looks.satin })
    k.cylinder(.055, .08, .5, iron, 0, .2, 0, { sides: 10, look: looks.satin })
    k.cylinder(.036, .05, 2.2, iron, 0, .68, 0, { sides: 8, look: looks.satin })
    for (const y of [.68, 1.6]) k.cylinder(.066, .066, .05, iron, 0, y, 0, { sides: 10, look: looks.metal })
    k.cable([[0, 2.8, 0], [.03, 3.06, 0], [.2, 3.2, 0], [.44, 3.18, 0]], .028, iron, { look: looks.satin })
    k.cable([[0, 2.72, 0], [.16, 2.82, 0], [.22, 2.98, 0], [.14, 3.08, 0]], .014, iron, { look: looks.satin })
    k.cylinder(.05, .2, .13, iron, .46, 3.08, 0, { sides: 12, look: looks.satin })
    k.cylinder(.13, .09, .1, lit ? lampColor : 0x8b9490, .46, 2.98, 0, { sides: 12, look: lit ? glow(.85, phase) : looks.glass })
    if (camera) {
      k.box(.05, .05, .2, iron, 0, 2.2, .1, { look: looks.metal })
      k.box(.13, .11, .24, 0x59656a, 0, 2.16, .26, { rx: .35, look: looks.satin })
      k.cylinder(.04, .04, .03, 0x0e1113, 0, 2.17, .39, { rx: Math.PI / 2 + .35, sides: 10, look: looks.glass })
    }
  })
  if (!lit) return
  const head = offset(x, z, turn, .46, 0)
  stage.glows.pool(head.x, .125, head.z, 2.7, lampColor, .8, phase)
  stage.glows.cone(head.x, 2.98, head.z, .1, 1.05, 2.85, lampColor, .26, phase)
  stage.lights.push({ x: head.x, y: 2.6, z: head.z, color: lampColor, power: 13, phase })
}

/** Feu tricolore : un seul œil encore vivant, qui clignote. */
export function drawTrafficLight(stage: Stage, random: Random, x: number, z: number, turn: number) {
  const k = stage.props
  const phase = random.range(.2, .9)
  setDown(stage, x, z, turn, [.24, .24], () => {
    k.cylinder(.05, .09, .16, iron, 0, 0, 0, { sides: 8, look: looks.satin })
    k.cylinder(.036, .036, 1.9, iron, 0, .1, 0, { sides: 8, look: looks.satin })
    k.at({ y: 1.75, rz: random.range(-.06, .06) }, () => {
      k.box(.2, .56, .16, 0x23292b, 0, 0, .06, { look: looks.satin, bevel: .04 })
      for (const [index, tint] of [0x3a5f4c, 0xe0a050, 0x5a2a27].entries()) {
        k.cylinder(.06, .06, .02, tint, 0, .1 + index * .17, .145, { rx: Math.PI / 2, sides: 12, look: index === 1 ? glow(.6, phase) : looks.glass })
        k.box(.14, .015, .08, 0x1b2022, 0, .17 + index * .17, .17, { bevel: 0 })
      }
    })
  })
}

export function drawBench(stage: Stage, x: number, z: number, turn: number) {
  const k = stage.props
  setDown(stage, x, z, turn, [1.5, .45], () => {
    for (const side of [-.58, .58]) {
      k.box(.06, .36, .06, iron, side, 0, .15, { look: looks.metal })
      k.box(.06, .74, .06, iron, side, 0, -.15, { rx: -.12, look: looks.metal })
      k.box(.06, .05, .42, iron, side, .33, 0, { look: looks.metal })
    }
    for (let slat = 0; slat < 4; slat++) k.box(1.5, .035, .085, slat === 2 ? 0x5c412c : wood, 0, .37, -.13 + slat * .1)
    for (let slat = 0; slat < 3; slat++) k.box(1.5, .085, .03, wood, 0, .47 + slat * .11, -.185 - slat * .014, { rx: -.12 })
  })
}

export function drawBin(stage: Stage, x: number, z: number, fallen = false, turn = 0) {
  const k = stage.props
  setDown(stage, x, z, turn, fallen ? [.7, .36] : [.36, .36], () => {
    k.at(fallen ? { y: .17, rz: -Math.PI / 2, x: -.3 } : {}, () => {
      k.cylinder(.17, .14, .52, teal, 0, .02, 0, { sides: 12, look: looks.satin })
      for (let bar = 0; bar < 12; bar++) k.box(.025, .5, .02, 0x34595a, Math.cos(bar * .5236) * .168, .03, Math.sin(bar * .5236) * .168, { ry: -bar * .5236 + Math.PI / 2, bevel: 0 })
      k.cylinder(.19, .19, .04, iron, 0, .52, 0, { sides: 14, look: looks.metal })
      k.cylinder(.14, .14, .02, 0x15181a, 0, .55, 0, { sides: 12 })
    })
    if (fallen) for (const [dx, dz, tint] of [[.42, .06, 0x5f6b62], [.52, -.12, 0x7a5a46], [.62, .1, 0x6b6656]]) k.box(.1, .07, .08, tint, dx, 0, dz, { ry: dx * 9, bevel: .02 })
  })
}

/** Conteneur à roulettes, 1,2 × 0,6. */
export function drawContainer(stage: Stage, x: number, z: number, turn: number, tint = 0x4c6152, open = false) {
  const k = stage.props
  setDown(stage, x, z, turn, [1.25, .62], () => {
    k.slab('conteneur', [[-.55, .12], [.55, .12], [.62, .82], [-.62, .82]], .56, tint, 0, 0, 0, { look: looks.satin, bevel: .04 })
    for (let rib = 0; rib < 5; rib++) k.box(.035, .6, .03, tint, -.44 + rib * .22, .17, .28, { rz: (rib - 2) * -.045, look: looks.satin, bevel: .01 })
    k.box(1.3, .05, .64, 0x3b4b40, 0, .81, 0, { look: looks.satin })
    if (open) k.box(1.28, .05, .6, 0x3b4b40, 0, .84, -.31, { rx: -1.25, look: looks.satin })
    else k.box(1.28, .07, .62, 0x3b4b40, 0, .85, 0, { look: looks.satin, rx: .05 })
    for (const wx of [-.45, .45]) for (const wz of [-.2, .2]) k.cylinder(.07, .07, .05, 0x1c1e20, wx, .07, wz - .025, { rx: Math.PI / 2, sides: 12, look: looks.rubber })
    k.box(.42, .28, .34, 0x34383a, -.86, 0, .1, { bevel: .1, ry: .4 })
    k.box(.34, .22, .3, 0x3c4144, -.8, 0, -.24, { bevel: .09, ry: -.3 })
  })
}

/** Abribus vitré, une paroi éclatée. Profondeur 0,55 : il tient sur le trottoir et la haie. */
export function drawShelter(stage: Stage, x: number, z: number, turn: number) {
  const k = stage.props
  setDown(stage, x, z, turn, [2.3, .6], () => {
    for (const px of [-1.1, 0, 1.1]) k.box(.07, 1.95, .07, iron, px, 0, -.22, { look: looks.metal })
    for (const px of [-1.1, 1.1]) k.box(.05, 1.95, .05, iron, px, 0, .16, { look: looks.metal })
    k.box(2.4, .07, .56, teal, 0, 1.94, -.03, { look: looks.satin })
    k.box(2.3, .04, .46, 0x55736f, 0, 2, -.03, { look: looks.satin })
    k.box(1, 1.5, .02, 0x6f9297, -.55, .3, -.22, { look: looks.glass, bevel: 0 })
    k.box(.98, .5, .02, 0x6f9297, .55, .3, -.22, { look: looks.glass, bevel: 0 })
    k.box(.02, 1.5, .3, 0x5d7074, -1.1, .3, -.03, { look: looks.glass, bevel: 0 })
    k.box(1.7, .05, .24, wood, 0, .42, -.08)
    for (const px of [-.7, .7]) k.box(.05, .42, .2, iron, px, 0, -.08, { look: looks.metal, bevel: 0 })
    k.box(.44, .62, .05, 0x20272a, .68, 1.02, -.19, { look: looks.satin })
    k.box(.38, .54, .02, 0x7b8f8c, .68, 1.06, -.15, { look: glow(.05, .61) })
    suitcase(k, -1.28, .12, 1.4, 0x5a3f34, false)
  })
}

/** Borne de recharge de rue, éteinte, câble au sol. */
export function drawCharger(stage: Stage, x: number, z: number, turn: number, awake = false) {
  const k = stage.props
  setDown(stage, x, z, turn, [.42, .34], () => {
    k.box(.42, .06, .32, 0x5b6466, 0, 0, 0, { look: looks.metal })
    k.box(.34, 1.02, .24, technical, 0, .05, 0, { look: looks.satin, bevel: .05 })
    k.box(.26, .24, .02, 0x11171a, 0, .74, .12, { look: looks.glass, rx: -.08 })
    k.box(.24, .02, .02, awake ? 0x7cc7c9 : 0x20282a, 0, .66, .13, { look: awake ? glow(.35, .43) : looks.glass, bevel: 0 })
    k.box(.12, .16, .07, 0x2a3032, .1, .42, .14, { look: looks.satin })
    k.cable([[.1, .42, .17], [.16, .16, .26], [.3, .02, .32], [.56, .015, .2], [.72, .015, .3]], .02, cable)
    k.box(.12, .06, .06, 0x2a3032, .78, 0, .33, { ry: -.5, look: looks.metal })
  })
}

/** Armoire technique forcée de l’intérieur. */
export function drawCabinet(stage: Stage, x: number, z: number, turn: number) {
  const k = stage.props
  setDown(stage, x, z, turn, [.85, .4], () => {
    k.box(.84, .08, .4, 0x6d675d, 0, 0, 0)
    k.box(.8, 1.1, .34, 0x5e6b68, 0, .08, 0, { look: looks.satin, bevel: .03 })
    k.box(.84, .05, .4, 0x4a5558, 0, 1.17, 0, { look: looks.satin })
    k.box(.36, .96, .02, 0x14181a, -.19, .14, .165, { bevel: 0 })
    for (let row = 0; row < 4; row++) k.box(.28, .05, .03, row % 2 ? 0x5d7a68 : 0x6d7775, -.19, .26 + row * .2, .17, { look: looks.metal, bevel: .005 })
    k.at({ x: -.38, y: .12, z: .17, ry: -1.9 }, () => k.box(.38, 1, .03, 0x67746f, .19, 0, 0, { look: looks.satin, rx: .06 }))
    k.box(.36, .98, .02, 0x67746f, .2, .13, .175, { look: looks.satin })
    for (const [dx, tint] of [[-.28, 0x7a3a30], [-.18, cable], [-.1, 0x3d5f6d]] as const) k.cable([[dx, .5, .18], [dx - .02, .3, .3], [dx + .06, .05, .36], [dx + .2, .015, .46]], .013, tint)
  })
}

/** Écran public noir sur pied. */
export function drawScreen(stage: Stage, random: Random, x: number, z: number, turn: number) {
  const k = stage.props
  const phase = random.range(.1, .9)
  setDown(stage, x, z, turn, [.9, .24], () => {
    k.box(.7, .06, .24, technical, 0, 0, 0, { look: looks.metal })
    k.box(.12, .7, .1, technical, 0, .05, 0, { look: looks.satin })
    k.box(.9, 1.42, .12, 0x2b3234, 0, .72, 0, { look: looks.satin, bevel: .03 })
    k.box(.78, 1.24, .02, 0x0e1315, 0, .81, .06, { look: looks.glass, bevel: 0 })
    for (let line = 0; line < 5; line++) k.box(random.range(.2, .6), .02, .01, 0x79aeb4, random.range(-.06, .06), 1 + line * .19, .075, { look: glow(.14, phase), bevel: 0 })
  })
}

export function drawTyres(stage: Stage, random: Random, x: number, z: number, height: number) {
  setDown(stage, x, z, 0, [.62, .62], () => {
    for (let level = 0; level < height; level++) tyre(stage.props, random.range(-.04, .04), level * .2, random.range(-.04, .04), true, random() * 3, level === height - 1 && random.chance(.4))
  })
}

export function drawLooseWheel(stage: Stage, random: Random, x: number, z: number, standing = false) {
  setDown(stage, x, z, random() * 6, standing ? [.6, .25] : [.6, .6], () =>
    tyre(stage.props, 0, 0, 0, !standing, 0, true))
}

export function drawLuggage(stage: Stage, random: Random, x: number, z: number, open = random.chance(.5)) {
  setDown(stage, x, z, random() * 6, [.55, .4], () =>
    suitcase(stage.props, 0, 0, 0, random.pick([0x5a3f34, 0x46606b, 0x4c5a46, 0x6d3f38]), open))
}

export function drawBicycle(stage: Stage, x: number, z: number, turn: number) {
  const k = stage.props
  setDown(stage, x, z, turn, [1.5, .55], () => k.at({ y: .06, rx: -1.32 }, () => {
    for (const px of [-.5, .5]) {
      k.ring(.29, .018, 0x222426, px, .3, 0, { sides: 26, look: looks.rubber })
      k.ring(.265, .008, 0x888d8c, px, .3, 0, { sides: 24, look: looks.metal })
      for (let spoke = 0; spoke < 5; spoke++) k.box(.52, .006, .006, 0x888d8c, px, .3, 0, { rz: spoke * .628, bevel: 0, look: looks.metal })
    }
    const frame = 0x4f7a78
    for (const points of [[[-.5, .3, 0], [-.2, .62, 0]], [[-.5, .3, 0], [-.05, .27, 0]], [[-.05, .27, 0], [-.22, .7, 0]], [[-.05, .27, 0], [.36, .62, 0]], [[-.2, .62, 0], [.34, .68, 0]], [[.5, .3, 0], [.32, .8, 0]]] as [number, number, number][][]) k.cable(points, .017, frame, { look: looks.satin })
    k.cable([[.32, .8, 0], [.36, .84, .14], [.28, .84, .24]], .012, 0x2a2d2f)
    k.cable([[.32, .8, 0], [.36, .84, -.14], [.28, .84, -.24]], .012, 0x2a2d2f)
    k.box(.22, .05, .1, 0x3a2f28, -.23, .7, 0)
    k.cylinder(.06, .06, .02, 0x888d8c, -.05, .27, .02, { rx: Math.PI / 2, look: looks.metal })
  }))
}

/** Drone de livraison écrasé. */
export function drawDrone(stage: Stage, random: Random, x: number, z: number) {
  const k = stage.props
  setDown(stage, x, z, random() * 6, [.75, .75], () => k.at({ y: .02, rx: .16, rz: -.12 }, () => {
    k.box(.34, .13, .24, 0x6c706d, 0, .03, 0, { look: looks.satin, bevel: .05 })
    k.box(.2, .06, .05, 0x101416, 0, .06, .13, { look: looks.glass })
    for (const [dx, dz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      k.box(.3, .025, .035, 0x3c4346, dx * .22, .09, dz * .17, { ry: -dx * dz * .66, look: looks.satin })
      k.cylinder(.035, .035, .06, 0x2c3133, dx * .33, .08, dz * .26, { sides: 8, look: looks.metal })
      if (dx + dz !== 2) k.box(.36, .006, .03, 0x25292b, dx * .33, .145, dz * .26, { ry: random() * 3, bevel: 0 })
    }
    k.ring(.13, .01, 0x4a5053, -.33, .12, -.26, { rx: Math.PI / 2, look: looks.satin })
  }))
}

/** Morceaux de robots : toujours couchés, gris terne, sans une lueur. */
export function drawRobotScrap(stage: Stage, random: Random, x: number, z: number) {
  const k = stage.props
  setDown(stage, x, z, random() * 6, [.7, .5], () => {
    const shell = 0x757772
    robotArm(k, .1, .07, .12, random.range(-.4, .4))
    if (random.chance(.5)) {
      k.slab('plastron', [[-.2, 0], [.2, 0], [.26, .2], [.14, .36], [-.14, .36], [-.26, .2]], .09, shell, -.12, .05, -.02, { rx: -1.45, look: looks.armor })
      k.cylinder(.05, .05, .02, 0x15191a, -.12, .13, -.18, { sides: 10, look: looks.glass })
    } else {
      k.ball(.13, shell, -.18, .1, -.12, { sides: 2, look: looks.armor })
      k.box(.17, .045, .03, 0x0f1314, -.12, .1, -.01, { look: looks.glass, ry: .4 })
    }
    for (let bolt = 0; bolt < 5; bolt++) k.cylinder(.018, .018, .02, 0x4b5153, random.range(-.4, .4), 0, random.range(-.32, .32), { sides: 6, look: looks.metal })
    k.cable([[-.1, .05, -.1], [.05, .02, -.24], [.26, .012, -.2], [.36, .012, -.3]], .012, cable)
  }, {}, .5)
}

/** Câble arraché qui court au ras du trottoir. Points en cases. */
export function drawCable(k: Assembly, random: Random, x: number, z: number, length: number, alongX: boolean, y = .115) {
  const points: [number, number, number][] = []
  for (let step = 0; step <= 6; step++) {
    const along = (step / 6 - .5) * length
    const drift = random.range(-.045, .045)
    points.push([(x + (alongX ? along : drift)) * cell, y, (z + (alongX ? drift : along)) * cell])
  }
  k.cable(points, .02, cable)
  const [endX, , endZ] = points[6]
  for (const spread of [-.05, 0, .05]) k.cable([[endX, y, endZ], [endX + .07, y + .03, endZ + spread], [endX + .13, y, endZ + spread * 2.4]], .006, 0x8a5a3c, { look: looks.metal })
}

/** Plots de chantier renversés et barrière : jalons bas des abords. */
export function drawCone(stage: Stage, x: number, z: number, fallen = false, turn = 0) {
  const k = stage.props
  setDown(stage, x, z, turn, [.28, .28], () => k.at(fallen ? { rz: -1.42, y: .12 } : {}, () => {
    k.box(.27, .03, .27, 0x5d3a30, 0, 0, 0)
    k.cylinder(.02, .1, .4, 0x8d4a38, 0, .02, 0, { sides: 12 })
    k.cylinder(.05, .068, .09, 0xa09c90, 0, .2, 0, { sides: 12 })
  }))
}

export function drawConcreteBlock(stage: Stage, x: number, z: number, turn: number, length = 1.6) {
  setDown(stage, x, z, turn, [length, .5], () => {
    const k = stage.props
    k.at({ ry: Math.PI / 2 }, () => k.slab('glissière', [[-.27, 0], [.27, 0], [.27, .14], [.13, .34], [.09, .74], [-.09, .74], [-.13, .34], [-.27, .14]], length, 0x827d73, 0, 0, 0, { bevel: .025 }))
    for (const side of [-1, 1]) for (let band = 0; band < 3; band++) k.box(.16, .11, .012, 0x7d4438, (band - 1) * length * .3, .52, side * .112, { rx: side * -.1, bevel: 0 })
  })
}

/** Étal de marché sous une toile passée. */
export function drawStall(stage: Stage, random: Random, x: number, z: number, turn: number, tint = teal) {
  const k = stage.props
  setDown(stage, x, z, turn, [1.9, .8], () => {
    for (const px of [-.9, .9]) for (const pz of [-.32, .32]) k.box(.06, pz < 0 ? 1.75 : 1.5, .06, wood, px, 0, pz)
    k.box(1.86, .06, .7, wood, 0, .56, 0)
    k.box(1.86, .3, .04, 0x5c412c, 0, .27, .33)
    for (let band = 0; band < 8; band++) k.box(.246, .025, .92, band % 2 ? 0x85846f : tint, -.86 + band * .246, 1.62 + Math.sin(band * .9) * .03, .02, { rx: .27, bevel: 0, look: looks.fabric })
    for (let band = 0; band < 8; band++) k.box(.246, .13, .02, band % 2 ? 0x85846f : tint, -.86 + band * .246, 1.38 + Math.sin(band * .9) * .03, .47, { bevel: 0, look: looks.fabric })
    for (let box = 0; box < 4; box++) {
      k.box(.38, .13, .42, 0x7a5e41, -.68 + box * .45, .62, .02, { ry: random.range(-.1, .1), bevel: .01 })
      const fruit = random.pick([0x5c6b3b, 0x74463a, 0x6e5a34, 0x4b5c45])
      for (let piece = 0; piece < 8; piece++) k.ball(.06, fruit, -.8 + box * .45 + piece % 4 * .085, .76, -.06 + Math.floor(piece / 4) * .13)
    }
  })
}

/** Fontaine de la place : bassin, vasque et eau croupie. */
export function drawFountain(stage: Stage, x: number, z: number) {
  const k = stage.props
  stage.footprints.push({ x, z, width: .9, depth: .9, strength: .9, round: true })
  k.at({ x: x * cell, y: .065, z: z * cell }, () => {
    const stone = 0x8f8674
    k.lathe('bassin', [[0, 0], [1.12, 0], [1.14, .1], [1.04, .15], [1.02, .42], [1.12, .47], [1.12, .55], [.94, .55], [.92, .3], [0, .3]], stone, 0, 0, 0, { sides: 32 })
    k.cylinder(.92, .92, .01, 0x2f4a48, 0, .4, 0, { sides: 32, look: [.04, .1, 0, 0] })
    k.lathe('vasque', [[0, .3], [.2, .3], [.13, .5], [.1, .85], [.16, .95], [.5, 1.08], [.54, 1.16], [.46, 1.16], [.1, 1.08], [.07, 1.4], [.13, 1.48], [.08, 1.62], [0, 1.66]], stone, 0, 0, 0, { sides: 24 })
    for (let lily = 0; lily < 7; lily++) k.cylinder(.08, .08, .008, 0x5f6b3a, Math.cos(lily * 2.1) * (.4 + lily * .06), .412, Math.sin(lily * 2.1) * (.4 + lily * .06), { sides: 8 })
  })
}
