import * as T from 'three'
import type { BoardTile } from '../../board/types'
import { commonShader, type SharedUniforms } from '../scenery/materials'
import { createRandom } from '../scenery/random'
import { createAssembly, looks, type Assembly } from '../scenery/shapes'
import { cell, setDown, type Stage } from '../scenery/stage'
import { drawCable, drawCharger, drawConcreteBlock, drawRobotScrap } from './streetProps'
import { tyre } from './furniture'

const violet = 0x7a3cf0
const steel = 0x3d4a50
const plate = 0x4e5c62
const reach = .36 * cell

/** Trappe technique affleurante : on marche dessus, rien ne dépasse de plus de quatre centièmes. */
function drawHatch({ props: k, footprints }: Stage, { x, z }: BoardTile, turn: number) {
  footprints.push({ x, z, width: .76, depth: .76, strength: .8, round: true })
  k.at({ x: x * cell, y: .062, z: z * cell, ry: turn }, () => {
    k.lathe('trappe', [[.0, .012], [.7, .012], [.72, .026], [.92, .03], [.95, .0]], steel, 0, 0, 0, { sides: 40, look: looks.metal })
    for (const side of [-1, 1]) {
      const leaf = Array.from({ length: 15 }, (_, step): [number, number] => {
        const angle = -Math.PI / 2 + .07 + step / 14 * (Math.PI - .14)
        return [side * (Math.cos(angle) * .66 + .015), Math.sin(angle) * .66]
      })
      k.slab('battant' + side, leaf, .02, plate, 0, .024, 0, { rx: -Math.PI / 2, look: looks.metal, bevel: .006 })
      for (let rib = 0; rib < 4; rib++) k.box(.36 - Math.abs(rib - 1.5) * .06, .008, .035, 0x66767c, side * .3, .03, -.3 + rib * .2, { bevel: 0, look: looks.metal })
      k.box(.05, .012, .16, 0x23292c, side * .08, .03, 0, { bevel: 0, look: looks.metal })
    }
    for (let bolt = 0; bolt < 16; bolt++) k.cylinder(.028, .028, .012, 0x7b888c, Math.cos(bolt * .3927) * .82, .026, Math.sin(bolt * .3927) * .82, { sides: 6, look: looks.metal })
  })
}

/** Façade d’atelier éventrée, derrière le bord ouest. */
function drawTornShutter(stage: Stage, lamps: Assembly, { x, z }: BoardTile) {
  const { props: k, walls } = stage
  const random = createRandom('rideau')
  const edge = x - .5 - .17
  setDown(stage, edge, z, Math.PI / 2, [3.6, .5], () => lamps.at({ x: edge * cell, y: .065, z: z * cell, ry: Math.PI / 2 }, () => {
    for (const side of [-1, 1]) {
      walls.box(.62, 3, .5, 0x7a857f, side * 1.5, 0, 0, { look: [.9, 0, .42, 0], bevel: .03 })
      k.box(.16, 2.5, .3, steel, side * 1.13, 0, .1, { look: looks.metal })
    }
    walls.box(3.62, .62, .5, 0x7a857f, 0, 2.5, 0, { look: [.9, 0, .5, 0], bevel: .03 })
    walls.box(3.8, .1, .62, 0x9f917b, 0, 3.1, 0, { look: [.9, 0, 0, 0], bevel: .03 })
    k.box(2.3, .34, .42, 0x59666b, 0, 2.2, .06, { look: looks.metal, bevel: .08 })
    k.box(2.12, 2.2, .06, 0x0d0a14, 0, 0, -.2, { bevel: 0 })
    // Lames du rideau : intactes en haut, tordues vers la rue autour du trou.
    for (let row = 0; row < 11; row++) {
      const y = .06 + row * .195
      const hole = Math.max(0, .86 - Math.abs(row - 3.6) * .13)
      for (const side of [-1, 1]) {
        const width = 1.05 - hole
        if (width < .1) continue
        k.box(width, .17, .035, row % 3 ? 0x6a787c : 0x5d6a6e, side * (1.05 - width / 2), y, .08 + hole * .16, { look: looks.metal, ry: side * -hole * .75, rz: side * random.range(-.04, .04) * (1 + hole), bevel: .008 })
      }
    }
    for (let shard = 0; shard < 6; shard++) k.box(random.range(.25, .5), .02, .15, 0x6a787c, random.range(-1, 1), .01, random.range(.35, .5), { look: looks.metal, ry: random() * 3, rz: random.range(-.1, .1) })
    for (const side of [-.5, .15, .6]) k.cable([[side, 2.1, .1], [side + .1, 1.3, .22], [side - .05, .7, .2], [side + .1, .3, .3]], .022, 0x23262a)
    k.box(.5, .16, .1, 0x23292b, -.7, 2.62, .28, { look: looks.satin })
    lamps.box(.4, .07, .02, violet, -.7, 2.665, .34, { bevel: 0 })
  }), {}, .9)
}

