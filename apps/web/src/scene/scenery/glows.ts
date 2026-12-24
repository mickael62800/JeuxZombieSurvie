import * as T from 'three'
import { commonShader, type SharedUniforms } from './materials'

/** Halos au sol et cônes de lumière, réunis dans un seul maillage additif. */
export function createGlowAssembly() {
  const positions: number[] = []
  const corners: number[] = []
  const tints: number[] = []
  const indices: number[] = []
  const paint = new T.Color()

  function vertex(x: number, y: number, z: number, u: number, v: number, kind: number, strength: number, phase: number) {
    positions.push(x, y, z)
    corners.push(u, v, kind, phase)
    tints.push(paint.r * strength, paint.g * strength, paint.b * strength)
  }

  return {
    pool(x: number, y: number, z: number, radius: number, color: number, strength: number, phase = 0) {
      paint.set(color)
      const start = positions.length / 3
      for (const [u, v] of [[-1, -1], [-1, 1], [1, 1], [1, -1]]) vertex(x + u * radius, y, z + v * radius, u, v, 0, strength, phase)
      indices.push(start, start + 1, start + 2, start, start + 2, start + 3)
    },
    cone(x: number, y: number, z: number, top: number, bottom: number, height: number, color: number, strength: number, phase = 0) {
      paint.set(color)
      const start = positions.length / 3
      const sides = 20
      for (let side = 0; side <= sides; side++) {
        const angle = side / sides * Math.PI * 2
        vertex(x + Math.cos(angle) * top, y, z + Math.sin(angle) * top, Math.cos(angle), Math.sin(angle), 2, strength, phase)
        vertex(x + Math.cos(angle) * bottom, y - height, z + Math.sin(angle) * bottom, Math.cos(angle), Math.sin(angle), 1, strength, phase)
        if (side < sides) {
          const at = start + side * 2
          indices.push(at, at + 1, at + 2, at + 1, at + 3, at + 2)
        }
      }
    },
    build(shared: SharedUniforms) {
      const geometry = new T.BufferGeometry()
      geometry.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
      geometry.setAttribute('corner', new T.Float32BufferAttribute(corners, 4))
      geometry.setAttribute('tint', new T.Float32BufferAttribute(tints, 3))
      geometry.setIndex(indices)
      const material = new T.ShaderMaterial({
        uniforms: shared,
        transparent: true,
        depthWrite: false,
        side: T.DoubleSide,
        blending: T.AdditiveBlending,
        vertexShader: commonShader + /* glsl */`
          attribute vec4 corner;
          attribute vec3 tint;
          varying vec4 vCorner;
          varying vec3 vTint;
          varying float vEdge;
          void main() {
            vCorner = corner;
            vTint = tint * flicker(corner.w);
            vec3 side = normalize(vec3(corner.x, .25, corner.y));
            vEdge = abs(dot(side, normalize(vec3(cameraPosition.x - position.x, 0., cameraPosition.z - position.z))));
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
          }`,
        fragmentShader: /* glsl */`
          varying vec4 vCorner;
          varying vec3 vTint;
          varying float vEdge;
          void main() {
            float shape;
            if (vCorner.z < .5) {
              float reach = max(0., 1. - length(vCorner.xy));
              shape = reach * reach * (.6 + .4 * reach);
            } else shape = pow(clamp(vCorner.z - 1., 0., 1.), 1.6) * vEdge * vEdge * .5;
            gl_FragColor = vec4(vTint * shape, 1.);
          }`,
      })
      const mesh = new T.Mesh(geometry, material)
      mesh.renderOrder = 2
      return mesh
    },
  }
}

export type GlowAssembly = ReturnType<typeof createGlowAssembly>
