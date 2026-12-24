import * as T from 'three'
import type { Random } from '../scenery/random'
import { glow, looks, type Look } from '../scenery/shapes'
import { cell, setDown, type Stage } from '../scenery/stage'

const wood = 0x6e4f35
const darkWood = 0x4d3828
const palmBark = 0x5b4635
const clay = [0xb5673f, 0xa85a38, 0xc07a4c, 0x8f4f34]
const rock = [0x9f917b, 0x8f8674, 0x7d766a]
const steel = 0x5f6a6c
const palms = [0x3e4d26, 0x52622f, 0x68763a, 0x7f8745, 0x97924f]
const dryBrush = [0x5a4c2c, 0x776438, 0x94804a, 0xa8935c]
const cloths = [[0xa5432c, 0xd0b078], [0x2b6f86, 0xc9b48c], [0x7d3150, 0xd6a24c], [0x55702f, 0xd0bc88]] as const
const adobe = (damage: number): Look => [.9, 0, damage, 0]
const swaying = (amount: number): Look => [.9, 0, 0, amount]

/** Palmier penché : les palmes retombent autour d’une tête de dattes. */
export function drawPalm(stage: Stage, random: Random, x: number, z: number, size = 1) {
  const base = { x: x * cell, y: .05, z: z * cell, ry: random() * 6, scale: size }
  const lean = random.range(.05, .2)
  const height = 2.7
  const rings = 11
  const bend = (step: number) => lean * height * (step / rings) ** 2 * 2
  stage.footprints.push({ x, z, width: .22, depth: .22, strength: .85, round: true })
  stage.props.at(base, () => {
    for (let ring = 0; ring < rings; ring++) {
      const slope = Math.atan2(bend(ring + 1) - bend(ring), height / rings)
      stage.props.cylinder(.115 - ring * .003, .085 - ring * .0025, height / rings + .03, palmBark, bend(ring), ring * height / rings, 0, { sides: 9, rz: -slope })
    }
    stage.props.ball(.17, 0x6d6355, bend(rings), height + .04, 0, { look: looks.matte })
    for (let bunch = 0; bunch < 3; bunch++) for (let date = 0; date < 9; date++) {
      const angle = bunch * 2.1
      stage.props.ball(.035, 0xa8622c, bend(rings) + Math.cos(angle) * (.17 + random() * .1), height - .1 - random() * .22, Math.sin(angle) * (.17 + random() * .1))
    }
  })
  stage.leaves.at(base, () => {
    const head = new T.Vector3(bend(rings), height + .08, 0)
    const fronds = 13
    for (let frond = 0; frond < fronds; frond++) {
      const angle = frond * 2.4 + random.range(-.15, .15)
      const rise = frond < 4 ? .95 : frond < 9 ? .55 : .12
      const length = random.range(1.25, 1.6)
      const way = new T.Vector3(Math.cos(angle), 0, Math.sin(angle))
      const side = new T.Vector3(-way.z, 0, way.x)
      const at = (step: number) => head.clone().addScaledVector(way, length * step * (1 - .12 * step)).add(new T.Vector3(0, rise * step * .9 - 1.35 * step * step, 0))
      const tint = palms[Math.min(palms.length - 1, Math.max(0, Math.round(rise * 3.4 + random.range(-.6, .6))))]
      const pairs = 11
      for (let pair = 1; pair <= pairs; pair++) {
        const step = pair / pairs
        const point = at(step)
        const forward = at(Math.min(1, step + .05)).sub(at(step - .05)).normalize()
        const blade = .34 * Math.sin(Math.PI * (.16 + step * .78)) + .06
        for (const turn of [-1, 1]) {
          const along = forward.clone().multiplyScalar(.62).addScaledVector(side, turn * .8).add(new T.Vector3(0, -.28, 0)).normalize()
          const across = new T.Vector3().crossVectors(along, new T.Vector3(0, 1, 0)).normalize()
          const facing = new T.Vector3(way.x * .25, 1, way.z * .25).normalize()
          stage.leaves.leaf(point.clone().addScaledVector(along, blade * .5), facing, across.multiplyScalar(.036), along.multiplyScalar(blade * .55), tint, swaying(.5 * step))
        }
      }
    }
  })
}