/** Rangée de bornes basses derrière le bord est : elle ne cache rien au plateau. */
function drawChargingRow(stage: Stage, lamps: Assembly, { x, z }: BoardTile) {
  const k = stage.props
  const edge = x + .5 + .2
  setDown(stage, edge, z, 0, [.7, 3.1], () => lamps.at({ x: edge * cell, y: .065, z: z * cell }, () => {
    k.box(.72, .12, 3.1, 0x5b6466, 0, 0, 0, { look: looks.metal })
    for (const dz of [-1.15, -.38, .38, 1.15]) {
      k.box(.34, .7, .46, 0x4a5558, .08, .1, dz, { look: looks.satin, bevel: .05 })
      k.box(.03, .3, .3, 0x12181a, -.1, .4, dz, { look: looks.glass, bevel: .01 })
      lamps.box(.03, .03, .3, violet, -.105, .28, dz, { bevel: 0 })
      k.cable([[-.1, .24, dz + .1], [-.3, .13, dz + .16], [-.52, .05, dz + .05], [-.8, .05, dz * .6]], .022, 0x2e3033)
    }
    k.box(.12, .16, 3.2, 0x39464b, .3, .78, 0, { look: looks.metal })
  }), {}, .9)
}

/** Sas de livraison enterré derrière le bord sud, garde-corps bas. */
function drawFreightLift(stage: Stage, lamps: Assembly, { x, z }: BoardTile) {
  const k = stage.props
  const edge = z + .5 + .3
  setDown(stage, x, edge, 0, [3.1, 1.3], () => lamps.at({ x: x * cell, y: .065, z: edge * cell }, () => {
    k.box(2.5, .05, 1.1, 0x110d18, 0, 0, 0, { bevel: 0 })
    for (let step = 0; step < 4; step++) lamps.box(2.4, .02, .05, violet, 0, .05, -.42 + step * .27, { bevel: 0 })
    for (const side of [-1, 1]) {
      k.box(.28, .34, 1.3, 0x67706f, side * 1.42, 0, 0)
      for (const dz of [-.55, .55]) k.box(.07, .82, .07, steel, side * 1.42, 0, dz, { look: looks.metal })
      for (const y of [.52, .78]) k.box(.05, .05, 1.2, steel, side * 1.42, y, 0, { look: looks.metal })
    }
    k.box(3.1, .3, .22, 0x67706f, 0, 0, .66)
    k.box(3, .05, .05, steel, 0, .74, .66, { look: looks.metal })
    for (const px of [-1.4, -.5, .5, 1.4]) k.box(.06, .72, .06, steel, px, .04, .66, { look: looks.metal })
    for (const side of [-.6, .6]) k.box(1.08, .04, .5, plate, side, .3, .3, { rx: -.6, look: looks.metal })
  }), {}, .9)
}

const vertexShader = 'varying vec2 vSpot; varying vec3 vShape; void main() { vSpot = uv; vShape = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }'

