import type { Building } from '../../board/types'
import { glow, looks, type Assembly } from '../scenery/shapes'
import type { Random } from '../scenery/random'
import type { Stage } from '../scenery/stage'

const wood = 0x6e4f35
const darkWood = 0x4d3828
const teal = 0x3f6f70
const steel = 0x6f7a7c
const technical = 0x4a5558

/** Les meubles longent le mur nord, à moins de 0,55 unité de profondeur : le centre de la pièce reste libre. */
const wall = -1.16

function bed(k: Assembly, random: Random) {
  k.box(1.95, .2, .62, darkWood, -.1, .06, wall + .33)
  k.box(1.88, .16, .58, 0xa39c8b, -.1, .25, wall + .33, { bevel: .06 })
  k.box(1.2, .11, .64, teal, .26, .34, wall + .335, { bevel: .05, rz: .015, look: looks.fabric })
  k.box(.3, .07, .66, 0x567f7e, -.3, .4, wall + .34, { bevel: .03, ry: .08 })
  k.box(.36, .12, .44, 0xb0a996, -.83, .39, wall + .33, { bevel: .05, ry: random.range(-.2, .2) })
  k.box(.09, .72, .66, darkWood, -1.1, 0, wall + .33)
  k.box(.3, .42, .3, wood, 1.06, 0, wall + .16)
  k.cylinder(.03, .05, .16, steel, 1.06, .42, wall + .16, { sides: 8 })
  k.cylinder(.07, .12, .14, 0x9a8d72, 1.06, .56, wall + .16, { sides: 12 })
}

/** Valise ouverte, vêtements en vrac : le départ précipité. */
export function suitcase(k: Assembly, x: number, z: number, turn: number, tint = 0x5a3f34, open = true) {
  k.at({ x, z, ry: turn }, () => {
    if (!open) {
      k.box(.5, .36, .17, tint, 0, .02, 0, { bevel: .04 })
      for (const offset of [-.15, .15]) k.box(.035, .37, .18, 0x2f2622, offset, .018, 0)
      k.box(.16, .03, .03, 0x2f2622, 0, .4, 0)
      return
    }
    k.box(.56, .1, .38, tint, 0, .01, 0, { bevel: .03 })
    k.box(.48, .05, .3, 0x7e7564, 0, .09, 0, { bevel: .02 })
    k.box(.56, .37, .07, tint, 0, .06, -.21, { bevel: .03, rx: -.35 })
    k.box(.22, .06, .2, 0x4e6a73, -.1, .12, .02, { ry: .4, bevel: .03 })
    k.box(.2, .05, .14, 0x7a4b45, .13, .12, .03, { ry: -.5, bevel: .02 })
    k.box(.24, .03, .16, 0x857d6a, .34, .0, .2, { ry: .8, bevel: .01 })
  })
}

function kitchen(k: Assembly, random: Random) {
  k.box(1.55, .56, .46, 0x59706c, -.36, .02, wall + .23)
  k.box(1.6, .06, .5, 0x8a8272, -.36, .58, wall + .24)
  for (let door = 0; door < 4; door++) {
    k.box(.34, .42, .02, 0x6b827d, -.94 + door * .385, .08, wall + .47)
    k.box(.1, .018, .03, steel, -.94 + door * .385, .43, wall + .485, { look: looks.metal })
  }
  k.box(.44, .02, .3, 0x31383a, -.72, .632, wall + .23, { look: looks.metal })
  k.cable([[-.72, .64, wall + .06], [-.72, .84, wall + .07], [-.72, .8, wall + .2]], .015, steel, { look: looks.metal })
  k.box(.42, .02, .36, 0x1b1d1f, .1, .632, wall + .24, { look: looks.satin })
  for (const [x, z] of [[0, .15], [.2, .15], [0, .33], [.2, .33]]) k.cylinder(.06, .06, .012, 0x3b3d3e, x, .652, wall + z)
  k.cylinder(.09, .075, .11, 0x5d6466, .2, .664, wall + .15, { look: looks.metal })
  k.box(.5, 1.2, .5, 0x7d8784, .84, .02, wall + .25, { bevel: .05, look: looks.satin })
  k.box(.46, .4, .03, 0x8b9592, .82, .78, wall + .52, { look: looks.satin, ry: -.5 })
  k.box(.44, .68, .03, 0x8b9592, .84, .06, wall + .51, { look: looks.satin })
  if (random.chance(.6)) for (let plate = 0; plate < 4; plate++) k.cylinder(.085, .06, .016, 0x8f8b80, -.32, .64 + plate * .016, wall + .24)
}