/** Touffe d’épineux secs. */
export function drawScrub(stage: Stage, random: Random, x: number, z: number, size = 1) {
  stage.footprints.push({ x, z, width: .16 * size, depth: .16 * size, strength: .5, round: true })
  const middle = new T.Vector3(x * cell, .06, z * cell)
  const green = random.chance(.35)
  for (let blade = 0; blade < 34; blade++) {
    const angle = random() * Math.PI * 2
    const reach = random.range(.1, .34) * size
    const height = random.range(.12, .38) * size
    const along = new T.Vector3(Math.cos(angle) * reach, height, Math.sin(angle) * reach)
    const across = new T.Vector3(-Math.sin(angle), 0, Math.cos(angle)).multiplyScalar(.018 * size)
    stage.grass.leaf(middle.clone().addScaledVector(along, .55), new T.Vector3(along.x, .8, along.z).normalize(), across, along.multiplyScalar(.5), random.pick(green ? palms : dryBrush), swaying(.18))
  }
}

export function drawRocks(stage: Stage, random: Random, x: number, z: number, size = 1) {
  setDown(stage, x, z, random() * 6, [.75 * size, .55 * size], () => {
    for (let stone = 0; stone < 5; stone++) {
      const radius = random.range(.1, .3) * size * (stone ? .8 : 1.15)
      stage.props.ball(radius, random.pick(rock), stone ? random.range(-.36, .36) * size : 0, radius * .35, stone ? random.range(-.28, .28) * size : 0, { rx: random() * 3, ry: random() * 3, look: looks.stone })
    }
  }, {}, .6)
}

/** Groupe de jarres, parfois brisées. */
export function drawJars(stage: Stage, random: Random, x: number, z: number, count = 3) {
  const k = stage.props
  setDown(stage, x, z, random() * 6, [.6, .5], () => {
    for (let jar = 0; jar < count; jar++) {
      const [dx, dz] = [[0, 0], [.3, .12], [-.22, .2], [.08, -.28]][jar % 4]
      const tint = random.pick(clay)
      if (jar && random.chance(.22)) {
        for (let shard = 0; shard < 5; shard++) k.box(random.range(.06, .14), .02, random.range(.05, .1), tint, dx + random.range(-.14, .14), .01, dz + random.range(-.12, .12), { ry: random() * 3, rz: random.range(-.3, .3), bevel: .006 })
        continue
      }
      k.at({ x: dx, z: dz, scale: random.range(.75, 1.15), ry: random() * 6 }, () => {
        k.lathe('jarre', [[0, 0], [.09, 0], [.17, .12], [.19, .25], [.14, .39], [.075, .46], [.07, .52], [.1, .56], [.085, .56], [.05, .5]], tint, 0, 0, 0, { sides: 16 })
        for (const side of [-1, 1]) k.cable([[side * .07, .52, 0], [side * .17, .47, 0], [side * .15, .36, 0]], .016, tint, { look: looks.matte })
      })
    }
  })
}

export function drawCrates(stage: Stage, random: Random, x: number, z: number, marked = false) {
  const k = stage.props
  setDown(stage, x, z, random.range(-.4, .4), [.95, .6], () => {
    for (let box = 0; box < 3; box++) {
      const [dx, y, dz, turn] = box < 2 ? [-.24 + box * .5, 0, box * .08, random.range(-.15, .15)] : [-.02, .36, .03, .4]
      k.at({ x: dx, y, z: dz, ry: turn }, () => {
        k.box(.44, .36, .4, marked ? 0x5f6b46 : wood, 0, 0, 0, { bevel: .015, look: marked ? looks.satin : looks.matte })
        for (const side of [-1, 1]) for (const level of [.03, .27]) k.box(.46, .055, .03, darkWood, 0, level, side * .2, { bevel: .006 })
        if (marked) k.box(.18, .1, .01, 0xd8b45c, 0, .13, .212, { bevel: 0 })
      })
    }
  })
}

