import * as T from 'three'
import { boardCenter, district } from '../../board/arcades'
import { layerOf, surfaceShader, type SurfaceName, type SurfaceSheet } from './surfaces'

export const maxFigures = 32
/** Couleur du vide autour du plateau, vers laquelle les abords se fondent. */
export const surroundColor = 0x111b20

const { cellScale, columns, rows } = district

/** Valeurs partagées par toutes les matières du décor. */
export function createSharedUniforms(noise: T.Texture, sheet: SurfaceSheet) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
  return {
    time: { value: 0 },
    restless: { value: calm ? 0 : 1 },
    noiseMap: { value: noise },
    surfaceMap: { value: sheet.texture },
    surfaceMean: { value: sheet.averages },
    surround: { value: new T.Color(surroundColor) },
    boardMiddle: { value: new T.Vector2(boardCenter.x, boardCenter.z).multiplyScalar(cellScale) },
    boardHalf: { value: new T.Vector2(columns, rows).multiplyScalar(cellScale / 2) },
    figures: { value: Array.from({ length: maxFigures }, () => new T.Vector3(0, -100, 0)) },
    figureCount: { value: 0 },
    towardsCamera: { value: new T.Vector3(0, 1, 0) },
  }
}

export type SharedUniforms = ReturnType<typeof createSharedUniforms>

export const commonShader = /* glsl */`
uniform float time;
uniform float restless;
uniform sampler2D noiseMap;
uniform vec3 surround;
uniform vec2 boardMiddle;
uniform vec2 boardHalf;

// Grésillement par à-coups d’un éclairage mal alimenté.
float flicker(float phase) {
  if (phase < .004) return 1.;
  float cut = fract(sin(floor(time * 17. + phase * 97.) * 12.9898) * 43758.5453);
  float burst = step(.66, fract(time * (.07 + phase * .09) + phase * 7.31));
  return 1. - restless * burst * step(.45, cut) * .82;
}

// 0 sur le plateau, 1 au bout des abords.
float outskirts(vec2 place) {
  vec2 beyond = max(abs(place - boardMiddle) - boardHalf, 0.);
  return smoothstep(.0, 6.6, length(beyond));
}
vec3 fadeOutskirts(vec3 color, vec2 place) {
  float far = outskirts(place);
  return mix(color * (1. - .38 * smoothstep(0., .06, far)), surround, far);
}
`

/** À placer après `commonShader`, dans un nuanceur de couleur seulement. */
export const grainShader = /* glsl */`
// Grain très fin, visible de près seulement : deux échelles mêlées pour qu’aucune trame ne se devine.
float fineGrain(vec2 place, float strength) {
  float near = 1. - smoothstep(.004, .02, length(fwidth(place)));
  if (near <= 0.) return 1.;
  float grit = texture2D(noiseMap, place * 1.9).b * .6 + texture2D(noiseMap, place.yx * .83 + .37).b * .4;
  return 1. + (grit - .5) * strength * 2. * near;
}
`

/** Matières que peut porter une pièce : image, largeur couverte, force de la couleur, force du relief. Une matière à fil suit la longueur de la pièce. */
const stuffs = {
  peinture: ['plaster', 1.9, .4, .5], bois: ['wood', 1.25, .95, 1.6], 'bois peint': ['paintwood', 1.2, .9, 1.5], écorce: ['bark', .7, 1, 2.6],
  tôle: ['metal', 1.5, .85, .8], carrosserie: ['carpaint', 2.1, .9, .7], blindage: ['armor', 1.1, .9, 1.8], rouille: ['rust', 1.3, .9, 1.8],
  pierre: ['stone', 1.6, .9, 1.4], béton: ['concrete', 1.9, .85, 1.2], tissu: ['fabric', .62, .95, 1.6], cuir: ['leather', .5, .95, 1.6], gravats: ['rubble', .9, .9, 2],
} as const satisfies Record<string, readonly [SurfaceName, number, number, number]>
export type Stuff = keyof typeof stuffs
const stuffNames = Object.keys(stuffs) as Stuff[]
/** Code rangé dans `look.w` : la matière, puis l’axe du fil (0 : aucun, 1 à 3 : x, y, z). */
export const stuffCode = (stuff: Stuff, fibre = 0) => (1 + stuffNames.indexOf(stuff) * 4 + fibre) / 255
const table = (type: string, name: string, read: (stuff: Stuff) => string) =>
  `const ${type} ${name}[${stuffNames.length}] = ${type}[](${stuffNames.map(read).join(', ')});\n`

