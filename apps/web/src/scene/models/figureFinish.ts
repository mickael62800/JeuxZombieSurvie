import * as T from 'three'
import { layerOf, surfaceShader, type SurfaceSheet } from '../scenery/surfaces'

/** Partagé par tous les personnages : le plateau y dépose sa planche de matières. */
const sheet = { surfaceMap: { value: null as T.Texture | null }, surfaceMean: { value: [] as T.Vector3[] } }

export function dressFigures({ texture, averages }: SurfaceSheet) {
  sheet.surfaceMap.value = texture
  sheet.surfaceMean.value = averages
}

const robotBody = /* glsl */`
  int cover = ${layerOf('armor')};
  vec2 weave = vMapUv * 4.5;
  float worn = 1.;
  diffuseColor.rgb *= mix(vec3(1.), grainOf(cover, weave), .75);
`
/** La peau reste lisse ; tout le reste prend la trame d’une toile épaisse. */
const survivorBody = /* glsl */`
  int cover = ${layerOf('fabric')};
  vec2 weave = vMapUv * 11.;
  vec3 tone = diffuseColor.rgb / max(max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)), .001);
  float skin = smoothstep(.12, .2, tone.r - tone.g) * smoothstep(.1, .2, tone.g - tone.b) * smoothstep(.06, .16, diffuseColor.r);
  float worn = 1. - skin;
  diffuseColor.rgb *= mix(vec3(1.), grainOf(cover, weave), .7 * worn);
`

/** Ajoute à un personnage la trame de ses vêtements ou de son blindage, et un liseré de ciel qui le détache du décor. */
export function finishFigure(material: T.MeshStandardMaterial, robot: boolean) {
  if (!material.map || !material.normalMap || material.userData.finished) return
  material.userData.finished = true
  material.normalScale.setScalar(1.35)
  if (robot) {
    material.metalness = .42
    material.roughness = .5
  }
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, sheet)
    shader.fragmentShader = surfaceShader + shader.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + (robot ? robotBody : survivorBody))
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
        roughnessFactor = clamp(roughnessFactor + (1. - grainOf(cover, weave).g) * .4 * worn, .18, 1.);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        vec3 grooves = reliefOf(cover, weave, vec3(1., 0., 0.), vec3(0., 1., 0.), ${robot ? '1.8' : '1.3'});
        normal = normalize(normal + tbn * vec3(grooves.xy * worn, 0.));`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        float brink = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.);
        totalEmissiveRadiance += brink * (.35 + .65 * smoothstep(-.3, .8, normal.y)) * vec3(.2, .33, .4) * (.35 + diffuseColor.rgb);`)
  }
  material.customProgramCacheKey = () => robot ? 'robot' : 'survivant'
}