/** Tapis étendu à plat : on marche dessus. */
export function drawRug(stage: Stage, random: Random, x: number, z: number, turn: number) {
  const [main, stripe] = random.pick([...cloths])
  setDown(stage, x, z, turn, [1.3, .8], () => {
    stage.props.box(1.3, .016, .78, main, 0, 0, 0, { bevel: 0, look: looks.fabric })
    stage.props.box(1.1, .018, .6, stripe, 0, 0, 0, { bevel: 0, look: looks.fabric })
    stage.props.box(.94, .02, .44, main, 0, 0, 0, { bevel: 0, look: looks.fabric })
    for (let gem = 0; gem < 3; gem++) stage.props.box(.17, .022, .17, stripe, -.3 + gem * .3, 0, 0, { ry: Math.PI / 4, bevel: 0, look: looks.fabric })
    for (const side of [-1, 1]) for (let fringe = 0; fringe < 12; fringe++) stage.props.box(.07, .01, .015, 0xd0bc94, side * .68, 0, -.35 + fringe * .064, { bevel: 0, look: looks.fabric })
  }, {}, .35)
}

/** Étal du souk sous une toile rayée. */
export function drawBazaar(stage: Stage, random: Random, x: number, z: number, turn: number, kind: number) {
  const k = stage.props
  const [main, stripe] = cloths[kind % cloths.length]
  setDown(stage, x, z, turn, [1.9, .8], () => {
    for (const px of [-.9, .9]) for (const pz of [-.32, .32]) k.box(.055, pz < 0 ? 1.8 : 1.5, .055, wood, px, 0, pz)
    k.box(1.86, .05, .66, wood, 0, .5, 0)
    k.box(1.86, .46, .02, main, 0, .03, .33, { look: looks.fabric, bevel: 0 })
    for (let band = 0; band < 8; band++) {
      const sag = Math.sin((band + .5) / 8 * Math.PI) * -.07
      k.box(.247, .022, .94, band % 2 ? stripe : main, -.86 + band * .246, 1.64 + sag, .02, { rx: .3, bevel: 0, look: looks.fabric })
      k.box(.247, .12, .016, band % 2 ? stripe : main, -.86 + band * .246, 1.38 + sag, .48, { bevel: 0, look: looks.fabric })
    }
    if (kind % 3 === 0) {
      // Cônes d’épices dans leurs coupes.
      for (let heap = 0; heap < 5; heap++) {
        k.cylinder(.16, .12, .08, 0x9b7a4c, -.72 + heap * .36, .55, .02, { sides: 14 })
        k.cylinder(.005, .135, .17, [0xc8862c, 0xa23a22, 0x6e7d34, 0xd1a93e, 0x7b4a2a][heap], -.72 + heap * .36, .61, .02, { sides: 14, look: [1, 0, 0, 0] })
      }
    } else if (kind % 3 === 1) {
      for (let pot = 0; pot < 6; pot++) {
        k.cylinder(.05, .09, .14 + pot % 3 * .04, pot % 2 ? 0xb8783f : 0xc79a50, -.74 + pot * .3, .55, random.range(-.1, .12), { sides: 14, look: looks.metal })
        k.cylinder(.02, .035, .09, 0xb8783f, -.74 + pot * .3, .7 + pot % 3 * .04, 0, { sides: 10, look: looks.metal })
      }
    } else for (let roll = 0; roll < 7; roll++) {
      const [tint] = cloths[roll % cloths.length]
      k.cylinder(.065, .065, .58, tint, -.72 + roll % 4 * .42 + (roll > 3 ? .2 : 0), .61 + (roll > 3 ? .11 : 0), .3, { rx: -Math.PI / 2, sides: 12, look: looks.fabric })
    }
  })
}

