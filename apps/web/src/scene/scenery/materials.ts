import * as T from 'three'
import { boardCenter, district } from '../../board/arcades'
import { layerOf, surfaceShader } from './surfaces'

export const maxFigures = 32
/** Couleur du vide autour du plateau, vers laquelle les abords se fondent. */
export const surroundColor = 0x111b20

const { cellScale, columns, rows } = district

/** Valeurs partagées par toutes les matières du décor. */
export function createSharedUniforms(noise: T.Texture, surfaceMap: T.DataArrayTexture) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
  return {
    time: { value: 0 },
    restless: { value: calm ? 0 : 1 },
    noiseMap: { value: noise },
    surfaceMap: { value: surfaceMap },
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

/** Numéros des matières lues par le décor. */
const layers = Object.entries({ BRICK: 'brick', PLASTER: 'plaster', CONCRETE: 'concrete', WOOD: 'wood', METAL: 'metal', FOLIAGE: 'foliage' } as const)
  .map(([name, surface]) => `#define ${name} ${layerOf(surface)}\n`).join('')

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

const fragmentHead = layers + commonShader + surfaceShader + /* glsl */`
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
`

/** Usure peinte : taches, poussière sur le dessus, crasse près du sol. */
const wearBody = /* glsl */`
#include <color_fragment>
vec4 wear = texture2D(noiseMap, facePlace(.21));
float speck = texture2D(noiseMap, facePlace(.9)).g;
diffuseColor.rgb *= .8 + .3 * wear.r + .1 * speck;
// \`look.w\` nomme la matière d’une pièce sans lumière propre : fil du bois selon x, y ou z, tôle, peinture.
int stuff = vLook.z > .002 ? 0 : int(vLook.w * 255. + .5);
vec3 detail = vec3(1.);
if (stuff >= 1 && stuff <= 3) {
  vec3 side = abs(vFacing);
  vec2 fibre = stuff == 1 ? (side.y > side.z ? vPlace.zx : vPlace.yx) : stuff == 2 ? (side.x > side.z ? vPlace.zy : vPlace.xy) : (side.y > side.x ? vPlace.xz : vPlace.yz);
  detail = mix(vec3(1.), grainOf(WOOD, fibre / 1.25), .9);
} else if (stuff == 4) detail = mix(vec3(1.), grainOf(METAL, uprightPlace(1.5)), .85);
else if (stuff == 5) detail = mix(vec3(1.), grainOf(PLASTER, uprightPlace(1.9)), .32);
diffuseColor.rgb *= detail;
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
vec3 rough = grainOf(CONCRETE, uprightPlace(2.3));
vec3 stone = diffuseColor.rgb * (.86 + .24 * speck.g) * mix(vec3(1.), rough, .8);
float shown = max(bare, above);
diffuseColor.rgb = vLook.z < .02 ? stone : mix(plaster, bricks, shown);
// Les briques à nu sont en retrait de l’enduit.
float height = vLook.z < .02 ? rough.g * .01 : mix(coat.g * .014 + .02, dot(bricks, vec3(.6, .9, .9)) * .045, shown);
diffuseColor.rgb *= mix(vec3(.42, .4, .4), vec3(1.), smoothstep(.05, .75, vPlace.y));
`

/** Feuillage percé d’un trou tramé autour des pions qu’il cacherait. */
const leafBody = /* glsl */`
#include <color_fragment>
diffuseColor.rgb *= .8 + .45 * texture2D(noiseMap, vPlace.xz * .07 + vPlace.y * .05).r;
diffuseColor.rgb *= mix(vec3(1.), grainOf(FOLIAGE, uprightPlace(1.1)), .55);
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
        ? 'float roughnessFactor = clamp(vLook.x + (wear.r - .5) * .3 + above * .1, .05, 1.);' : 'float roughnessFactor = .9;')
      .replace('#include <metalnessmap_fragment>', kind === 'prop' ? 'float metalnessFactor = vLook.y;' : 'float metalnessFactor = 0.;')
      .replace('#include <emissivemap_fragment>', kind === 'prop'
        ? 'totalEmissiveRadiance += vColor.rgb * vLook.z * 7. * flicker(vLook.w);'
        : kind === 'leaf' ? 'totalEmissiveRadiance += diffuseColor.rgb * .05;' : '')
      .replace('#include <fog_fragment>', '#include <fog_fragment>\ngl_FragColor.rgb = fadeOutskirts(gl_FragColor.rgb, vPlace.xz);')
    if (kind !== 'leaf') shader.fragmentShader = shader.fragmentShader
      .replace('#include <normal_fragment_maps>', `normal = embossed(normal, -vViewPosition, ${kind === 'wall' ? 'height' : 'detail.g * .008'});`)
    // Les feuilles gardent leur normale peinte sur leurs deux faces.
    if (sway) shader.fragmentShader = shader.fragmentShader
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal);\nvec3 nonPerturbedNormal = normal;')
  }
  material.customProgramCacheKey = () => 'decor-' + kind
  return material
}
