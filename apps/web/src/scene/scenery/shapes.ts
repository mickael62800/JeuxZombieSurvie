import * as T from 'three'
import { stuffCode, type Stuff } from './materials'

/** Rugosité, métal, lumière propre (0 à 1) et phase de grésillement (0 = stable). */
export type Look = readonly [number, number, number, number]

export const looks = {
  matte: [.86, 0, 0, 0],
  satin: [.55, .05, 0, 0],
  metal: [.42, .75, 0, 0],
  rust: [.88, .25, 0, 0],
  glass: [.08, .35, 0, 0],
  rubber: [.95, 0, 0, 0],
  carpaint: [.5, .12, 0, stuffCode('carrosserie')],
  armor: [.46, .3, 0, stuffCode('blindage')],
  fabric: [.95, 0, 0, stuffCode('tissu')],
  leather: [.62, 0, 0, stuffCode('cuir')],
  stone: [.86, 0, 0, stuffCode('pierre')],
  concrete: [.9, 0, 0, stuffCode('béton')],
  rubble: [.95, 0, 0, stuffCode('gravats')],
} satisfies Record<string, Look>

/** Pièces reconnues à leur teinte, quand le dessin ne précise pas leur matière. */
const byTint = new Map<number, Stuff>([
  ...[0x6e4f35, 0x4d3828, 0x6e4a30, 0x6b4a32, 0x352a24, 0x5c412c, 0x583a28, 0x75523a, 0x6e5a34, 0x5e4230, 0x4a3326, 0x7a573b, 0x6b4a34, 0x7a5e41].map(tint => [tint, 'bois'] as const),
  ...[0x3f6f70, 0x4a7c7c, 0x4f8081, 0x7a7565, 0x2b6f86, 0x357f95, 0x3f8ba0].map(tint => [tint, 'bois peint'] as const),
  ...[0x5b4635, 0x6d6355].map(tint => [tint, 'écorce'] as const),
  ...[0xa39c8b, 0x567f7e, 0xb0a996, 0x4e6a73, 0x7a4b45, 0x7e7564, 0x77705a, 0x85846f, 0x8b8a7c].map(tint => [tint, 'tissu'] as const),
  ...[0x5a3f34, 0x2f2622].map(tint => [tint, 'cuir'] as const),
  ...[0x9f917b, 0x7d766a, 0x8f8674, 0x77716a, 0x6a665f, 0x827b6f].map(tint => [tint, 'pierre'] as const),
  ...[0x827d73, 0x5e5b55, 0x6b6760, 0x55524d].map(tint => [tint, 'béton'] as const),
])
const grained = new Set<Stuff>(['bois', 'bois peint', 'écorce'])

/** Matière d’une pièce sans lumière propre, lue par le nuanceur dans `look.w`. */
function stuffOf(tint: number, look: Look, fibre: number) {
  const [rough, metal, light, phase] = look
  if (light || phase) return phase
  if (rough < .2 || look === looks.rubber) return 0
  if (look === looks.rust) return stuffCode('rouille')
  const stuff = byTint.get(tint) ?? (metal > .02 ? 'tôle' : 'peinture')
  return stuffCode(stuff, grained.has(stuff) ? fibre + 1 : 0)
}

export const glow = (strength: number, phase = 0): Look => [.6, 0, strength, phase]

export type Pose = {
  rx?: number
  ry?: number
  rz?: number
  look?: Look
  bevel?: number
  sides?: number
}

export type Place = { x?: number; y?: number; z?: number; rx?: number; ry?: number; rz?: number; scale?: number }

const shapes = new Map<string, T.BufferGeometry>()
function shape(key: string, build: () => T.BufferGeometry) {
  let result = shapes.get(key)
  if (!result) {
    result = build()
    shapes.set(key, result)
  }
  return result
}