/** Puits de pierre et son portique. */
export function drawWell(stage: Stage, x: number, z: number) {
  const k = stage.props
  setDown(stage, x, z, .4, [1.1, 1.1], () => {
    k.lathe('puits', [[.32, .02], [.34, .5], [.5, .52], [.52, .44], [.48, .42], [.52, 0]].reverse() as [number, number][], 0x9f917b, 0, 0, 0, { sides: 18 })
    k.cylinder(.33, .33, .01, 0x12100e, 0, .2, 0, { sides: 18, look: looks.glass })
    for (const side of [-1, 1]) k.box(.08, 1.35, .08, wood, side * .52, 0, 0)
    k.box(1.3, .08, .1, wood, 0, 1.33, 0)
    k.cylinder(.06, .06, .8, darkWood, .4, 1.1, 0, { rz: Math.PI / 2, sides: 10 })
    k.cable([[0, 1.1, 0], [0, .9, 0], [0, .72, 0]], .012, 0xb09a68, { look: looks.fabric })
    k.cylinder(.11, .085, .17, 0x7a5e41, 0, .56, 0, { sides: 12 })
  })
}

/** Tente nomade ouverte vers le sud. */
export function drawTent(stage: Stage, random: Random, x: number, z: number, turn: number, kind = 0) {
  const k = stage.props
  const [main, stripe] = cloths[kind % cloths.length]
  setDown(stage, x, z, turn, [2.3, 1.7], () => {
    for (const side of [-1, 1]) for (let band = 0; band < 7; band++) {
      k.box(.332, .02, 1.02, band % 3 === 1 ? stripe : main, -1 + band * .333, .58, side * .42, { rx: side * .82, bevel: 0, look: looks.fabric })
    }
    for (const side of [-1, 1]) k.cylinder(.025, .035, 1.25, darkWood, side * 1.12, 0, 0, { sides: 7 })
    k.box(2, .014, 1.2, 0x7d3150, 0, 0, 0, { bevel: 0, look: looks.fabric })
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) k.cable([[sx * 1.12, 1.2, 0], [sx * 1.4, .55, sz * .5], [sx * 1.6, .02, sz * .95]], .008, 0xb09a68, { look: looks.fabric })
    for (let cushion = 0; cushion < 3; cushion++) k.box(.34, .13, .3, cloths[(kind + cushion) % 4][0], -.6 + cushion * .45, .02, random.range(-.2, .2), { ry: random.range(-.5, .5), bevel: .05, look: looks.fabric })
  })
}

/** Lanterne de cuivre sur potence. */
export function drawLantern(stage: Stage, random: Random, x: number, z: number, turn: number, lit = true) {
  const k = stage.props
  const phase = random.chance(.3) ? random.range(.1, .9) : 0
  const tint = 0xffb255
  setDown(stage, x, z, turn, [.2, .2], () => {
    k.cylinder(.03, .055, 1.75, darkWood, 0, 0, 0, { sides: 8 })
    k.box(.42, .05, .05, darkWood, .17, 1.68, 0)
    k.cable([[.34, 1.68, 0], [.34, 1.58, 0]], .008, 0x3a3428, { look: looks.metal })
    k.cylinder(.02, .09, .09, 0x8f6a34, .34, 1.5, 0, { sides: 6, look: looks.metal })
    k.cylinder(.085, .075, .16, lit ? tint : 0x6f6a58, .34, 1.34, 0, { sides: 6, look: lit ? glow(.8, phase) : looks.glass })
    k.cylinder(.085, .05, .04, 0x8f6a34, .34, 1.3, 0, { sides: 6, look: looks.metal })
  })
  if (!lit) return
  const head = { x: x * cell + .34 * Math.cos(turn), z: z * cell - .34 * Math.sin(turn) }
  stage.glows.pool(head.x, .12, head.z, 1.9, tint, .55, phase)
  stage.lights.push({ x: head.x, y: 1.4, z: head.z, color: tint, power: 9, phase })
}

