import * as T from 'three'
import { createRandom } from './random'

const size = 256

/** Bruit fractal qui se raccorde sur ses bords, entre 0 et 1. */
function fractal(seed: string, cells: number, octaves: number) {
  const random = createRandom(seed)
  const result = new Float32Array(size * size)
  let weight = 1
  let total = 0
  for (let octave = 0; octave < octaves; octave++) {
    const grid = cells << octave
    const values = Float32Array.from({ length: grid * grid }, () => random())
    const smooth = (value: number) => value * value * (3 - 2 * value)
    for (let y = 0; y < size; y++) {
      const gy = y / size * grid
      const row = Math.floor(gy)
      const fy = smooth(gy - row)
      const below = (row + 1) % grid
      for (let x = 0; x < size; x++) {
        const gx = x / size * grid
        const column = Math.floor(gx)
        const fx = smooth(gx - column)
        const right = (column + 1) % grid
        const top = values[row * grid + column] * (1 - fx) + values[row * grid + right] * fx
        const bottom = values[below * grid + column] * (1 - fx) + values[below * grid + right] * fx
        result[y * size + x] += (top * (1 - fy) + bottom * fy) * weight
      }
    }
    total += weight
    weight *= .55
  }
  for (let index = 0; index < result.length; index++) result[index] /= total
  return result
}

export type Noise = { size: number; broad: Float32Array; fine: Float32Array }

export function createNoise(): Noise {
  return { size, broad: fractal('nuages', 4, 5), fine: fractal('grain', 32, 3) }
}

/** R : grandes taches, G : grain fin, B : bruit blanc. */
export function createNoiseTexture({ broad, fine }: Noise) {
  const random = createRandom('blanc')
  const data = new Uint8Array(size * size * 4)
  for (let index = 0; index < size * size; index++) {
    data[index * 4] = T.MathUtils.clamp((broad[index] - .5) * 1.9 + .5, 0, 1) * 255
    data[index * 4 + 1] = T.MathUtils.clamp((fine[index] - .5) * 1.7 + .5, 0, 1) * 255
    data[index * 4 + 2] = random() * 255
    data[index * 4 + 3] = 255
  }
  const texture = new T.DataTexture(data, size, size)
  texture.wrapS = texture.wrapT = T.RepeatWrapping
  texture.minFilter = T.LinearMipmapLinearFilter
  texture.magFilter = T.LinearFilter
  texture.generateMipmaps = true
  texture.anisotropy = 4
  texture.needsUpdate = true
  return texture
}