/** Numéros des matières lues par le décor. */
const layers = Object.entries({ BRICK: 'brick', PLASTER: 'plaster', STONE: 'stone', FOLIAGE: 'foliage' } as const)
  .map(([name, surface]) => `#define ${name} ${layerOf(surface)}\n`).join('')
  + table('int', 'stuffLayer', stuff => String(layerOf(stuffs[stuff][0]))) + table('float', 'stuffSize', stuff => stuffs[stuff][1].toFixed(2))
  + table('float', 'stuffTint', stuff => stuffs[stuff][2].toFixed(2)) + table('float', 'stuffDepth', stuff => stuffs[stuff][3].toFixed(2))

const vertexHead = /* glsl */`
attribute vec4 look;
varying vec4 vLook;
varying vec3 vPlace;
varying vec3 vFacing;
`

const vertexBody = /* glsl */`
#include <begin_vertex>
vLook = look;
vPlace = (modelMatrix * vec4(transformed, 1.)).xyz;
vFacing = mat3(modelMatrix) * objectNormal;
`

const swayBody = /* glsl */`
#include <begin_vertex>
vLook = look;
float gust = sin(time * 1.3 + position.x * .35 + position.z * .5) + .5 * sin(time * 3.1 + position.x * 1.7 + position.z);
transformed.xz += vec2(.8, .5) * gust * look.w * .06 * restless;
vPlace = (modelMatrix * vec4(transformed, 1.)).xyz;
vFacing = mat3(modelMatrix) * objectNormal;
`

const fragmentHead = layers + commonShader + grainShader + surfaceShader + /* glsl */`
varying vec4 vLook;
varying vec3 vPlace;
varying vec3 vFacing;
vec2 facePlace(float density) {
  vec3 side = abs(vFacing);
  return density * (side.y > .6 ? vPlace.xz : side.x > side.z ? vPlace.zy : vPlace.xy);
}
// Même repère, image à l’endroit : le haut de la texture vers le haut du mur.
vec2 uprightPlace(float size) {
  vec2 place = facePlace(1. / size);
  return abs(vFacing.y) > .6 ? place : vec2(place.x, -place.y);
}
// Axes de l’image dans la scène. Avec un fil, le haut de l’image suit la longueur de la pièce.
void faceAxes(int fibre, out vec3 u, out vec3 v) {
  vec3 side = abs(vFacing);
  int facing = side.y > .6 ? 1 : side.x > side.z ? 0 : 2;
  int free = facing == 1 ? 0 : facing == 0 ? 2 : 0;
  int up = 3 - facing - free;
  if (fibre > 0 && fibre - 1 == free) { int kept = free; free = up; up = kept; }
  u = vec3(free == 0, free == 1, free == 2);
  v = vec3(up == 0, up == 1, up == 2) * (up == 1 ? -1. : 1.);
}
// Arêtes vives : la peinture y est partie, la matière claire apparaît.
float edgeWear() {
  float bend = length(fwidth(vFacing)) / max(length(fwidth(vPlace)), 1e-4);
  return smoothstep(9., 24., bend);
}
`