/** Antenne du réseau des machines, plantée dans le sable. */
export function drawAntenna(stage: Stage, random: Random, x: number, z: number) {
  const k = stage.props
  const red = 0xff4d5e
  setDown(stage, x, z, random() * 6, [.9, .9], () => {
    for (let leg = 0; leg < 3; leg++) k.at({ ry: leg * 2.094 }, () => k.box(.06, 1.15, .06, steel, .42, 0, 0, { rz: .38, look: looks.metal }))
    k.cylinder(.05, .07, 2.7, steel, 0, .5, 0, { sides: 8, look: looks.metal })
    for (const [y, reach] of [[1.6, .5], [2, .4], [2.4, .3]]) for (const turn of [0, Math.PI / 2]) k.box(reach * 2, .025, .025, 0x8b9592, 0, y, 0, { ry: turn, look: looks.metal, bevel: 0 })
    k.box(.34, .4, .24, 0x4a5558, .02, .75, .14, { look: looks.armor, bevel: .03 })
    k.box(.2, .04, .01, red, .02, .98, .265, { look: glow(.8, .3), bevel: 0 })
    k.lathe('parabole', [[0, 0], [.18, .03], [.34, .12], [.4, .2], [.38, .2], [.17, .06], [0, .03]], 0x9aa5a2, 0, 2.05, .1, { rx: 1.1, sides: 18, look: looks.metal })
    k.ball(.055, red, 0, 3.24, 0, { look: glow(.9, .37) })
  })
  stage.lights.push({ x: x * cell, y: 2.6, z: z * cell, color: red, power: 7, phase: .37 })
}

/** Cage thoracique blanchie d’une bête du désert. */
export function drawBones(stage: Stage, random: Random, x: number, z: number) {
  const k = stage.props
  setDown(stage, x, z, random() * 6, [.9, .5], () => {
    for (let rib = 0; rib < 5; rib++) for (const side of [-1, 1]) {
      const size = 1 - Math.abs(rib - 1.8) * .14
      k.cable([[-.36 + rib * .17, .02, side * .24 * size], [-.36 + rib * .17, .24 * size, side * .2 * size], [-.34 + rib * .17, .34 * size, side * .03]], .017, 0xd4c5a2, { look: looks.matte })
    }
    k.cable([[-.5, .3, 0], [0, .34, 0], [.45, .22, 0], [.62, .08, .05]], .028, 0xcdbd98, { look: looks.matte })
    k.box(.2, .13, .15, 0xd4c5a2, .72, 0, .06, { ry: .5, bevel: .045 })
  }, {}, .45)
}

/** Panneaux solaires de fortune. */
export function drawSolar(stage: Stage, x: number, z: number, turn: number) {
  const k = stage.props
  setDown(stage, x, z, turn, [1.5, .7], () => {
    for (const side of [-.4, .4]) {
      k.box(.74, .035, .6, 0x1d2c44, side, .38, 0, { rx: .55, look: [.16, .45, 0, 0], bevel: .008 })
      for (let line = 0; line < 3; line++) k.box(.72, .04, .01, 0x8b9592, side, .38 + (line - 1) * -.09, (line - 1) * .17, { rx: .55, look: looks.metal, bevel: 0 })
      k.box(.04, .42, .04, steel, side, 0, -.14, { look: looks.metal })
    }
  })
}

type Wall = { x?: number; z?: number; from: number; to: number; height: number; /** Bouts écroulés. */ broken?: [boolean, boolean] }