function shelf(k: Assembly, random: Random, width: number, height: number, frame: number, full: number, tints: number[]) {
  const levels = Math.round(height / .33)
  for (const side of [-1, 1]) k.box(.05, height, .4, frame, side * width / 2, 0, wall + .21, { look: looks.satin })
  for (let level = 0; level < levels; level++) {
    const y = .06 + level * (height - .1) / Math.max(1, levels - 1)
    k.box(width, .03, .4, frame, 0, y, wall + .21, { look: looks.satin })
    if (level === levels - 1) continue
    let x = -width / 2 + .1
    while (x < width / 2 - .1) {
      const size = random.range(.08, .2)
      if (random.chance(full)) {
        const tint = random.pick(tints)
        if (size < .12) k.cylinder(.045, .045, .13, tint, x + .04, y + .03, wall + random.range(.2, .32), { sides: 8, look: looks.satin })
        else k.box(size - .02, random.range(.1, .22), random.range(.16, .28), tint, x + size / 2, y + .03, wall + .22, { ry: random.range(-.1, .1), bevel: .01 })
      }
      x += size
    }
  }
}

const goods = [0x5b6f63, 0x7a5646, 0x46606b, 0x6d6a4c, 0x87806e, 0x4c4640]

function cafeTable(k: Assembly, random: Random, x: number, z: number) {
  k.cylinder(.3, .3, .035, wood, x, .54, z, { sides: 20 })
  k.cylinder(.028, .035, .52, 0x2f3436, x, .03, z, { sides: 8, look: looks.metal })
  k.cylinder(.05, .17, .04, 0x2f3436, x, 0, z, { sides: 14, look: looks.metal })
  k.cylinder(.035, .028, .06, 0x8f8b80, x + .1, .575, z + .06, { sides: 8 })
  k.cylinder(.03, .034, .19, 0x3c5647, x - .1, .575, z - .04, { sides: 8, look: looks.glass })
  if (random.chance(.5)) k.box(.13, .008, .1, 0x9a9482, x + .02, .576, z + .14, { ry: .5 })
}

function chair(k: Assembly, x: number, z: number, turn: number, fallen = false) {
  k.at({ x, z, ry: turn, rx: fallen ? -1.5 : 0, y: fallen ? .16 : 0 }, () => {
    k.box(.29, .035, .29, 0x5d7674, 0, .32, 0)
    k.box(.28, .16, .03, 0x5d7674, 0, .53, -.14, { rx: -.12 })
    for (const [dx, dz] of [[-.12, -.12], [.12, -.12], [-.12, .12], [.12, .12]]) {
      k.box(.025, dz < 0 ? .68 : .33, .025, 0x2f3436, dx, 0, dz, { bevel: 0, look: looks.metal })
    }
  })
}

function bar(k: Assembly, random: Random) {
  k.box(2.05, .74, .34, darkWood, 0, 0, wall + .4)
  k.box(2.15, .055, .44, 0x7a6048, 0, .74, wall + .4, { look: looks.satin })
  for (let panel = 0; panel < 5; panel++) k.box(.34, .5, .02, teal, -.8 + panel * .4, .12, wall + .58)
  k.box(.5, .36, .28, steel, -.55, .8, wall + .36, { look: looks.metal, bevel: .04 })
  k.box(.42, .1, .06, 0x2a2e30, -.55, 1, wall + .52)
  for (const x of [-.67, -.43]) k.cylinder(.018, .018, .1, 0x22262a, x, .88, wall + .53, { sides: 6 })
  for (let glass = 0; glass < 6; glass++) {
    k.cylinder(.03, .034, random.range(.14, .24), random.pick([0x3c5647, 0x594334, 0x4b6068]), .05 + glass * .13, .8, wall + random.range(.3, .46), { sides: 7, look: looks.glass })
  }
}

function stool(k: Assembly, x: number, z: number) {
  k.cylinder(.13, .13, .05, 0x6d3f38, x, .5, z, { sides: 14 })
  k.cylinder(.02, .02, .5, steel, x, 0, z, { sides: 6, look: looks.metal })
  k.cylinder(.03, .12, .03, steel, x, 0, z, { sides: 12, look: looks.metal })
}

