import * as T from 'three'
import sheetUrl from '../../assets/textures/surfaces.webp'

/** Matières de la planche, de haut en bas. `cells` : largeur couverte par une image, en cases. */
export const surfaces = {
  asphalt: { cells: 3.5, mean: '#696866' },
  pavement: { cells: 2.5, mean: '#918471' },
  grass: { cells: 2.5, mean: '#6b602d' },
  dirt: { cells: 3, mean: '#754e33' },
  cobbles: { cells: 2.5, mean: '#a79b8b' },
  parquet: { cells: 1.75, mean: '#70513c' },
  tiles: { cells: 1.5, mean: '#909b9e' },
  concrete: { cells: 2, mean: '#a9a7a3' },
  brick: { cells: 1, mean: '#9d5543' },
  plaster: { cells: 1, mean: '#c0a883' },
  metal: { cells: 1, mean: '#838281' },
  wood: { cells: 1, mean: '#817063' },
  foliage: { cells: 1, mean: '#49511a' },
} as const
export type SurfaceName = keyof typeof surfaces

const names = Object.keys(surfaces) as SurfaceName[]
export const layerOf = (name: SurfaceName) => names.indexOf(name)
/** Côté d’une image de la planche, en points. */
export const surfaceSize = 768

export type SurfaceSheet = { image: CanvasImageSource; texture: T.DataArrayTexture }

async function read(): Promise<SurfaceSheet> {
  const canvas = document.createElement('canvas')
  canvas.width = surfaceSize
  canvas.height = surfaceSize * names.length
  const paint = canvas.getContext('2d', { willReadFrequently: true })!
  try {
    const image = new Image()
    image.src = sheetUrl
    await image.decode()
    paint.drawImage(image, 0, 0)
  } catch (cause) {
    // Sans la planche, chaque matière garde sa teinte moyenne : le plateau reste jouable.
    console.error('Textures du décor indisponibles.', cause)
    names.forEach((name, index) => {
      paint.fillStyle = surfaces[name].mean
      paint.fillRect(0, index * surfaceSize, surfaceSize, surfaceSize)
    })
  }
  const { data } = paint.getImageData(0, 0, canvas.width, canvas.height)
  const texture = new T.DataArrayTexture(new Uint8Array(data.buffer), surfaceSize, surfaceSize, names.length)
  texture.colorSpace = T.SRGBColorSpace
  texture.wrapS = texture.wrapT = T.RepeatWrapping
  texture.minFilter = T.LinearMipmapLinearFilter
  texture.magFilter = T.LinearFilter
  texture.generateMipmaps = true
  texture.anisotropy = 4
  // La carte graphique a sa copie : celle de la mémoire vive ne sert plus.
  texture.onUpdate = () => { (texture.image as { data: Uint8Array | null }).data = null }
  texture.needsUpdate = true
  return { image: canvas, texture }
}

let waiting: Promise<SurfaceSheet> | undefined
/** Lit la planche à l’avance, pendant le choix de la mission. */
export const prepareSurfaces = () => { waiting ??= read() }
/** Chaque plateau reçoit sa propre texture, qu’il libère en partant. */
export function loadSurfaces() {
  const sheet = waiting ?? read()
  waiting = undefined
  return sheet
}

/** Teinte moyenne de chaque matière, en lumière linéaire. */
const means = names.map(name => {
  const { r, g, b } = new T.Color(surfaces[name].mean)
  return `vec3(${[r, g, b].map(part => part.toFixed(4)).join(', ')})`
}).join(', ')
const list = (value: (name: SurfaceName) => number) => names.map(name => value(name).toFixed(3)).join(', ')

/** Lecture des matières dans les nuanceurs. */
export const surfaceShader = /* glsl */`
uniform highp sampler2DArray surfaceMap;
const float surfaceCells[${names.length}] = float[](${list(name => surfaces[name].cells)});
const vec3 surfaceMean[${names.length}] = vec3[](${means});

// Détail d’une matière rapporté à sa teinte moyenne : il s’ajoute à une couleur sans la changer.
vec3 grainOf(int layer, vec2 place) {
  return texture(surfaceMap, vec3(place, float(layer))).rgb / surfaceMean[layer];
}
vec3 surfaceAt(int layer, vec2 place) {
  return texture(surfaceMap, vec3(place, float(layer))).rgb;
}
// Relief déduit d’une hauteur, sans lecture de texture supplémentaire.
vec3 embossed(vec3 facing, vec3 view, float height) {
  vec3 along = dFdx(view);
  vec3 across = dFdy(view);
  vec3 first = cross(across, facing);
  vec3 second = cross(facing, along);
  float area = dot(along, first);
  vec3 slope = sign(area) * (dFdx(height) * first + dFdy(height) * second);
  return normalize(abs(area) * facing - slope);
}
`