/** Rempart de terre crue : corps talué, chemin de ronde, merlons, sable amassé au pied. */
export function drawRampart(stage: Stage, random: Random, { x, z, from, to, height, broken = [false, false] }: Wall) {
  const { walls: w, props } = stage
  const alongX = x === undefined
  const [middle, length] = [(from + to) / 2, (to - from) * cell]
  const tint = 0xb8946c
  const place = { x: (alongX ? middle : x!) * cell, y: .05, z: (alongX ? z! : middle) * cell, ry: alongX ? 0 : -Math.PI / 2 }
  stage.footprints.push({ x: alongX ? middle : x!, z: alongX ? z! : middle, width: alongX ? to - from : .3, depth: alongX ? .3 : to - from, strength: .85 })
  w.at(place, () => props.at(place, () => {
    const blocks = Math.max(1, Math.round(length / .62))
    const step = length / blocks
    for (let block = 0; block < blocks; block++) {
      const at = (block + .5) * step - length / 2
      const fromEnd = Math.min(broken[0] ? block : 99, broken[1] ? blocks - 1 - block : 99)
      const rise = fromEnd < 3 ? height * [.3, .58, .84][fromEnd] * random.range(.85, 1.1) : height
      const damage = fromEnd < 3 ? .55 : random.pick([.08, .14, .22, .34])
      w.box(step + .004, rise, .4, tint, at, 0, 0, { look: adobe(damage), bevel: fromEnd < 3 ? .03 : 0 })
      w.box(step + .004, .34, .56, 0x9d7e5c, at, 0, 0, { look: adobe(.12), bevel: .04 })
      if (fromEnd < 3) {
        for (let brick = 0; brick < 9; brick++) props.box(random.range(.1, .24), random.range(.07, .13), random.range(.09, .16), random.pick([0x9d7e5c, 0xb0906a, 0x8e653f]), at + random.range(-.35, .35), 0, random.pick([-1, 1]) * random.range(.25, .75), { ry: random() * 3, rz: random.range(-.3, .3), bevel: .02 })
        continue
      }
      w.box(step + .004, .07, .48, 0xb0906a, at, rise, 0, { look: adobe(0), bevel: .015 })
      if (block % 2 === 0 && !random.chance(.1)) {
        w.box(step * .74, .3, .2, tint, at, rise + .06, .13, { look: adobe(.1), bevel: .03 })
        w.box(step * .5, .1, .18, tint, at, rise + .34, .13, { look: adobe(0), bevel: .03 })
      }
      if (block % 4 === 1) props.cylinder(.028, .028, .62, darkWood, at, rise * .72, .31, { rx: Math.PI / 2, sides: 7 })
    }
  }))
}

/** Tour carrée coiffée de merlons, plus étroite vers le haut. */
export function drawTower(stage: Stage, x: number, z: number, height = 2.1, size = .8) {
  const w = stage.walls
  const tint = 0xb8946c
  setDown(stage, x, z, 0, [size + .15, size + .15], () => {
    w.box(size + .16, .4, size + .16, 0x9d7e5c, 0, 0, 0, { look: adobe(.12), bevel: .05 })
    w.box(size, height, size, tint, 0, 0, 0, { look: adobe(.2), bevel: .05 })
    w.box(size + .12, .1, size + .12, 0xb0906a, 0, height, 0, { look: adobe(0), bevel: .02 })
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
      w.box(size * .34, .3, size * .34, tint, sx * size * .36, height + .08, sz * size * .36, { look: adobe(.08), bevel: .03 })
      w.box(size * .2, .11, size * .2, tint, sx * size * .36, height + .36, sz * size * .36, { look: adobe(0), bevel: .02 })
    }
    for (const side of [-1, 1]) {
      stage.props.box(.08, .34, .02, 0x1d1510, 0, height * .62, side * (size / 2 + .003), { bevel: 0 })
      stage.props.box(.02, .34, .08, 0x1d1510, side * (size / 2 + .003), height * .62, 0, { bevel: 0 })
    }
  }, {}, .9)
}

/** Battants d’une porte de ville, ouverts contre le mur ou fermés. */
export function drawGate(stage: Stage, x: number, z: number, alongX: boolean, open: boolean) {
  const k = stage.props
  const width = open ? .78 : .95
  setDown(stage, x, z, alongX ? 0 : Math.PI / 2, [2, .3], () => {
    for (const side of [-1, 1]) k.at(open ? { x: side * .98, ry: side * 1.35 } : { x: side * .48 }, () => {
      k.box(width, 1.7, .1, wood, open ? side * -width / 2 : 0, 0, 0, { bevel: .02 })
      for (const y of [.25, .85, 1.45]) {
        k.box(width, .09, .13, 0x3a3230, open ? side * -width / 2 : 0, y, 0, { look: looks.metal, bevel: .01 })
        for (let stud = 0; stud < 4; stud++) for (const face of [-1, 1]) k.ball(.026, 0x8f6a34, (open ? side * -width / 2 : 0) - width * .36 + stud * width * .24, y + .045, face * .07, { look: looks.metal })
      }
    })
    if (!open) k.box(1.5, .13, .1, darkWood, 0, .75, .12)
  }, {}, open ? .2 : .8)
}

