import { looks, type Assembly } from '../scenery/shapes'
import type { Random } from '../scenery/random'
import { theme } from '../scenery/theme'
import { setDown, type Stage } from '../scenery/stage'
import { drawIvy } from './vegetation'
import { tyre } from './furniture'

const dark = 0x202427
const glass = 0x35474e
const chrome = 0x868c8c

type Point = [number, number]

/** Passage de roue découpé dans le bas d’une caisse. */
function arch(x: number, radius: number): Point[] {
  return Array.from({ length: 9 }, (_, step) => {
    const angle = step / 8 * Math.PI
    return [x + Math.cos(angle) * radius, .27 + Math.sin(angle) * radius] as Point
  })
}

export function wheel(k: Assembly, x: number, z: number, state: 'pleine' | 'à plat' | 'absente', steer = 0) {
  const side = Math.sign(z)
  if (state === 'absente') {
    k.cylinder(.13, .13, .05, 0x5b4238, x, .3, z - side * .06, { rx: Math.PI / 2, sides: 14, look: looks.rust })
    k.cylinder(.05, .05, .05, chrome, x, .3, z, { rx: Math.PI / 2, sides: 8, look: looks.metal })
    return
  }
  const flat = state === 'à plat'
  k.at({ x, y: flat ? .255 : .31, z, ry: steer + (side < 0 ? Math.PI : 0), rx: Math.PI / 2 }, () => {
    k.lathe('pneu-large', [[.18, -.1], [.27, -.115], [.305, -.09], [.312, 0], [.305, .09], [.27, .115], [.18, .1]], 0x232325, 0, 0, 0, { look: looks.rubber, sides: 24 })
    k.lathe('jante-large', [[0, .075], [.045, .08], [.06, .055], [.11, .045], [.165, .1], [.19, .1], [.19, -.1]], chrome, 0, 0, 0, { look: looks.metal, sides: 20 })
    for (let spoke = 0; spoke < 5; spoke++) {
      const angle = spoke * 1.257
      k.box(.05, .05, .12, 0x6f7575, Math.cos(angle) * .105, .035, Math.sin(angle) * .105, { ry: -angle + Math.PI / 2, look: looks.metal, bevel: .01 })
      k.cylinder(.01, .01, .02, dark, Math.cos(angle + .6) * .05, .08, Math.sin(angle + .6) * .05, { sides: 6 })
    }
    for (let block = 0; block < 14; block++) {
      const angle = block / 14 * Math.PI * 2
      k.box(.02, .19, .035, 0x1b1b1d, Math.cos(angle) * .308, -.095, Math.sin(angle) * .308, { ry: -angle, bevel: 0, look: looks.rubber })
    }
  })
  if (flat) k.box(.42, .07, .22, 0x232325, x, 0, z, { bevel: .03, look: looks.rubber })
}

type Damage = { wheels: ('pleine' | 'à plat' | 'absente')[]; hood?: boolean; door?: boolean; burnt?: boolean }