function counter(k: Assembly, random: Random) {
  k.box(1.5, .62, .4, 0x71503a, -.2, 0, wall + .24)
  k.box(1.58, .05, .46, 0x8a8272, -.2, .62, wall + .24)
  k.box(.3, .2, .26, technical, -.62, .67, wall + .22, { look: looks.satin })
  k.box(.24, .17, .025, 0x14181a, -.62, .84, wall + .3, { look: looks.glass, rx: -.35 })
  k.box(.55, .3, .3, 0x9db0ae, .22, .67, wall + .2, { look: looks.glass, bevel: .02 })
  for (let box = 0; box < 3; box++) k.box(.3, .2, .3, 0x6b553b, .98 + random.range(-.05, .05), box * .2, wall + .22, { ry: random.range(-.2, .2), bevel: .01 })
}

function crate(k: Assembly, x: number, z: number, turn: number, produce?: number) {
  k.at({ x, z, ry: turn }, () => {
    k.box(.42, .025, .3, wood, 0, .02, 0, { bevel: 0 })
    for (const y of [.03, .12]) {
      for (const side of [-1, 1]) {
        k.box(.42, .07, .018, wood, 0, y, side * .14, { bevel: 0 })
        k.box(.018, .07, .28, darkWood, side * .2, y, 0, { bevel: 0 })
      }
    }
    if (produce) for (let index = 0; index < 9; index++) k.ball(.055, produce, -.13 + index % 3 * .13, .13, -.08 + Math.floor(index / 3) * .08, { sides: 1 })
  })
}

function workbench(k: Assembly, random: Random) {
  k.box(1.9, .07, .5, wood, -.1, .6, wall + .27)
  for (const x of [-.95, .75]) k.box(.09, .6, .42, technical, x, 0, wall + .27, { look: looks.satin })
  k.box(.5, .4, .4, 0x47605f, .42, .14, wall + .27, { look: looks.satin })
  for (const y of [.2, .32, .44]) k.box(.16, .02, .02, steel, .42, y, wall + .48, { look: looks.metal })
  // Étau, outils et bras de robot démonté.
  k.box(.12, .1, .2, 0x3d4d58, -.85, .67, wall + .4, { look: looks.metal })
  k.box(.18, .09, .05, 0x3d4d58, -.85, .76, wall + .5, { look: looks.metal })
  robotArm(k, -.2, .74, wall + .3, .3)
  for (let tool = 0; tool < 4; tool++) k.box(.025, .015, random.range(.12, .24), steel, .25 + tool * .09, .67, wall + .3, { ry: random.range(-.5, .5), look: looks.metal, bevel: 0 })
  k.box(1.5, .38, .03, 0x57604f, -.1, .74, wall + .02)
  for (let tool = 0; tool < 7; tool++) k.box(.035, random.range(.14, .28), .025, random.pick([steel, 0x6b3a30, 0x2f3436]), -.7 + tool * .2, .78, wall + .05, { look: looks.metal })
}

export function robotArm(k: Assembly, x: number, y: number, z: number, turn: number) {
  k.at({ x, y, z, ry: turn }, () => {
    const shell = 0x7b7d78
    k.ball(.085, 0x2c3133, -.3, 0, 0, { sides: 2, look: looks.metal })
    k.cylinder(.05, .07, .28, shell, -.02, 0, 0, { rz: Math.PI / 2, sides: 10 })
    k.ball(.06, 0x2c3133, .02, 0, 0, { sides: 2, look: looks.metal })
    k.at({ x: .02, ry: .7 }, () => {
      k.cylinder(.035, .055, .26, shell, .28, 0, 0, { rz: Math.PI / 2, sides: 10 })
      for (const finger of [-.035, 0, .035]) k.box(.11, .02, .02, 0x2c3133, .34, -.01, finger, { ry: finger * 6, look: looks.metal })
    })
    k.cable([[-.36, 0, 0], [-.46, .03, .05], [-.52, -.03, .12]], .009, 0x7a3a30)
    k.cable([[-.36, 0, .02], [-.44, -.02, -.05], [-.55, -.04, -.06]], .009, 0x2e3033)
  })
}

