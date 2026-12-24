import { createRandom } from './random'
import type { Noise } from './noise'

type Rgb = readonly [number, number, number]
type Pair = { color: HTMLCanvasElement; relief: HTMLCanvasElement }

export type PatternName = 'asphalt' | 'oldAsphalt' | 'pavement' | 'grass' | 'dirt' | 'parquet' | 'tiles' | 'checker' | 'tomettes' | 'concrete' | 'cobbles'

/** 128 points par case : un motif de 512 points couvre 4 × 4 cases. */
export const patternSize = 512

export function createCanvas(width: number, height: number) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  return canvas
}

export const context = (canvas: HTMLCanvasElement) => canvas.getContext('2d', { willReadFrequently: false })!
const css = ([red, green, blue]: Rgb, light = 1) => `rgb(${red * light | 0},${green * light | 0},${blue * light | 0})`
/** Relief : rouge = hauteur, vert = rugosité. */
export const reliefInk = (height: number, rough: number, alpha = 1) => `rgba(${height * 255 | 0},${rough * 255 | 0},0,${alpha})`

/** Fond granuleux : mélange de deux teintes selon les grandes taches, puis grains clairs et sombres. */
function grain(noise: Noise, low: Rgb, high: Rgb, contrast: number, rough: number, depth: number, seed: string): Pair {
  const random = createRandom(seed)
  const color = createCanvas(patternSize, patternSize)
  const relief = createCanvas(patternSize, patternSize)
  const paint = context(color).createImageData(patternSize, patternSize)
  const bumps = context(relief).createImageData(patternSize, patternSize)
  for (let y = 0; y < patternSize; y++) {
    for (let x = 0; x < patternSize; x++) {
      const broad = noise.broad[(y >> 1) * noise.size + (x >> 1)]
      const fine = noise.fine[(y & 255) * noise.size + (x & 255)]
      const speck = random()
      const mix = Math.min(1, Math.max(0, (broad - .5) * 1.8 + .5))
      const light = 1 + (fine - .5) * contrast + (speck > .965 ? contrast * .55 : speck < .05 ? -contrast * .6 : 0)
      const at = (y * patternSize + x) * 4
      for (let channel = 0; channel < 3; channel++) paint.data[at + channel] = (low[channel] + (high[channel] - low[channel]) * mix) * light
      paint.data[at + 3] = 255
      bumps.data[at] = 128 + ((fine - .5) * 1.2 + (speck - .5) * .5) * depth * 255
      bumps.data[at + 1] = Math.min(255, (rough + (fine - .5) * .12) * 255)
      bumps.data[at + 3] = 255
    }
  }
  context(color).putImageData(paint, 0, 0)
  context(relief).putImageData(bumps, 0, 0)
  return { color, relief }
}

