import * as T from 'three'
import arcadesUrl from '../../assets/textures/arcades.webp'
import sablesUrl from '../../assets/textures/sables.webp'
import commonUrl from '../../assets/textures/commun.webp'
import means from '../../assets/textures/moyennes.json'

/** Planche propre à une carte, de haut en bas. `cells` : largeur couverte par une image, en cases. */
const local = {
  asphalt: 3.5, pavement: 2.5, grass: 2.5, dirt: 3, cobbles: 2.5, parquet: 1.75, tiles: 1.5, concrete: 2, brick: 1, plaster: 1, foliage: 1,
}
/** Planche commune à toutes les cartes : objets, véhicules, personnages. */
const common = { metal: 1, wood: 1, armor: 1, carpaint: 1, rust: 1, bark: 1, stone: 1, fabric: 1, leather: 1, paintwood: 1, rubble: 1 }
export const surfaceCells = { ...local, ...common }
export type SurfaceName = keyof typeof surfaceCells

const names = Object.keys(surfaceCells) as SurfaceName[]
export const layerOf = (name: SurfaceName) => names.indexOf(name)
/** Côté d’une image de la planche, en points. */
export const surfaceSize = 768

const sheets = { arcades: arcadesUrl, sables: sablesUrl }
export type SheetName = keyof typeof sheets
/** `averages` : teinte moyenne de chaque matière, en lumière linéaire. */
export type SurfaceSheet = { name: SheetName; image: CanvasImageSource; texture: T.DataArrayTexture; averages: T.Vector3[] }

async function read(name: SheetName): Promise<SurfaceSheet> {
  const averages = [...means[name], ...means.commun].map(([r, g, b]) => new T.Vector3(r, g, b))
  const canvas = document.createElement('canvas')
  canvas.width = surfaceSize
  canvas.height = surfaceSize * names.length
  const paint = canvas.getContext('2d', { willReadFrequently: true })!
  await Promise.all([[sheets[name], 0], [commonUrl, Object.keys(local).length]].map(async ([url, first]) => {
    try {
      const image = new Image()
      image.src = url as string
      await image.decode()
      paint.drawImage(image, 0, first as number * surfaceSize)
    } catch (cause) {
      // Sans la planche, chaque matière garde sa teinte moyenne : le plateau reste jouable.
      console.error('Textures du décor indisponibles.', cause)
      averages.slice(first as number, first ? undefined : Object.keys(local).length).forEach(({ x, y, z }, index) => {
        paint.fillStyle = '#' + new T.Color(x, y, z).getHexString()
        paint.fillRect(0, (index + (first as number)) * surfaceSize, surfaceSize, surfaceSize)
      })
    }
  }))
  const { data } = paint.getImageData(0, 0, canvas.width, canvas.height)
  const texture = new T.DataArrayTexture(new Uint8Array(data.buffer), surfaceSize, surfaceSize, names.length)
  texture.colorSpace = T.SRGBColorSpace
  texture.wrapS = texture.wrapT = T.RepeatWrapping
  texture.minFilter = T.LinearMipmapLinearFilter
  texture.magFilter = T.LinearFilter
  texture.generateMipmaps = true
  texture.anisotropy = 12
  // La carte graphique a sa copie : celle de la mémoire vive ne sert plus.
  texture.onUpdate = () => { (texture.image as { data: Uint8Array | null }).data = null }
  texture.needsUpdate = true
  return { name, image: canvas, texture, averages }
}

let waiting: { name: SheetName; sheet: Promise<SurfaceSheet> } | undefined
/** Lit les planches à l’avance, pendant le choix de la mission. */
export function prepareSurfaces(name: SheetName) {
  if (waiting?.name === name) return
  waiting?.sheet.then(({ texture }) => texture.dispose())
  waiting = { name, sheet: read(name) }
}
/** Chaque plateau reçoit sa propre texture, qu’il libère en partant. */
export function loadSurfaces(name: SheetName) {
  prepareSurfaces(name)
  const { sheet } = waiting!
  waiting = undefined
  return sheet
}

/** Lecture des matières dans les nuanceurs. */
export const surfaceShader = /* glsl */`
uniform highp sampler2DArray surfaceMap;
uniform vec3 surfaceMean[${names.length}];
const float surfaceCells[${names.length}] = float[](${names.map(name => surfaceCells[name].toFixed(3)).join(', ')});

// Détail d’une matière rapporté à sa teinte moyenne : il s’ajoute à une couleur sans la changer.
vec3 grainOf(int layer, vec2 place) {
  return texture(surfaceMap, vec3(place, float(layer))).rgb / surfaceMean[layer];
}
vec3 surfaceAt(int layer, vec2 place) {
  return texture(surfaceMap, vec3(place, float(layer))).rgb;
}
// Pente du relief peint : les nuances claires dépassent, les sombres se creusent. \`u\` et \`v\` sont les axes de l’image dans la scène.
vec3 reliefOf(int layer, vec2 place, vec3 u, vec3 v, float depth) {
  vec2 across = dFdx(place), along = dFdy(place);
  float reach = max(1. / ${surfaceSize.toFixed(1)}, .5 * sqrt(max(dot(across, across), dot(along, along))));
  float near = 1. - smoothstep(.006, .02, reach);
  if (near <= 0.) return vec3(0.);
  float level = log2(reach * ${surfaceSize.toFixed(1)});
  vec3 spot = vec3(place, float(layer));
  float here = textureLod(surfaceMap, spot, level).g;
  float right = textureLod(surfaceMap, spot + vec3(reach, 0., 0.), level).g;
  float below = textureLod(surfaceMap, spot + vec3(0., reach, 0.), level).g;
  return -(u * (right - here) + v * (below - here)) / sqrt(surfaceMean[layer].g) * depth * near;
}
`