function lightMesh(geometry: T.BufferGeometry, shared: SharedUniforms, charge: { value: number }, life: { value: number }, fragment: string) {
  const mesh = new T.Mesh(geometry, new T.ShaderMaterial({
    uniforms: { ...shared, charge, life }, vertexShader, transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending,
    fragmentShader: `${commonShader}\nuniform float charge;\nuniform float life;\nvarying vec2 vSpot;\nvarying vec3 vShape;\nvoid main() {${fragment}}`,
  }))
  mesh.renderOrder = 3
  return mesh
}

/** Voyants d’un seul ton que l’on peut éteindre, à part du décor fusionné. */
function lampMesh(lamps: Assembly, color: number) {
  const vivid = new T.Color(color)
  const material = new T.MeshBasicMaterial()
  const setPower = (power: number) => { material.color.copy(vivid).multiplyScalar(.04 + 2.4 * power) }
  setPower(1)
  return { mesh: new T.Mesh(lamps.build(), material), setPower }
}

/** Accès des robots : la structure est fixe, seule la lumière dit si une réserve attend. */
export function createPortal(stage: Stage, scene: T.Scene, shared: SharedUniforms, tile: BoardTile, bounds: { west: number; east: number }) {
  const random = createRandom(tile.cell.id)
  const lamps = createAssembly()
  const west = tile.x === bounds.west
  const east = tile.x === bounds.east
  drawHatch(stage, tile, west ? Math.PI / 2 : east ? Math.PI / 2 : 0)
  if (west) drawTornShutter(stage, lamps, tile)
  else if (east) drawChargingRow(stage, lamps, tile)
  else drawFreightLift(stage, lamps, tile)
  const inward = west ? 1 : -1
  if (west || east) {
    drawCable(stage.props, random, tile.x + inward * .3, tile.z + .43, 1.1, true)
    drawRobotScrap(stage, random, tile.x + inward * .36, tile.z - .41)
  } else {
    drawCable(stage.props, random, tile.x + .43, tile.z - .3, 1.1, false)
    drawRobotScrap(stage, random, tile.x - .41, tile.z - .34)
  }

  const charge = { value: 0 }
  const life = { value: 1 }
  const lampLight = lampMesh(lamps, violet)
  scene.add(lampLight.mesh)
  const [x, z] = [tile.x * cell, tile.z * cell]
  const disc = lightMesh(new T.PlaneGeometry(reach * 2.7, reach * 2.7).rotateX(-Math.PI / 2), shared, charge, life, /* glsl */`
    vec2 spot = (vSpot - .5) * 2.7;
    float away = length(spot);
    float angle = atan(spot.y, spot.x);
    float level = .3 + .7 * charge;
    float rim = smoothstep(.045, .0, abs(away - 1.));
    float beads = smoothstep(.35, .5, abs(fract(angle * 3.8197 + time * .35) - .5));
    float arc = smoothstep(.035, .0, abs(away - .82)) * smoothstep(.1, .9, fract(angle / 6.2832 - time * .22)) ;
    float seam = smoothstep(.05, .0, abs(spot.x)) * step(away, .7);
    float wave = smoothstep(.05, .0, abs(away - fract(time * .4) * .95)) * charge * .5;
    float fog = pow(max(0., 1. - away / 1.35), 1.6) * (.75 + .25 * sin(time * 2.4));
    vec3 color = vec3(.36, .1, 1.) * (rim * (.7 + beads) * 1.5 + fog * (.1 + charge * .75)) * level;
    color += vec3(.75, .35, 1.) * (arc * 1.6 + seam * 2.2 + wave) * level * (.25 + .9 * charge);
    gl_FragColor = vec4(color * 1.35 * life, 1.);`)
  disc.position.set(x, .118, z)
  const veil = lightMesh(new T.CylinderGeometry(reach * .98, reach * .98, 1.9, 48, 1, true), shared, charge, life, /* glsl */`
    float height = vSpot.y;
    float bands = .55 + .45 * sin(height * 46. - time * 5.);
    float threads = texture2D(noiseMap, vec2(vSpot.x * 2., height * .12 - time * .09)).r;
    float shape = pow(clamp(1. - height, 0., 1.), 2.4) * (.35 + bands * .4) * smoothstep(.36, .75, threads);
    gl_FragColor = vec4(mix(vec3(.3, .08, 1.), vec3(.8, .4, 1.), threads) * shape * (.05 + charge * .85) * life, 1.);`)
  veil.position.set(x, 1.05, z)
  scene.add(disc, veil)
  const source = { x, y: .9, z, color: 0x8a4dff, power: 6, phase: 0 }
  stage.lights.push(source)

  let goal = 0
  let alive = 1
  return {
    /** Un portail saboté s’éteint pour de bon : ni lueur, ni voyant. */
    setReserve(reserve: number, closed = false) {
      goal = reserve > 0 && !closed ? 1 : 0
      alive = closed ? 0 : 1
    },
    update(delta: number) {
      const ease = 1 - Math.exp(-delta / 420)
      charge.value += (goal - charge.value) * ease
      life.value += (alive - life.value) * ease
      source.power = (6 + 24 * charge.value) * life.value
      lampLight.setPower(life.value)
    },
  }
}