export function tyre(k: Assembly, x: number, y: number, z: number, flat = true, turn = 0, rim = false) {
  k.at({ x, y: y + (flat ? .1 : .3), z, ry: turn, rx: flat ? 0 : Math.PI / 2 }, () => {
    k.lathe('pneu', [[.17, -.09], [.26, -.1], [.3, -.075], [.31, 0], [.3, .075], [.26, .1], [.17, .09], [.16, 0], [.17, -.09]], 0x242426, 0, 0, 0, { look: looks.rubber, sides: 22 })
    if (!rim) return
    k.lathe('jante', [[0, .03], [.05, .05], [.06, .02], [.12, .0], [.15, .04], [.175, .075], [.175, -.07]], 0x8a8f8f, 0, 0, 0, { look: looks.metal, sides: 18 })
    for (let hole = 0; hole < 5; hole++) k.cylinder(.018, .018, .012, 0x232628, Math.cos(hole * 1.257) * .1, .012, Math.sin(hole * 1.257) * .1, { sides: 6 })
  })
}

function drum(k: Assembly, x: number, z: number, tint: number) {
  k.cylinder(.19, .19, .56, tint, x, 0, z, { sides: 16, look: looks.rust })
  for (const y of [.02, .18, .36, .53]) k.cylinder(.2, .2, .025, tint, x, y, z, { sides: 16, look: looks.rust })
}

/** Alcôve de recharge domestique, vide : c’est par là que les robots du logis se sont réveillés. */
function chargingAlcove(k: Assembly, awake: boolean) {
  k.box(.7, .09, .42, 0x343c3e, 0, 0, 0, { look: looks.satin })
  k.box(.7, 1.4, .1, technical, 0, .08, -.16, { look: looks.satin, bevel: .04 })
  for (const side of [-1, 1]) k.box(.08, 1.3, .32, 0x3c4648, side * .32, .08, -.02, { look: looks.satin })
  k.box(.7, .1, .36, 0x3c4648, 0, 1.38, -.01, { look: looks.satin })
  k.box(.3, .5, .03, 0x23292b, 0, .5, -.1, { look: looks.metal })
  for (const y of [.62, .82]) k.box(.16, .05, .05, 0x7d8482, 0, y, -.08, { look: looks.metal })
  k.box(.03, .5, .02, awake ? 0x6fb8c0 : 0x1d2224, .23, .6, -.1, { look: awake ? glow(.12, .37) : looks.glass, bevel: 0 })
  k.cable([[-.2, .5, -.08], [-.22, .16, .12], [-.05, .02, .3], [.25, .01, .36]], .018, 0x2e3033)
}

