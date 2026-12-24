import * as T from 'three'
import { commonShader, type SharedUniforms } from './materials'
import { context, createCanvas } from './patterns'
import type { SignPlan } from './stage'

const rowHeight = 96

/** Enseignes au néon : tous les mots sur une seule image, un seul maillage. */
export function createSigns(plans: SignPlan[], shared: SharedUniforms) {
  const canvas = createCanvas(1024, rowHeight * plans.length)
  const paint = context(canvas)
  paint.textAlign = 'center'
  paint.textBaseline = 'middle'
  const positions: number[] = []
  const spots: number[] = []
  const tints: number[] = []
  const indices: number[] = []
  const color = new T.Color()
  plans.forEach(({ text, x, y, z, width, height, tint, phase }, row) => {
    const middle = (row + .5) * rowHeight
    const stretch = Math.min(1024, width / height * rowHeight)
    paint.save()
    paint.translate(512, middle)
    paint.font = '600 62px "Trebuchet MS", "Segoe UI", sans-serif'
    const fit = Math.min(1, stretch * .92 / paint.measureText(text).width)
    paint.scale(fit, 1)
    // Halo du tube dans le rouge, cœur du tube dans le vert.
    paint.globalCompositeOperation = 'lighter'
    paint.strokeStyle = 'rgb(120,0,0)'
    paint.lineWidth = 11
    paint.lineJoin = 'round'
    paint.strokeText(text, 0, 2)
    paint.strokeStyle = 'rgb(255,255,0)'
    paint.lineWidth = 3.4
    paint.strokeText(text, 0, 2)
    paint.restore()
    color.set(tint)
    const start = row * 4
    const half = stretch / 2048
    for (const [side, up] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      positions.push(x + side * width / 2, y + up * height / 2, z)
      spots.push(.5 + side * half, 1 - (middle - up * rowHeight / 2) / canvas.height, phase)
      tints.push(color.r, color.g, color.b)
    }
    indices.push(start, start + 1, start + 2, start, start + 2, start + 3)
  })
  const map = new T.CanvasTexture(canvas)
  map.anisotropy = 8
  const geometry = new T.BufferGeometry()
  geometry.setAttribute('position', new T.Float32BufferAttribute(positions, 3))
  geometry.setAttribute('spot', new T.Float32BufferAttribute(spots, 3))
  geometry.setAttribute('tint', new T.Float32BufferAttribute(tints, 3))
  geometry.setIndex(indices)
  const mesh = new T.Mesh(geometry, new T.ShaderMaterial({
    uniforms: { ...shared, map: { value: map } },
    transparent: true,
    depthWrite: false,
    side: T.DoubleSide,
    blending: T.AdditiveBlending,
    vertexShader: commonShader + /* glsl */`
      attribute vec3 spot;
      attribute vec3 tint;
      varying vec2 vSpot;
      varying vec3 vTint;
      void main() {
        vSpot = spot.xy;
        vTint = tint * (.12 + .88 * flicker(spot.z));
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
      }`,
    fragmentShader: /* glsl */`
      uniform sampler2D map;
      varying vec2 vSpot;
      varying vec3 vTint;
      void main() {
        vec4 tube = texture2D(map, vSpot);
        gl_FragColor = vec4(vTint * tube.r * .5 + (vTint * 1.6 + .25) * tube.g, 1.);
      }`,
  }))
  mesh.renderOrder = 2
  return { mesh, dispose: () => map.dispose() }
}