/** Sortie : barrage tenu par des humains, barrière levée, lanternes vertes et chevrons qui avancent. */
export function createExit(stage: Stage, scene: T.Scene, shared: SharedUniforms, tile: BoardTile) {
  const k = stage.props
  const green = 0x5cf0a0
  const lamps = createAssembly()
  const edge = tile.z + .5 + .16
  for (const side of [-1, 1]) {
    drawConcreteBlock(stage, tile.x + side * .72, edge, 0, 1.5)
    setDown(stage, tile.x + side * .4, edge, 0, [.3, .3], () => {
      k.cylinder(.05, .07, 1.35, 0x3a4346, 0, 0, 0, { sides: 8, look: looks.satin })
      k.cylinder(.1, .1, .04, 0x2a3032, 0, 1.32, 0, { sides: 12, look: looks.metal })
      k.cylinder(.03, .11, .08, 0x2a3032, 0, 1.56, 0, { sides: 12, look: looks.metal })
    })
    lamps.cylinder(.075, .085, .2, green, (tile.x + side * .4) * cell, 1.425, edge * cell, { sides: 12 })
  }
  setDown(stage, tile.x - .47, edge + .03, 0, [.4, .4], () => {
    k.box(.3, .92, .3, 0x5e6b68, 0, 0, 0, { look: looks.satin })
    k.at({ y: .86, rz: 1.12 }, () => {
      for (let band = 0; band < 8; band++) k.box(.3, .09, .06, band % 2 ? 0x9c978a : 0x4f8a6b, .2 + band * .3, 0, 0, { bevel: 0 })
      k.box(.34, .22, .12, 0x3a4346, -.22, -.06, 0, { look: looks.metal })
    })
  })
  for (let bag = 0; bag < 12; bag++) {
    const side = bag % 2 ? 1 : -1
    k.box(.46, .18, .28, 0x77705a, (tile.x + side * 1.02) * cell + (bag >> 1) % 3 * .42 * side, .07 + Math.floor(bag / 6) * .16, (edge - .26) * cell, { ry: bag * .13 % .3, bevel: .07 })
  }
  k.at({ x: (tile.x + 1.42) * cell, y: .065, z: (edge + .1) * cell }, () => { tyre(k, 0, 0, 0); tyre(k, .04, .2, .02) })

  const charge = { value: 1 }
  const life = { value: 1 }
  const lampLight = lampMesh(lamps, green)
  const arrows = lightMesh(new T.PlaneGeometry(cell * .98, cell * .98).rotateX(-Math.PI / 2), shared, charge, life, /* glsl */`
    vec2 spot = vSpot - .5;
    float lane = smoothstep(.27, .25, abs(spot.x));
    float march = fract((spot.y - abs(spot.x) * .55) * 3.2 + time * .55);
    float chevron = smoothstep(.0, .08, march) * smoothstep(.42, .34, march) * lane;
    vec2 border = smoothstep(.4, .47, abs(spot)) * step(abs(spot), vec2(.485));
    float frame = max(border.x, border.y);
    float fade = .55 + .45 * smoothstep(.5, -.5, spot.y);
    gl_FragColor = vec4(vec3(.1, .95, .45) * (chevron * .8 * fade + frame * .5 + .07) * life, 1.);`)
  arrows.position.set(tile.x * cell, .12, tile.z * cell)
  const beam = lightMesh(new T.CylinderGeometry(cell * .42, cell * .42, 2.6, 40, 1, true), shared, charge, life, /* glsl */`
    float shape = pow(clamp(1. - vSpot.y, 0., 1.), 2.2) * (.6 + .4 * sin(vSpot.x * 75.4 + time * .7));
    gl_FragColor = vec4(vec3(.1, .9, .45) * shape * .3 * life, 1.);`)
  beam.position.set(tile.x * cell, 1.4, tile.z * cell)
  const halo = lightMesh(new T.PlaneGeometry(cell * 2.6, cell * 2).rotateX(-Math.PI / 2), shared, charge, life, /* glsl */`
    float reach = max(0., 1. - length(vSpot - .5) * 2.);
    gl_FragColor = vec4(vec3(.1, .85, .42) * reach * reach * .42 * life, 1.);`)
  halo.position.set(tile.x * cell, .125, edge * cell)
  scene.add(arrows, beam, halo, lampLight.mesh)
  const source = { x: tile.x * cell, y: 1.5, z: (tile.z + .4) * cell, color: green, power: 17, phase: 0 }
  stage.lights.push(source)
  drawCharger(stage, tile.x + .42, tile.z - .32, -Math.PI / 2)

  return {
    /** Certaines missions se gagnent sans évacuer : la sortie reste alors éteinte. */
    setOpen(open: boolean) {
      life.value = open ? 1 : 0
      source.power = 17 * life.value
      lampLight.setPower(life.value)
    },
  }
}

