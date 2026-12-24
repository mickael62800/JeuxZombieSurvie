import * as T from 'three'
import type { Assembly, Look } from '../scenery/shapes'
import type { Random } from '../scenery/random'
import { theme } from '../scenery/theme'
import { cell, type Stage } from '../scenery/stage'

const greens = [0x3b4a30, 0x4b5b37, 0x5d6c42, 0x71794c, 0x878560]
const dry = [0x564e38, 0x6e6446, 0x827755, 0x65573c]
const swaying = (amount: number): Look => [.9, 0, 0, amount]

/** Une feuille orientée à peu près comme la surface qu’elle couvre. */
function leaf(target: Assembly, random: Random, center: T.Vector3, facing: T.Vector3, size: number, tint: number, sway: number) {
  const across = new T.Vector3(random() - .5, random() - .5, random() - .5).cross(facing).normalize()
  const along = facing.clone().cross(across).normalize().addScaledVector(facing, random.range(-.7, .7)).normalize()
  target.leaf(center, facing, across.multiplyScalar(size * .5), along.multiplyScalar(size * .82), tint, swaying(sway))
}

/** Bouquet de feuilles en boule, plus clair vers le haut. */
function cluster(target: Assembly, random: Random, x: number, y: number, z: number, radius: number, count: number, size: number, tints: number[], sway: number) {
  target.ball(radius * .74, tints[0], x, y, z, { look: swaying(sway) })
  const middle = new T.Vector3(x, y, z)
  for (let index = 0; index < count; index++) {
    const height = random.range(-.75, 1)
    const angle = random() * Math.PI * 2
    const flat = Math.sqrt(1 - height * height)
    const way = new T.Vector3(Math.cos(angle) * flat, height, Math.sin(angle) * flat)
    const point = way.clone().multiplyScalar(radius * random.range(.74, 1.12)).add(middle)
    const shade = T.MathUtils.clamp((height + .75) / 1.75 * (tints.length - 1) + random.range(-.8, .8), 0, tints.length - 1)
    way.y += .35
    leaf(target, random, point, way.normalize(), size * random.range(.7, 1.25), tints[Math.round(shade)], sway)
  }
}

export function drawTree(stage: Stage, random: Random, x: number, z: number, size = 1, dead = false) {
  const base = { x: x * cell, y: .06, z: z * cell, ry: random() * 6, scale: size }
  stage.footprints.push({ x, z, width: .26, depth: .26, strength: .85, round: true })
  stage.props.at(base, () => {
    const bark = dead ? 0x6d6355 : 0x5b4635
    stage.props.cylinder(.11, .2, 1.15, bark, 0, 0, 0, { sides: 8, rz: .05 })
    stage.props.cylinder(.08, .115, .9, bark, -.055, 1.1, 0, { sides: 7, rz: -.12, rx: .08 })
    for (let root = 0; root < 5; root++) {
      stage.props.cylinder(.02, .085, .42, bark, Math.cos(root * 1.26) * .16, .02, Math.sin(root * 1.26) * .16, { sides: 5, ry: -root * 1.26, rz: -1.05 })
    }
    for (let branch = 0; branch < 6; branch++) {
      const angle = branch * 1.05 + random() * .5
      const reach = random.range(.7, 1.25)
      stage.props.cylinder(.018, .062, reach, bark, 0, 1.25 + branch * .13, 0, { sides: 5, ry: angle, rz: -.85 + branch * .08 })
      if (dead) for (const twist of [-.5, .5]) {
        stage.props.at({ y: 1.25 + branch * .13, ry: angle, rz: -.85 + branch * .08 }, () =>
          stage.props.cylinder(.008, .026, .5, bark, 0, reach * .7, 0, { sides: 4, rz: twist, ry: twist }))
      }
    }
  })
  if (dead) return
  stage.leaves.at(base, () => {
    const tints = random.chance(.3) ? [0x48462f, 0x5e583b, 0x746c48, 0x8a825a] : greens
    const crowns = 8
    for (let index = 0; index < crowns; index++) {
      const angle = index * 2.4 + random() * .6
      const reach = index === 0 ? 0 : random.range(.55, .98)
      const height = 2.75 - reach * .55 + random.range(-.2, .3)
      cluster(stage.leaves, random, Math.cos(angle) * reach, height, Math.sin(angle) * reach, random.range(.44, .62), 125, .195, tints, .55)
    }
  })
}

