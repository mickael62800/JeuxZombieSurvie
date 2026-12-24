import { layerOf, surfaceCells, surfaceSize, type SurfaceName, type SurfaceSheet } from './surfaces'
import { theme } from './theme'

/** `cells` : largeur couverte par le motif, en cases. */
type Pattern = { color: HTMLCanvasElement; relief: HTMLCanvasElement; cells: number; layer: number }

export type PatternName = 'asphalt' | 'oldAsphalt' | 'pavement' | 'grass' | 'dirt' | 'parquet' | 'tiles' | 'checker' | 'tomettes' | 'concrete' | 'cobbles'

/** Points par case du sol peint ; son relief en compte moitié moins. */
export const paintScale = 160

export function createCanvas(width: number, height: number) {
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = height
  return canvas
}

export const context = (canvas: HTMLCanvasElement) => canvas.getContext('2d', { willReadFrequently: false })!
/** Relief : rouge = hauteur, vert = rugosité. */
export const reliefInk = (height: number, rough: number, alpha = 1) => `rgba(${height * 255 | 0},${rough * 255 | 0},0,${alpha})`

type Recipe = { surface: SurfaceName; /** Voile de couleur posé en produit. */ tint?: string; /** Teinte vers laquelle la couleur glisse, et de combien. */ wash?: [string, number]; rough: number; depth: number; /** Carreaux sombres un sur deux. */ checked?: string }
const recipes: Record<PatternName, Recipe> = {
  asphalt: { surface: 'asphalt', rough: .84, depth: 1.2 },
  oldAsphalt: { surface: 'asphalt', tint: '#fff1dd', rough: .88, depth: 1.5 },
  pavement: { surface: 'pavement', rough: .82, depth: .9 },
  grass: { surface: 'grass', wash: ['#74804f', .62], rough: .95, depth: .7 },
  dirt: { surface: 'dirt', tint: '#e9f4f6', rough: .95, depth: .9 },
  parquet: { surface: 'parquet', tint: '#fff3dc', rough: .52, depth: .6 },
  tiles: { surface: 'tiles', tint: '#fbf6e6', rough: .3, depth: .6 },
  checker: { surface: 'tiles', tint: '#ffeccc', checked: '#8d9a86', rough: .3, depth: .6 },
  tomettes: { surface: 'tiles', tint: '#f0a987', rough: .55, depth: .6 },
  concrete: { surface: 'concrete', tint: '#ded8cd', rough: .7, depth: .7 },
  cobbles: { surface: 'cobbles', tint: '#e4d9c6', rough: .72, depth: .9 },
}
/** Teintes propres au désert ; les autres motifs gardent leur recette. */
const desertRecipes: Partial<Record<PatternName, Recipe>> = {
  asphalt: { surface: 'asphalt', wash: ['#b7a58d', .68], tint: '#ddd5ca', rough: .92, depth: 1.1 },
  pavement: { surface: 'pavement', wash: ['#b7a184', .62], tint: '#d9cdbd', rough: .84, depth: 1 },
  grass: { surface: 'grass', wash: ['#cdb598', .74], tint: '#efe6da', rough: .95, depth: .9 },
  dirt: { surface: 'dirt', wash: ['#b59c7c', .55], tint: '#dfd3c2', rough: .94, depth: .9 },
  tomettes: { surface: 'pavement', wash: ['#a8745a', .7], tint: '#dcc0ac', rough: .6, depth: .6 },
  checker: { surface: 'tiles', rough: .3, depth: .6 },
  tiles: { surface: 'tiles', rough: .3, depth: .6 },
  cobbles: { surface: 'cobbles', wash: ['#c0a886', .4], tint: '#dccfbb', rough: .74, depth: 1 },
}
const tilesAcross = 8

/** Prépare les motifs du sol à partir de la planche : couleur à l’échelle du plateau, hauteur tirée des nuances. */
export function createPatterns({ image }: SurfaceSheet): Record<PatternName, Pattern> {
  function draw({ surface, tint, wash, rough, depth, checked }: Recipe): Pattern {
    const cells = surfaceCells[surface]
    const layer = layerOf(surface)
    const size = cells * paintScale
    const color = createCanvas(size, size)
    const paint = context(color)
    paint.imageSmoothingQuality = 'high'
    paint.drawImage(image, 0, layer * surfaceSize, surfaceSize, surfaceSize, 0, 0, size, size)
    if (wash) {
      paint.globalCompositeOperation = 'color'
      paint.globalAlpha = wash[1]
      paint.fillStyle = wash[0]
      paint.fillRect(0, 0, size, size)
      paint.globalAlpha = 1
    }
    paint.globalCompositeOperation = 'multiply'
    if (tint) {
      paint.fillStyle = tint
      paint.fillRect(0, 0, size, size)
    }
    if (checked) {
      paint.fillStyle = checked
      const side = size / tilesAcross
      for (let row = 0; row < tilesAcross; row++) for (let column = row % 2; column < tilesAcross; column += 2) {
        paint.fillRect(column * side, row * side, side, side)
      }
    }

    const relief = createCanvas(size / 2, size / 2)
    const bumps = relief.getContext('2d', { willReadFrequently: true })!
    bumps.drawImage(image, 0, layer * surfaceSize, surfaceSize, surfaceSize, 0, 0, size / 2, size / 2)
    const pixels = bumps.getImageData(0, 0, size / 2, size / 2)
    const { data } = pixels
    let sum = 0
    for (let at = 0; at < data.length; at += 4) sum += data[at + 1]
    const middle = sum / (data.length / 4)
    for (let at = 0; at < data.length; at += 4) {
      const lift = data[at + 1] - middle
      data[at] = 128 + lift * depth
      // Les creux gardent la poussière : ils brillent moins.
      data[at + 1] = rough * 255 - lift * .25
      data[at + 2] = 0
    }
    bumps.putImageData(pixels, 0, 0)
    return { color, relief, cells, layer }
  }
  return Object.fromEntries(Object.entries({ ...recipes, ...(theme().paved ? {} : desertRecipes) }).map(([name, recipe]) => [name, draw(recipe)])) as Record<PatternName, Pattern>
}