/** Berline ou citadine : caisse d’un seul tenant, habitacle vitré, 4,1 unités de long. */
function car(k: Assembly, random: Random, tint: number, damage: Damage) {
  const body = damage.burnt ? 0x4a3f39 : tint
  const skin = damage.burnt ? looks.rust : looks.carpaint
  const shade = damage.burnt ? 0x2f2926 : 0x2b3032
  const low: Point[] = [[1.98, .3], [2.03, .42], [2, .62], [1.86, .74], [.98, .86], [-1.3, .88], [-1.92, .82], [-2.02, .66], [-2.02, .36], [-1.95, .26],
    ...arch(-1.26, .36).reverse(), ...arch(1.24, .36).reverse()]
  k.slab('caisse', low, 1.62, body, 0, 0, 0, { look: skin, bevel: .07 })
  k.box(3.3, .2, 1.3, shade, 0, .16, 0, { look: looks.matte })
  // Habitacle : vitrage sombre pris entre les montants et le toit.
  k.slab('vitres', [[.86, .84], [.24, 1.3], [-.9, 1.32], [-1.5, .86]], 1.36, damage.burnt ? 0x171513 : glass, 0, 0, 0, { look: damage.burnt ? looks.matte : looks.glass, bevel: .06 })
  k.slab('toit', [[.3, 1.27], [.2, 1.36], [-.88, 1.38], [-1.02, 1.29]], 1.34, body, 0, 0, 0, { look: skin, bevel: .04 })
  for (const side of [-1, 1]) {
    const z = side * .675
    k.box(.075, .62, .05, body, .92, .83, z, { rz: .93, rx: side * -.03, look: skin })
    k.box(.07, .5, .05, body, -.3, .84, z, { rz: .04, look: skin })
    k.box(.12, .66, .05, body, -1.47, .83, z, { rz: -.88, look: skin })
    k.box(3.1, .035, .03, shade, -.05, .56, side * .81, { bevel: .01 })
    k.box(1.9, .08, .06, shade, 0, .22, side * .78)
    for (const x of [.32, -.86]) {
      k.box(.2, .035, .03, chrome, x, .7, side * .815, { look: looks.metal, bevel: .01 })
      k.box(.012, .5, .02, shade, x + .28, .3, side * .806, { bevel: 0 })
    }
    k.box(.12, .1, .18, body, .72, .88, side * .84, { look: skin })
    k.box(.07, .13, .3, 0xa9aba0, 1.965, .54, side * .56, { look: looks.glass, bevel: .03, ry: side * -.22 })
    k.box(.05, .15, .3, 0x6d2f2a, -2, .6, side * .58, { look: looks.glass, bevel: .02 })
  }
  k.box(.09, .16, 1.62, shade, 2, .28, 0, { bevel: .03 })
  k.box(.09, .16, 1.62, shade, -2.02, .3, 0, { bevel: .03 })
  k.box(.04, .12, .7, 0x16191b, 2.01, .5, 0, { bevel: .01 })
  for (const y of [.525, .565]) k.box(.05, .012, .68, chrome, 2.012, y, 0, { look: looks.metal, bevel: 0 })
  k.box(.02, .1, .4, 0x8d8b7e, 2.055, .34, .1, { rz: random.range(-.1, .1), bevel: 0 })
  if (damage.hood) {
    k.box(.9, .035, 1.36, body, .92, .88, 0, { rz: .85, look: skin })
    k.box(.7, .06, 1.1, 0x1a1c1d, 1.4, .76, 0)
    k.box(.36, .14, .5, 0x4a4d4d, 1.4, .8, 0, { look: looks.metal })
    k.cylinder(.09, .09, .1, 0x5d3a32, 1.2, .82, .34, { sides: 10 })
  } else {
    k.box(.75, .012, .05, shade, 1.42, .82, .42, { rz: -.13, bevel: 0 })
    k.box(.75, .012, .05, shade, 1.42, .82, -.42, { rz: -.13, bevel: 0 })
  }
  if (damage.door) k.at({ x: .62, y: .28, z: .82, ry: -1.02 }, () => {
    k.box(1.02, .56, .07, body, -.51, 0, 0, { look: skin })
    k.box(.06, .42, .05, body, -.98, .54, 0, { rz: -.05, look: skin })
    k.box(.9, .04, .05, body, -.5, .95, 0, { look: skin, rz: -.05 })
    k.box(.8, .32, .03, shade, -.5, .1, -.04)
  })
  const spots: Point[] = [[1.24, .74], [1.24, -.74], [-1.26, .74], [-1.26, -.74]]
  spots.forEach(([x, z], index) => wheel(k, x, z, damage.wheels[index], index < 2 ? .22 : 0))
}