/** Meuble une pièce latérale. `side` vaut -1 à gauche, 1 à droite ; le repère est au centre de la pièce. */
export function furnish(stage: Stage, random: Random, building: Building, side: -1 | 1, mission: boolean) {
  const k = stage.props
  const left = side < 0
  if (left) k.at({ x: -.99, z: .42, ry: Math.PI / 2 }, () => chargingAlcove(k, random.chance(.35)))
  if (building.kind === 'residence') {
    if (left) {
      bed(k, random)
      suitcase(k, .92, -.55, .5)
      k.box(1.5, .012, .85, 0x66514c, .1, .002, .1, { bevel: 0, ry: .06 })
      k.box(1.3, .013, .67, 0x7b6a5c, .1, .003, .1, { bevel: 0, ry: .06 })
    } else {
      kitchen(k, random)
      k.box(.42, .04, .72, wood, .95, .5, .35)
      for (const [x, z] of [[.8, .05], [1.1, .05], [.8, .65], [1.1, .65]]) k.box(.04, .5, .04, darkWood, x, 0, z, { bevel: 0 })
      k.cylinder(.08, .06, .02, 0x8f8b80, .95, .54, .25)
      k.cylinder(.08, .06, .02, 0x8f8b80, .95, .54, .5)
      chair(k, .93, -.24, .4, random.chance(.5))
    }
  } else if (building.kind === 'cafe') {
    if (left) {
      k.box(2.1, .28, .3, 0x4c6b68, 0, 0, wall + .17, { bevel: .05 })
      k.box(2.1, .34, .1, 0x587a76, 0, .26, wall + .07, { bevel: .04, rx: -.08 })
      cafeTable(k, random, -.55, wall + .5)
      cafeTable(k, random, .62, wall + .5)
      chair(k, .95, .1, 2.2, true)
    } else {
      bar(k, random)
      for (const x of [-.7, -.2, .5]) stool(k, x, wall + .78)
      k.box(.07, 1.02, 1.1, darkWood, 1.1, 0, .25)
      for (const y of [.3, .62, .92]) k.box(.2, .03, 1.05, wood, .99, y, .25)
      for (let bottle = 0; bottle < 9; bottle++) k.cylinder(.028, .034, .2, random.pick([0x3c5647, 0x594334, 0x4b6068]), .97, [.33, .65][bottle % 2], -.18 + bottle * .1, { sides: 7, look: looks.glass })
    }
  } else if (building.kind === 'shop') {
    if (left) {
      shelf(k, random, 2, 1.12, 0x5a6664, .62, goods)
      crate(k, .95, .8, .2, 0x6e5a34)
    } else {
      counter(k, random)
      crate(k, 1, .1, 1.5, 0x5c6b3b)
      crate(k, .98, .62, 1.7, 0x74463a)
      k.box(.42, .2, .3, 0x6b553b, 1, .16, .63, { ry: .3, bevel: .01 })
    }
  } else if (left) {
    workbench(k, random)
    drum(k, .98, -.35, 0x3e5560)
    drum(k, 1.02, .12, 0x5d4436)
  } else {
    shelf(k, random, 1.45, 1.15, technical, .7, [0x6b553b, 0x47605f, 0x57504a, 0x3e4a50])
    for (let level = 0; level < 3; level++) tyre(k, .98, level * .2, -.72 + level * .015)
    tyre(k, 1.02, 0, .1, false, 1.35, true)
    if (mission) {
      // Batterie de secours en charge, objectif de la mission : au bord, son anneau reste dégagé.
      k.box(.5, .34, .3, technical, -.95, 0, .55, { look: looks.satin, bevel: .04, ry: Math.PI / 2 })
      k.cable([[-.95, .34, .4], [-.95, .46, .55], [-.95, .34, .7]], .022, 0x22262a)
      k.box(.02, .06, .18, 0x8fd9a8, -.795, .2, .55, { look: glow(.3), bevel: 0 })
      k.cable([[-1, .2, .3], [-1.02, .03, 0], [-.9, .02, -.5], [-.7, .1, wall + .2]], .018, 0x2e3033)
    }
  }
}

/** Entrée : quelques objets dans les angles, le passage reste ouvert. */
export function furnishHall(k: Assembly, random: Random, building: Building) {
  const rear = -building.front
  k.box(1.1, .014, .6, 0x4f4a42, 0, .002, building.front * .75, { bevel: 0 })
  if (building.kind === 'residence') {
    k.box(.7, .46, .22, wood, -.55, 0, rear * 1.03)
    k.box(.16, .1, .12, 0x46606b, -.7, .46, rear * 1.03, { ry: .4 })
    k.cylinder(.05, .035, .16, 0x567f7e, -.4, .46, rear * 1.03, { sides: 10 })
    suitcase(k, .72, rear * .95, .3, random.pick([0x46606b, 0x5a3f34, 0x4c5a46]), false)
    for (const x of [.3, .42]) k.box(.09, .08, .22, 0x3a3230, x, 0, rear * .98, { ry: random.range(-.4, .4), bevel: .03 })
  } else if (building.kind === 'workshop') {
    for (let step = 0; step < 3; step++) k.box(.36, .24, .3, random.pick([0x6b553b, 0x57504a]), -.72 + (step % 2) * .4, step > 1 ? .24 : 0, rear * .98, { ry: random.range(-.2, .2), bevel: .012 })
    k.box(.5, .1, .34, 0x6b3a30, .62, 0, rear * .98, { look: looks.satin })
    k.box(.04, .3, .04, steel, .62, .08, rear * .98, { rz: .5, look: looks.metal })
  } else {
    chair(k, -.7, rear * .95, rear > 0 ? 3.1 : 0)
    k.cylinder(.13, .1, .22, 0x6a4a3c, .7, 0, rear * .98, { sides: 12 })
    for (let stem = 0; stem < 6; stem++) k.box(.012, random.range(.2, .42), .012, 0x5f5a38, .7 + random.range(-.07, .07), .2, rear * .98 + random.range(-.07, .07), { rz: random.range(-.4, .4), rx: random.range(-.3, .3), bevel: 0 })
  }
}