/** Bloc aux arêtes chanfreinées : les normales restent celles des faces, ce qui arrondit la lumière sur les bords. */
function bevelledBox(w: number, h: number, d: number, bevel: number) {
  const half = [w / 2, h / 2, d / 2]
  const cut = Math.min(bevel, half[0] * .9, half[1] * .9, half[2] * .9)
  const positions: number[] = []
  const normals: number[] = []
  const indices: number[] = []
  const corner = (axis: number, sx: number, sy: number, sz: number) =>
    ((sx > 0 ? 4 : 0) + (sy > 0 ? 2 : 0) + (sz > 0 ? 1 : 0)) * 3 + axis
  const signs = [-1, 1]
  for (const sx of signs) for (const sy of signs) for (const sz of signs) for (let axis = 0; axis < 3; axis++) {
    const sign = [sx, sy, sz]
    for (let index = 0; index < 3; index++) {
      positions.push(sign[index] * (half[index] - (index === axis ? 0 : cut)))
      normals.push(index === axis ? sign[index] : 0)
    }
  }
  const point = (index: number) => new T.Vector3().fromArray(positions, index * 3)
  function triangle(a: number, b: number, c: number) {
    const pa = point(a)
    const facing = point(b).sub(pa).cross(point(c).sub(pa))
    const outward = pa.clone().add(point(b)).add(point(c))
    if (facing.dot(outward) >= 0) indices.push(a, b, c)
    else indices.push(a, c, b)
  }
  const quad = (a: number, b: number, c: number, e: number) => { triangle(a, b, c); triangle(b, e, c) }
  for (const s of signs) {
    quad(corner(0, s, -1, -1), corner(0, s, 1, -1), corner(0, s, -1, 1), corner(0, s, 1, 1))
    quad(corner(1, -1, s, -1), corner(1, 1, s, -1), corner(1, -1, s, 1), corner(1, 1, s, 1))
    quad(corner(2, -1, -1, s), corner(2, 1, -1, s), corner(2, -1, 1, s), corner(2, 1, 1, s))
  }
  for (const a of signs) for (const b of signs) {
    quad(corner(0, a, b, -1), corner(1, a, b, -1), corner(0, a, b, 1), corner(1, a, b, 1))
    quad(corner(0, a, -1, b), corner(2, a, -1, b), corner(0, a, 1, b), corner(2, a, 1, b))
    quad(corner(1, -1, a, b), corner(2, -1, a, b), corner(1, 1, a, b), corner(2, 1, a, b))
    for (const c of signs) triangle(corner(0, a, b, c), corner(1, a, b, c), corner(2, a, b, c))
  }
  const result = new T.BufferGeometry()
  result.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
  result.setAttribute('normal', new T.Float32BufferAttribute(normals, 3))
  result.setIndex(indices)
  return result
}