/** Usure peinte : taches, poussière sur le dessus, crasse près du sol. */
const wearBody = /* glsl */`
#include <color_fragment>
vec4 wear = texture2D(noiseMap, facePlace(.21));
float speck = texture2D(noiseMap, facePlace(.9)).g;
diffuseColor.rgb *= .8 + .3 * wear.r + .1 * speck;
// \`look.w\` nomme la matière d’une pièce sans lumière propre.
int code = vLook.z > .002 ? 0 : int(vLook.w * 255. + .5);
vec3 tilt = vec3(0.);
float polish = 0.;
if (code > 0) {
  int stuff = (code - 1) / 4;
  vec3 u, v;
  faceAxes((code - 1) % 4, u, v);
  vec2 place = vec2(dot(vPlace, u), dot(vPlace, v)) / stuffSize[stuff];
  vec3 detail = grainOf(stuffLayer[stuff], place);
  polish = detail.g - 1.;
  diffuseColor.rgb *= mix(vec3(1.), detail, stuffTint[stuff]);
  tilt = reliefOf(stuffLayer[stuff], place, u, v, stuffDepth[stuff]);
  diffuseColor.rgb *= fineGrain(facePlace(1.), .1);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 1.5 + .03, edgeWear() * smoothstep(.3, .6, speck) * .6);
}
float above = smoothstep(.55, .95, vFacing.y);
diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.24, .215, .175), above * smoothstep(.5, .85, wear.r) * .38 * (1. - vLook.z));
diffuseColor.rgb *= mix(vec3(.5, .47, .46), vec3(1.), smoothstep(.06, .62, vPlace.y));
`

/** Murs : enduit écaillé qui laisse voir la brique, dessus en pierre. `look.z` dose les dégâts. */
const wallBody = /* glsl */`
#include <color_fragment>
vec4 wear = texture2D(noiseMap, facePlace(.13));
vec4 speck = texture2D(noiseMap, facePlace(.8));
float above = smoothstep(.55, .95, vFacing.y);
vec3 bricks = surfaceAt(BRICK, uprightPlace(1.7)) * (.62 + .3 * speck.g);
bricks = mix(vec3(dot(bricks, vec3(.33))), bricks, .82);
vec3 coat = grainOf(PLASTER, uprightPlace(2.7));
float broken = wear.r + (speck.g - .5) * .16 + (.5 - smoothstep(.0, 1.1, vPlace.y)) * .22;
float edge = 1. - vLook.z;
float bare = smoothstep(edge, edge + .015, broken);
float rim = smoothstep(edge - .05, edge, broken) * (1. - bare);
vec3 plaster = diffuseColor.rgb * (.8 + .3 * wear.r) * mix(vec3(1.), coat, .9);
plaster *= 1. - .3 * smoothstep(.55, .9, texture2D(noiseMap, vec2(facePlace(.5).x, vPlace.y * .05)).r);
plaster = mix(plaster, plaster * 1.35, rim * .7);
vec3 rough = grainOf(STONE, uprightPlace(1.8));
vec3 stone = diffuseColor.rgb * (.86 + .24 * speck.g) * mix(vec3(1.), rough, .8);
float shown = max(bare, above);
diffuseColor.rgb = vLook.z < .02 ? stone : mix(plaster, bricks, shown);
vec3 u, v;
faceAxes(0, u, v);
vec3 tilt = vLook.z < .02 ? reliefOf(STONE, uprightPlace(1.8), u, v, 1.3)
  : shown > .5 ? reliefOf(BRICK, uprightPlace(1.7), u, v, 2.6) : reliefOf(PLASTER, uprightPlace(2.7), u, v, 1.6);
// L’enduit s’arrête en marche nette au-dessus des briques, et y laisse une ombre.
if (vLook.z >= .02) diffuseColor.rgb *= 1. - .45 * bare * (1. - smoothstep(edge + .015, edge + .06, broken));
diffuseColor.rgb *= (1. + .25 * edgeWear() * step(vLook.z, .02)) * fineGrain(facePlace(1.), .13);
diffuseColor.rgb *= mix(vec3(.42, .4, .4), vec3(1.), smoothstep(.05, .75, vPlace.y));
`