export function drawBush(stage: Stage, random: Random, x: number, z: number, size = 1) {
  stage.footprints.push({ x, z, width: .3 * size, depth: .3 * size, strength: .75, round: true })
  stage.leaves.at({ x: x * cell, y: .05, z: z * cell, ry: random() * 6, scale: size }, () => {
    const tints = random.chance(.25) ? dry : greens
    for (const [dx, dy, dz, radius] of [[0, .3, 0, .36], [.32, .2, .1, .25], [-.28, .22, .14, .28], [.04, .2, -.27, .25]]) {
      cluster(stage.leaves, random, dx, dy, dz, radius, 48, .16, tints, .2)
    }
  })
}

type Hedge = { x: number; z: number; width: number; depth: number }

/** Haie taillée puis abandonnée : cœur sombre, feuilles serrées, sommet inégal d’un segment à l’autre. */
export function drawHedge(stage: Stage, random: Random, { x, z, width, depth }: Hedge) {
  const alongX = width > depth
  const length = Math.max(width, depth) * cell
  stage.footprints.push({ x, z, width: alongX ? width : .2, depth: alongX ? .2 : depth, strength: .82 })
  const rise = (offset: number) => {
    const place = (alongX ? x : z) * cell + offset
    return .9 + .09 * Math.sin(place * 1.9 + (alongX ? z : x)) + .05 * Math.sin(place * 4.7)
  }
  stage.leaves.at({ x: x * cell, y: .06, z: z * cell, ry: alongX ? 0 : -Math.PI / 2 }, () => {
    const parts = Math.max(1, Math.round(length / .65))
    for (let part = 0; part < parts; part++) {
      const offset = ((part + .5) / parts - .5) * length
      stage.leaves.box(length / parts + .02, rise(offset) - .1, .33, 0x2f3b22, offset, 0, 0, { look: swaying(0), bevel: .05 })
    }
    const count = Math.round(length * 84)
    for (let index = 0; index < count; index++) {
      const offset = (random() - .5) * length
      const top = rise(offset)
      const place = random()
      const side = random.pick([-1, 1])
      const height = place < .42 ? top : .08 + random() * (top - .1)
      const across = place < .42 ? random.range(-.2, .2) : side * random.range(.17, .235)
      const facing = place < .42 ? new T.Vector3(across * 1.6, 1, random.range(-.2, .2)) : new T.Vector3(random.range(-.3, .3), .45, side)
      const point = new T.Vector3(offset, height + random.range(-.05, .06), across)
      const shade = Math.min(greens.length - 1, Math.max(0, Math.round(height / top * 3.4 + random.range(-1, .8))))
      leaf(stage.leaves, random, point, facing.normalize(), random.range(.12, .2), random.chance(.05) ? random.pick(dry) : greens[shade], .06)
    }
  })
}

/** Lierre accroché à un mur : le repère courant regarde vers l’extérieur du mur. */
export function drawIvy(stage: Stage, random: Random, x: number, reach: number, height: number, z: number) {
  for (let index = 0; index < reach * 130; index++) {
    const offset = (random() + random() - 1) * reach
    const up = random() * height * (1 - Math.abs(offset / reach) * .75)
    const over = up > height * .93
    const facing = new T.Vector3(random.range(-.4, .4), over ? 1 : .4, over ? .1 : 1).normalize()
    leaf(stage.leaves, random, new T.Vector3(x + offset, up, z + (over ? -random() * .25 : random() * .06)), facing, random.range(.09, .16), random.pick(theme().climbers), .03)
  }
}

/** Touffe d’herbe sèche faite de quelques brins fins. */
export function drawTuft(stage: Stage, random: Random, x: number, z: number, size: number) {
  const point = new T.Vector3()
  const tints = random.chance(.55) ? greens : dry
  for (let blade = 0; blade < 7; blade++) {
    const angle = random() * Math.PI * 2
    const height = size * random.range(.6, 1.2)
    const lean = new T.Vector3(Math.cos(angle) * .45, 1, Math.sin(angle) * .45).normalize()
    point.set(x * cell + Math.cos(angle) * size * .22, .06 + height * .42, z * cell + Math.sin(angle) * size * .22)
    const across = new T.Vector3(-Math.sin(angle), 0, Math.cos(angle)).multiplyScalar(size * .075)
    stage.grass.leaf(point, new T.Vector3(lean.x * .5, 1, lean.z * .5).normalize(), across, lean.multiplyScalar(height * .55), random.pick(tints), swaying(.25))
  }
}