/** Rassemble des centaines de pièces en un seul maillage, dessiné en un seul appel. */
export function createAssembly() {
  let capacity = 1 << 15
  let position = new Float32Array(capacity * 3)
  let normal = new Int8Array(capacity * 4)
  let color = new Float32Array(capacity * 3)
  let look = new Uint8Array(capacity * 4)
  let index = new Uint32Array(capacity * 3)
  let vertices = 0
  let indices = 0
  const stack = [new T.Matrix4()]
  const local = new T.Matrix4()
  const world = new T.Matrix4()
  const offset = new T.Matrix4()
  const rotation = new T.Euler()
  const normals = new T.Matrix3()
  const vector = new T.Vector3()
  const paint = new T.Color()
  /** Une entrée par pièce posée : début de ses sommets et de ses triangles. */
  const pieces: { vertex: number; index: number }[] = []

  function reserve(moreVertices: number, moreIndices: number) {
    if (vertices + moreVertices > capacity) {
      while (vertices + moreVertices > capacity) capacity *= 2
      const grow = <Data extends Float32Array | Int8Array | Uint8Array>(from: Data, to: Data) => { to.set(from); return to }
      position = grow(position, new Float32Array(capacity * 3))
      normal = grow(normal, new Int8Array(capacity * 4))
      color = grow(color, new Float32Array(capacity * 3))
      look = grow(look, new Uint8Array(capacity * 4))
    }
    if (indices + moreIndices > index.length) {
      const next = new Uint32Array(Math.max(index.length * 2, indices + moreIndices))
      next.set(index)
      index = next
    }
  }

  function add(geometry: T.BufferGeometry, tint: number, matrix: T.Matrix4, aspect: Look = looks.matte) {
    const points = geometry.getAttribute('position')
    const facings = geometry.getAttribute('normal')
    const order = geometry.getIndex()
    const count = order ? order.count : points.count
    reserve(points.count, count)
    pieces.push({ vertex: vertices, index: indices })
    world.multiplyMatrices(stack[stack.length - 1], matrix)
    normals.getNormalMatrix(world)
    paint.set(tint)
    // Le fil du bois suit la plus grande longueur de la pièce, une fois posée.
    geometry.boundingBox ?? geometry.computeBoundingBox()
    const extent = geometry.boundingBox!.getSize(vector).toArray()
    const longest = extent.indexOf(Math.max(...extent)) * 4
    const run = [0, 1, 2].map(axis => Math.abs(world.elements[longest + axis]))
    const stuff = stuffOf(tint, aspect, run.indexOf(Math.max(...run)))
    for (let step = 0; step < points.count; step++) {
      const at = vertices + step
      vector.fromBufferAttribute(points, step).applyMatrix4(world).toArray(position, at * 3)
      vector.fromBufferAttribute(facings, step).applyMatrix3(normals).normalize()
      normal[at * 4] = Math.round(vector.x * 127)
      normal[at * 4 + 1] = Math.round(vector.y * 127)
      normal[at * 4 + 2] = Math.round(vector.z * 127)
      paint.toArray(color, at * 3)
      for (let channel = 0; channel < 4; channel++) look[at * 4 + channel] = Math.round((channel === 3 ? stuff : aspect[channel]) * 255)
    }
    for (let step = 0; step < count; step++) index[indices + step] = vertices + (order ? order.getX(step) : step)
    vertices += points.count
    indices += count
  }

  /** Pose une forme par sa base : `y` est le dessous de la pièce, les rotations tournent autour de ce point. */
  function put(geometry: T.BufferGeometry, tint: number, x: number, y: number, z: number, lift: number, pose: Pose = {}) {
    local.makeRotationFromEuler(rotation.set(pose.rx ?? 0, pose.ry ?? 0, pose.rz ?? 0, 'YXZ')).setPosition(x, y, z)
    if (lift) local.multiply(offset.makeTranslation(0, lift, 0))
    add(geometry, tint, local, pose.look)
  }

  const key = (...values: number[]) => values.map(value => value.toFixed(3)).join('_')

  /** Feuille en losange : elle garde la normale du bouquet, d’où une lumière douce sur l’ensemble. */
  function leaf(center: T.Vector3, facing: T.Vector3, across: T.Vector3, along: T.Vector3, tint: number, aspect: Look) {
    reserve(4, 6)
    pieces.push({ vertex: vertices, index: indices })
    world.copy(stack[stack.length - 1])
    paint.set(tint)
    const corners = [[-1, 0], [0, -1], [1, 0], [0, 1]]
    for (const [side, up] of corners) {
      vector.copy(center).addScaledVector(across, side).addScaledVector(along, up).applyMatrix4(world).toArray(position, vertices * 3)
      vector.copy(facing).transformDirection(world)
      normal[vertices * 4] = Math.round(vector.x * 127)
      normal[vertices * 4 + 1] = Math.round(vector.y * 127)
      normal[vertices * 4 + 2] = Math.round(vector.z * 127)
      paint.toArray(color, vertices * 3)
      // Place du sommet dans la feuille, pour y dessiner les nervures.
      look.set([aspect[0], (side + 1) / 2, (up + 1) / 2, aspect[3]].map(value => Math.round(value * 255)), vertices * 4)
      vertices++
    }
    index.set([vertices - 4, vertices - 3, vertices - 2, vertices - 4, vertices - 2, vertices - 1], indices)
    indices += 6
  }

  function gather(chosen: number[]) {
    const span = (piece: number) => {
      const next = pieces[piece + 1] ?? { vertex: vertices, index: indices }
      return { ...pieces[piece], vertexEnd: next.vertex, indexEnd: next.index }
    }
    const spans = chosen.map(span)
    const vertexCount = spans.reduce((sum, { vertex, vertexEnd }) => sum + vertexEnd - vertex, 0)
    const indexCount = spans.reduce((sum, entry) => sum + entry.indexEnd - entry.index, 0)
    const positions = new Float32Array(vertexCount * 3)
    const facings = new Int8Array(vertexCount * 4)
    const colors = new Float32Array(vertexCount * 3)
    const looksOf = new Uint8Array(vertexCount * 4)
    const order = vertexCount > 65535 ? new Uint32Array(indexCount) : new Uint16Array(indexCount)
    let vertexAt = 0
    let indexAt = 0
    for (const { vertex, vertexEnd, index: first, indexEnd } of spans) {
      positions.set(position.subarray(vertex * 3, vertexEnd * 3), vertexAt * 3)
      facings.set(normal.subarray(vertex * 4, vertexEnd * 4), vertexAt * 4)
      colors.set(color.subarray(vertex * 3, vertexEnd * 3), vertexAt * 3)
      looksOf.set(look.subarray(vertex * 4, vertexEnd * 4), vertexAt * 4)
      for (let step = first; step < indexEnd; step++) order[indexAt++] = index[step] - vertex + vertexAt
      vertexAt += vertexEnd - vertex
    }
    const geometry = new T.BufferGeometry()
    geometry.setAttribute('position', new T.BufferAttribute(positions, 3))
    geometry.setAttribute('normal', new T.BufferAttribute(facings, 4, true))
    geometry.setAttribute('color', new T.BufferAttribute(colors, 3))
    geometry.setAttribute('look', new T.BufferAttribute(looksOf, 4, true))
    geometry.setIndex(new T.BufferAttribute(order, 1))
    return geometry
  }

  return {
    add,
    put,
    leaf,
    /** Déplace le repère courant le temps d’un dessin. */
    at(place: Place, draw: () => void) {
      const next = new T.Matrix4().makeRotationFromEuler(new T.Euler(place.rx ?? 0, place.ry ?? 0, place.rz ?? 0, 'YXZ'))
      next.scale(new T.Vector3().setScalar(place.scale ?? 1)).setPosition(place.x ?? 0, place.y ?? 0, place.z ?? 0)
      stack.push(stack[stack.length - 1].clone().multiply(next))
      draw()
      stack.pop()
    },
    box(w: number, h: number, d: number, tint: number, x: number, y: number, z: number, pose: Pose = {}) {
      const bevel = pose.bevel ?? Math.min(.035, Math.min(w, h, d) * .22)
      const geometry = shape('b' + key(w, h, d, bevel), () =>
        bevel ? bevelledBox(w, h, d, bevel) : new T.BoxGeometry(w, h, d))
      put(geometry, tint, x, y, z, h / 2, pose)
    },
    cylinder(top: number, bottom: number, h: number, tint: number, x: number, y: number, z: number, pose: Pose = {}) {
      const sides = pose.sides ?? 12
      put(shape('c' + key(top, bottom, h, sides), () => new T.CylinderGeometry(top, bottom, h, sides)), tint, x, y, z, h / 2, pose)
    },
    ball(radius: number, tint: number, x: number, y: number, z: number, pose: Pose = {}) {
      const detail = pose.sides ?? 1
      put(shape('s' + key(radius, detail), () => new T.IcosahedronGeometry(radius, detail)), tint, x, y, z, 0, pose)
    },
    ring(radius: number, tube: number, tint: number, x: number, y: number, z: number, pose: Pose = {}) {
      const sides = pose.sides ?? 20
      put(shape('t' + key(radius, tube, sides), () => new T.TorusGeometry(radius, tube, 8, sides)), tint, x, y, z, 0, pose)
    },
    /** Profil tourné autour de l’axe vertical : [rayon, hauteur]… */
    lathe(name: string, profile: [number, number][], tint: number, x: number, y: number, z: number, pose: Pose = {}) {
      const geometry = shape('l' + name, () =>
        new T.LatheGeometry(profile.map(([radius, height]) => new T.Vector2(radius, height)), pose.sides ?? 20))
      put(geometry, tint, x, y, z, 0, pose)
    },
    /** Silhouette [x, y] épaissie selon z, centrée, aux bords arrondis. */
    slab(name: string, outline: [number, number][], depth: number, tint: number, x: number, y: number, z: number, pose: Pose = {}) {
      const bevel = pose.bevel ?? .03
      const geometry = shape('e' + name + key(depth, bevel), () => {
        const extruded = new T.ExtrudeGeometry(new T.Shape(outline.map(([px, py]) => new T.Vector2(px, py))), {
          depth: depth - bevel * 2, bevelEnabled: bevel > 0, bevelSize: bevel, bevelThickness: bevel, bevelSegments: 1, bevelOffset: -bevel,
        })
        extruded.translate(0, 0, -(depth - bevel * 2) / 2)
        return extruded
      })
      put(geometry, tint, x, y, z, 0, pose)
    },
    /** Câble ou tuyau passant par une suite de points. */
    cable(points: [number, number, number][], radius: number, tint: number, pose: Pose = {}) {
      const curve = new T.CatmullRomCurve3(points.map(point => new T.Vector3(...point)))
      const tube = new T.TubeGeometry(curve, points.length * 5, radius, 5)
      add(tube, tint, local.identity(), pose.look ?? looks.rubber)
    },
    get triangles() { return indices / 3 },
    build: () => gather(pieces.map((_, piece) => piece)),
    /** Pose tout l’assemblage sur un relief : chaque sommet monte de la hauteur du sol sous lui. */
    lift(heightAt: (x: number, z: number) => number) {
      for (let at = 0; at < vertices * 3; at += 3) position[at + 1] += heightAt(position[at], position[at + 2])
    },
    /** Même assemblage découpé en carrés de `size` : ceux qui sont hors de la vue ou de la lumière ne sont pas dessinés. */
    buildChunks(size: number) {
      const chunks = new Map<string, number[]>()
      pieces.forEach(({ vertex }, piece) => {
        const id = Math.floor(position[vertex * 3] / size) + ',' + Math.floor(position[vertex * 3 + 2] / size)
        const chunk = chunks.get(id)
        if (chunk) chunk.push(piece)
        else chunks.set(id, [piece])
      })
      return [...chunks.values()].map(gather)
    },
  }
}

export type Assembly = ReturnType<typeof createAssembly>