/** Fourgon de livraison autonome : pas de cabine, un bandeau de capteurs éteint, la porte arrière béante. */
function deliveryVan(k: Assembly, damage: Damage) {
  const body = 0x66756c
  k.slab('fourgon', [[1.86, .3], [2.02, .62], [1.94, 1.36], [1.72, 1.72], [-1.98, 1.76], [-2.04, 1.68], [-2.04, .3], ...arch(-1.32, .37).reverse(), ...arch(1.24, .37).reverse()],
    1.72, body, 0, 0, 0, { look: looks.carpaint, bevel: .08 })
  k.box(3.6, .16, 1.4, dark, 0, .2, 0)
  k.box(.05, .2, 1.5, 0x101416, 1.97, 1.2, 0, { look: looks.glass, rz: .16 })
  k.box(.05, .06, 1.1, 0x23383c, 2.03, .78, 0, { look: looks.glass })
  for (const side of [-1, 1]) {
    k.box(2.9, .11, .03, 0x3f5f5f, -.2, 1.02, side * .865, { bevel: .01 })
    k.box(2.2, .66, .02, 0x5b6a62, -.4, 1.1, side * .862, { bevel: .01 })
    k.box(3.4, .07, .05, dark, 0, .36, side * .86)
    k.box(.05, .5, .05, chrome, 1.05, .5, side * .87, { look: looks.metal })
    k.box(.06, .16, .26, 0x8d9a98, 2, .5, side * .6, { look: looks.glass })
  }
  for (const z of [-.42, .42]) k.cylinder(.09, .11, .1, dark, 1.3, 1.73, z, { sides: 14, look: looks.metal })
  k.box(1.5, .05, .9, 0x4d5a55, -.7, 1.75, 0, { look: looks.metal })
  for (let rib = 0; rib < 5; rib++) k.box(.05, .03, .86, 0x3f4a47, -1.26 + rib * .28, 1.8, 0, { look: looks.metal, bevel: 0 })
  k.box(.03, 1.16, 1.42, 0x15191a, -2.05, .46, 0)
  k.at({ x: -2.05, y: .44, z: .74, ry: -.75 }, () => k.box(.06, 1.2, .72, body, 0, 0, .38, { look: looks.carpaint }))
  k.at({ x: -2.05, y: .44, z: -.74, ry: .5 }, () => k.box(.06, 1.2, .72, body, 0, 0, -.38, { look: looks.carpaint }))
  for (const [x, z, size] of [[-2.5, .3, .36], [-2.75, -.35, .28], [-2.42, -.2, .3]]) k.box(size, size * .7, size * .8, 0x6b553b, x, 0, z, { ry: x * 3, bevel: .012 })
  const spots: Point[] = [[1.24, .78], [1.24, -.78], [-1.32, .78], [-1.32, -.78]]
  spots.forEach(([x, z], index) => wheel(k, x, z, damage.wheels[index]))
}

export type VehicleKind = 'berline' | 'épave' | 'brûlée' | 'fourgon'

/** Longueur selon l’axe x local ; `turn` tourne autour de la verticale. Coordonnées en cases. */
export function drawVehicle(stage: Stage, random: Random, kind: VehicleKind, x: number, z: number, turn: number, tint = 0x5d8583) {
  const k = stage.props
  const lean = kind === 'berline' ? .012 : random.range(-.035, .035)
  setDown(stage, x, z, turn, [4.1, 1.75], () => {
    if (kind === 'fourgon') deliveryVan(k, { wheels: ['pleine', 'à plat', 'pleine', 'pleine'] })
    else if (kind === 'berline') car(k, random, tint, { wheels: ['pleine', 'pleine', 'à plat', 'pleine'], door: true })
    else if (kind === 'épave') {
      car(k, random, tint, { wheels: ['absente', 'pleine', 'pleine', 'absente'], hood: true })
      tyre(k, 1.5, 0, 1.24, true, .4, true)
      if (theme().paved) drawIvy(stage, random, -.6, .8, .85, .82)
    } else car(k, random, tint, { wheels: ['à plat', 'à plat', 'absente', 'à plat'], hood: true, burnt: true })
    for (let shard = 0; shard < 12; shard++) {
      k.box(.07, .008, .05, 0x8fb0b4, random.range(-1.4, 1.9), .004, random.pick([-1, 1]) * random.range(.9, 1.2), { ry: random() * 3, look: looks.glass, bevel: 0 })
    }
  }, { rx: lean }, .92)
  if (kind === 'brûlée') stage.scorches.push({ x, z, size: 1 })
}
