import * as T from 'three'
import type { Figurine } from '../../board/types'
import type { MeshFactory } from '../meshFactory'

let stand: T.BufferGeometry | undefined
/** Socle de pierre sombre, bordé d’un anneau à la couleur du pion. */
function standShape() {
  if (stand) return stand.clone()
  const profile = [[0, .062], [.2, .064], [.285, .06], [.29, .078], [.335, .085], [.36, .07], [.385, .03], [.385, 0]]
  stand = new T.LatheGeometry(profile.reverse().map(([radius, height]) => new T.Vector2(radius, height)), 40)
  const tones = Array.from(stand.getAttribute('position').array as Float32Array)
  for (let at = 0; at < tones.length; at += 3) {
    const reach = Math.hypot(tones[at], tones[at + 2])
    const ring = reach > .287 && reach < .365 ? 1 : 0
    tones.fill(ring, at, at + 3)
  }
  stand.setAttribute('color', new T.Float32BufferAttribute(tones, 3))
  return stand.clone()
}
const standMaterials = new Map<number, T.MeshStandardMaterial>()
function standMaterial(tint: number) {
  let material = standMaterials.get(tint)
  if (!material) {
    material = new T.MeshStandardMaterial({ color: tint, vertexColors: true, roughness: .55 })
    material.onBeforeCompile = shader => {
      shader.vertexShader = 'varying vec2 vSpot;\n' + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = position.xz;')
      shader.fragmentShader = 'varying vec2 vSpot;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
        float ring = smoothstep(.4, .6, vColor.r);
        float grit = fract(sin(dot(floor(vSpot * 60.), vec2(12.9898, 78.233))) * 43758.5453);
        diffuseColor.rgb = mix(vec3(.075, .08, .082) * (.75 + .5 * grit), diffuseColor.rgb * 1.15, ring);`)
    }
    material.customProgramCacheKey = () => 'socle'
    standMaterials.set(tint, material)
  }
  return material
}

export function createFigurine({ box, mesh }: MeshFactory, kind: Figurine['kind'], tint = 0x46b6cf) {
  const robot = kind === 'robot'
  const piece = new T.Group()
  piece.rotation.y = robot ? -.36 : .44
  // Socle assombri : sous le soleil bas, la teinte pure virait au fluo.
  const base = new T.Color(tint).multiplyScalar(robot ? .5 : .72).getHex()
  const stand = mesh(standShape(), base, 0, 0, 0, piece)
  stand.material = standMaterial(base)
  for (const foot of [-.12, .12]) box(.15, .28, .19, 0x24313a, foot, .23, 0, piece)
  box(.43, .35, .28, tint, 0, .51, 0, piece)
  for (const arm of [-.28, .28]) box(.13, .27, .16, tint, arm, .5, 0, piece)
  if (robot) {
    box(.39, .27, .31, 0x56494b, 0, .83, 0, piece)
    box(.28, .088, .019, tint, 0, .84, .165, piece)
    box(.035, .16, .035, 0x374850, .12, 1.03, 0, piece)
  } else {
    mesh(new T.SphereGeometry(.19, 20, 12), 0xdfa881, 0, .83, 0, piece)
    mesh(new T.SphereGeometry(.198, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), 0x31444c, 0, .86, 0, piece)
    box(.21, .23, .115, 0x34454d, 0, .53, -.18, piece)
  }
  return piece
}