export function createPatterns(noise: Noise): Record<PatternName, Pair> {
  const random = createRandom('motifs')
  const jitter = (spread: number) => 1 + (random() - .5) * spread

  /** Dessine un pavage : chaque pièce reçoit sa nuance, les joints restent en creux. */
  function paving(base: Pair, joint: string, tint: () => string, round: number, gap: number,
    cells: () => [number, number, number, number][], rough: number) {
    const paint = context(base.color)
    const bumps = context(base.relief)
    const pieces = cells().map(piece => ({ piece, ink: tint(), height: .5 + random() * .08 }))
    paint.fillStyle = joint
    paint.globalAlpha = .82
    paint.fillRect(0, 0, patternSize, patternSize)
    paint.globalAlpha = 1
    bumps.fillStyle = reliefInk(.34, .95)
    bumps.fillRect(0, 0, patternSize, patternSize)
    for (const { piece: [x, y, w, h], ink, height } of pieces) {
      paint.fillStyle = ink
      bumps.fillStyle = reliefInk(height, rough + random() * .1)
      for (const target of [paint, bumps]) {
        target.beginPath()
        target.roundRect(x + gap / 2, y + gap / 2, w - gap, h - gap, round)
        target.fill()
      }
      paint.strokeStyle = 'rgba(255,244,220,.13)'
      paint.lineWidth = 1.5
      paint.beginPath()
      paint.moveTo(x + gap, y + h - gap)
      paint.lineTo(x + gap, y + gap)
      paint.lineTo(x + w - gap, y + gap)
      paint.stroke()
    }
    // Le grain d’origine revient par-dessus pour casser les aplats.
    const veil = grain(noise, [92, 92, 92], [164, 164, 164], .34, rough, .1, joint)
    paint.globalCompositeOperation = 'soft-light'
    paint.globalAlpha = .75
    paint.drawImage(veil.color, 0, 0)
    paint.globalAlpha = 1
    paint.globalCompositeOperation = 'source-over'
    return base
  }

  const blank = (): Pair => ({ color: createCanvas(patternSize, patternSize), relief: createCanvas(patternSize, patternSize) })

  function grid(across: number, down: number, shift = 0) {
    const w = patternSize / across
    const h = patternSize / down
    const pieces: [number, number, number, number][] = []
    for (let row = 0; row < down; row++) for (let column = -1; column < across; column++) {
      pieces.push([column * w + (row % 2) * shift * w, row * h, w, h])
    }
    return pieces
  }

  function planks() {
    const pieces: [number, number, number, number][] = []
    const depth = patternSize / 32
    for (let row = 0; row < 32; row++) {
      let x = -random() * 150
      while (x < patternSize) {
        const width = 110 + random() * 90
        pieces.push([x, row * depth, width, depth])
        x += width
      }
    }
    return pieces
  }

  function meadow(base: Pair) {
    const paint = context(base.color)
    const bumps = context(base.relief)
    const inks = ['#6f754d', '#808356', '#5d6542', '#8c8a62', '#545d3d', '#95906b']
    for (let blade = 0; blade < 9000; blade++) {
      const x = random() * patternSize
      const y = random() * patternSize
      const lean = (random() - .5) * 9
      const length = 4 + random() * 9
      paint.strokeStyle = random.pick(inks)
      paint.globalAlpha = .5
      bumps.strokeStyle = reliefInk(.45 + random() * .3, .95, .6)
      for (const target of [paint, bumps]) {
        target.lineWidth = 1.3
        target.beginPath()
        target.moveTo(x, y)
        target.lineTo(x + lean, y - length)
        target.stroke()
      }
    }
    paint.globalAlpha = 1
    return base
  }

  return {
    asphalt: grain(noise, [100, 99, 97], [122, 119, 113], .4, .84, .22, 'asphalte'),
    oldAsphalt: grain(noise, [104, 99, 92], [128, 121, 111], .46, .88, .26, 'vieil asphalte'),
    pavement: paving(blank(), '#4c4841', () => css([140, 131, 117], jitter(.2)), 2, 3, () => grid(12, 12, .5), .82),
    grass: meadow(grain(noise, [96, 101, 70], [122, 119, 84], .3, .96, .2, 'herbe')),
    dirt: grain(noise, [108, 97, 78], [136, 122, 98], .42, .95, .3, 'terre'),
    parquet: paving(blank(), '#3b2a1c', () => css([150, 115, 80], jitter(.3)), 1, 2, planks, .5),
    tiles: paving(blank(), '#565c58', () => css([140, 149, 142], jitter(.1)), 1, 3, () => grid(20, 20), .28),
    checker: paving(blank(), '#4b4a45', () => css(random.chance(.5) ? [152, 143, 126] : [98, 114, 111], jitter(.08)), 1, 2, () => grid(16, 16), .3),
    tomettes: paving(blank(), '#4a372d', () => css([148, 106, 86], jitter(.2)), 5, 3, () => grid(18, 20, .5), .55),
    concrete: grain(noise, [128, 124, 117], [152, 147, 139], .2, .7, .1, 'béton'),
    cobbles: paving(blank(), '#514a3e', () => css([142, 130, 111], jitter(.26)), 7, 4, () => grid(22, 24, .5), .7),
  }
}