/** Feuillage percé d’un trou tramé autour des pions qu’il cacherait. */
const leafBody = /* glsl */`
#include <color_fragment>
diffuseColor.rgb *= .8 + .45 * texture2D(noiseMap, vPlace.xz * .07 + vPlace.y * .05).r;
if (vLook.y + vLook.z > .004) {
  // Une feuille : nervure centrale, nervures obliques, pointe plus claire que la base.
  vec2 blade = vLook.yz * 2. - 1.;
  float middle = 1. - smoothstep(.02, .1, abs(blade.x));
  float ribs = smoothstep(.55, 1., abs(sin((blade.y - abs(blade.x) * .9) * 11.)));
  float rim = smoothstep(.72, 1., abs(blade.x) + abs(blade.y));
  diffuseColor.rgb *= .74 + .34 * (blade.y * .5 + .5) + .3 * middle - .16 * ribs * (1. - middle) + .14 * rim;
} else diffuseColor.rgb *= mix(vec3(1.), grainOf(FOLIAGE, uprightPlace(1.1)), .85);
if (vPlace.y > .9) {
  float hidden = 0.;
  for (int index = 0; index < ${maxFigures}; index++) {
    if (index >= figureCount) break;
    vec3 gap = vPlace - figures[index];
    float ahead = dot(gap, towardsCamera);
    if (ahead < .5) continue;
    hidden = max(hidden, 1. - smoothstep(.75, 1.5, length(gap - ahead * towardsCamera)));
  }
  float grain = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
  if (hidden * 1.02 > grain) discard;
}
`

type Kind = 'prop' | 'wall' | 'leaf'

/** Matière standard de Three.js enrichie : couleur et aspect portés par les sommets, usure calculée. */
export function createSceneryMaterial(kind: Kind, shared: SharedUniforms) {
  const material = new T.MeshStandardMaterial({ vertexColors: true, side: kind === 'leaf' ? T.DoubleSide : T.FrontSide })
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, shared)
    const sway = kind === 'leaf'
    shader.vertexShader = (sway ? 'uniform float time;\nuniform float restless;\n' : '') + vertexHead
      + shader.vertexShader.replace('#include <begin_vertex>', sway ? swayBody : vertexBody)
    const leafHead = `uniform vec3 figures[${maxFigures}];\nuniform vec3 towardsCamera;\nuniform int figureCount;\n`
    shader.fragmentShader = fragmentHead + (sway ? leafHead : '') + shader.fragmentShader
      .replace('#include <color_fragment>', { prop: wearBody, wall: wallBody, leaf: leafBody }[kind])
      .replace('#include <roughnessmap_fragment>', kind === 'prop'
        ? 'float roughnessFactor = clamp(vLook.x + (wear.r - .5) * .3 + above * .1 - polish * .35, .05, 1.);' : 'float roughnessFactor = .9;')
      .replace('#include <metalnessmap_fragment>', kind === 'prop' ? 'float metalnessFactor = vLook.y;' : 'float metalnessFactor = 0.;')
      .replace('#include <emissivemap_fragment>', kind === 'prop'
        ? 'totalEmissiveRadiance += vColor.rgb * vLook.z * 7. * flicker(vLook.w);'
        : kind === 'leaf' ? 'totalEmissiveRadiance += diffuseColor.rgb * .05;' : '')
      .replace('#include <fog_fragment>', '#include <fog_fragment>\ngl_FragColor.rgb = fadeOutskirts(gl_FragColor.rgb, vPlace.xz);')
    if (kind !== 'leaf') shader.fragmentShader = shader.fragmentShader
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + (viewMatrix * vec4(tilt, 0.)).xyz);')
    // Les feuilles gardent leur normale peinte sur leurs deux faces.
    if (sway) shader.fragmentShader = shader.fragmentShader
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal);\nvec3 nonPerturbedNormal = normal;')
  }
  material.customProgramCacheKey = () => 'decor-' + kind
  return material
}