export type HoldState = { cell: string; rounds: number; progress: number; active: boolean }

/** Place à tenir : un repère discret, puis une balise dorée dont l’anneau se remplit à chaque manche tenue. */
export function createHoldBeacon(scene: T.Scene, shared: SharedUniforms) {
  const charge = { value: 0 }
  const life = { value: 0 }
  const disc = lightMesh(new T.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), shared, charge, life, /* glsl */`
    vec2 spot = (vSpot - .5) * 2.;
    float away = length(spot);
    float turn = fract(atan(spot.x, spot.y) / 6.2832);
    float rim = smoothstep(.02, .0, abs(away - .93));
    float gauge = smoothstep(.035, .02, abs(away - .82)) * (.16 + .84 * step(turn, charge));
    float sweep = smoothstep(.012, .0, abs(away - fract(time * .28) * .9)) * (1. - fract(time * .28));
    float fog = pow(max(0., 1. - away), 1.5) * .28;
    gl_FragColor = vec4(vec3(1.6, 1.12, .3) * (rim * 1.1 + gauge * 2.2 + (sweep * 1.4 + fog) * step(.5, life)) * life, 1.);`)
  const beam = lightMesh(new T.CylinderGeometry(.24, .4, 9, 24, 1, true), shared, charge, life, /* glsl */`
    float pulse = .75 + .25 * sin(vSpot.y * 26. - time * 6.);
    gl_FragColor = vec4(vec3(1., .7, .26) * pow(clamp(1. - vSpot.y, 0., 1.), 1.3) * smoothstep(0., .1, vSpot.y) * pulse * 1.3 * step(.5, life), 1.);`)
  disc.visible = beam.visible = false
  scene.add(disc, beam)
  return (tile: BoardTile | undefined, hold: HoldState | undefined) => {
    disc.visible = !!tile && !!hold
    beam.visible = disc.visible && !!hold?.active
    if (!tile || !hold) return
    disc.position.set(tile.x * cell, .128, tile.z * cell)
    disc.scale.setScalar(tile.span * cell * .47)
    beam.position.set(tile.x * cell, 6.9, tile.z * cell)
    life.value = hold.active ? 1 : .38
    charge.value = hold.progress / Math.max(1, hold.rounds)
  }
}