export function drawBanner(stage: Stage, x: number, z: number, y: number, kind: number) {
  const [main, stripe] = cloths[kind % cloths.length]
  stage.props.at({ x: x * cell, y, z: z * cell }, () => {
    stage.props.box(.42, .03, .03, darkWood, 0, 0, 0, { bevel: 0 })
    stage.props.box(.36, .8, .014, main, 0, -.8, 0, { look: looks.fabric, bevel: 0 })
    stage.props.box(.36, .09, .018, stripe, 0, -.24, 0, { look: looks.fabric, bevel: 0 })
    stage.props.box(.16, .16, .02, stripe, 0, -.6, 0, { rz: Math.PI / 4, look: looks.fabric, bevel: 0 })
  })
}

/** Colosse mécanique à demi enseveli : il ne se relèvera pas. */
export function drawColossus(stage: Stage, x: number, z: number, turn: number) {
  const k = stage.props
  const plate = 0x6d6257
  setDown(stage, x, z, turn, [4.6, 2.6], () => {
    k.at({ y: -.35, rx: -.4, rz: .15 }, () => {
      // Casque à facettes, visière fendue, mâchoire et prises latérales.
      k.lathe('casque', [[0, 2.02], [.5, 1.98], [.98, 1.7], [1.14, 1.3], [1.16, .62], [0, .62]].reverse() as [number, number][], plate, 0, 0, 0, { sides: 8, look: looks.rust, ry: Math.PI / 8 })
      k.box(.3, .16, 2.05, 0x857663, 0, 1.94, -.02, { look: looks.armor, bevel: .05 })
      k.box(2, .5, .5, 0x1c1715, 0, .92, .84, { bevel: .08, look: looks.satin })
      k.box(2.12, .16, .56, plate, 0, 1.38, .88, { bevel: .05, look: looks.armor, rx: .12 })
      for (const side of [-1, 1]) {
        k.box(.52, .15, .06, side > 0 ? 0xff5a3c : 0x43211c, side * .45, 1.08, 1.09, { look: side > 0 ? glow(.5, .61) : looks.glass, bevel: .02 })
        k.cylinder(.42, .46, .3, 0x5b524a, side * 1.16, 1.1, 0, { rz: Math.PI / 2, sides: 12, look: looks.metal })
        k.cylinder(.2, .2, .36, 0x3d3733, side * 1.18, 1.1, 0, { rz: Math.PI / 2, sides: 12, look: looks.metal })
        k.box(.3, .7, 1.3, plate, side * .92, .1, .42, { look: looks.armor, bevel: .08 })
      }
      k.box(1.62, .66, .5, 0x5b524a, 0, .12, .92, { look: looks.armor, bevel: .1 })
      for (let vent = 0; vent < 6; vent++) k.box(.12, .42, .06, 0x1c1715, -.5 + vent * .2, .24, 1.17, { look: looks.metal, bevel: 0 })
      k.cable([[.5, 1.95, -.4], [.7, 2.5, -.5], [.95, 2.9, -.45]], .03, steel, { look: looks.metal })
    })
    // Une main ouverte sort du sable.
    k.at({ x: 2.25, y: -.1, z: .5, rz: -.25 }, () => {
      k.cylinder(.3, .38, .8, plate, 0, 0, 0, { sides: 14, look: looks.armor })
      k.box(.72, .55, .3, plate, 0, .75, 0, { look: looks.armor, bevel: .07 })
      for (let finger = 0; finger < 4; finger++) {
        k.box(.14, .42, .16, 0x5b524a, -.27 + finger * .18, 1.27, .02, { look: looks.rust, rx: .15 })
        k.box(.13, .32, .14, 0x5b524a, -.27 + finger * .18, 1.64, .1, { look: looks.rust, rx: .75 })
      }
      k.box(.15, .4, .16, 0x5b524a, .46, .95, .05, { look: looks.rust, rz: -.7 })
    })
  }, {}, .9)
}
