import * as T from 'three'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js'
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'

/** Dernière passe : rendu des tons, étalonnage chaud/froid, vignettage et grain contre les paliers. */
const finish = {
  name: 'Finition',
  uniforms: { tDiffuse: { value: null }, time: { value: 0 }, toneMappingExposure: { value: 1.14 } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: /* glsl */`
    #include <common>
    #include <tonemapping_pars_fragment>
    uniform sampler2D tDiffuse;
    uniform float time;
    varying vec2 vUv;
    void main() {
      vec3 color = texture2D(tDiffuse, vUv).rgb;
      float corner = length((vUv - .5) * vec2(1.05, 1.));
      color *= 1. - .42 * smoothstep(.42, .85, corner);
      color = NeutralToneMapping(color);
      float light = dot(color, vec3(.2126, .7152, .0722));
      color = mix(color * vec3(.88, 1.01, 1.12), color * vec3(1.05, 1., .94), smoothstep(.02, .4, light));
      color = mix(vec3(light), color, 1.07);
      gl_FragColor = linearToOutputTexel(vec4(max(color, 0.), 1.));
      gl_FragColor.rgb += (fract(sin(dot(gl_FragCoord.xy + mod(time, 7.), vec2(12.9898, 78.233))) * 43758.5453) - .5) * .014;
    }`,
}

/** Du plus beau au plus léger. `shadows` : une mise à jour des ombres toutes les n images. */
const qualities = [
  { ratio: 2, samples: 4, shadows: 2, shadowSize: 4096, bloom: true },
  { ratio: 1.25, samples: 4, shadows: 2, shadowSize: 2048, bloom: true },
  { ratio: 1, samples: 2, shadows: 3, shadowSize: 2048, bloom: true },
  { ratio: .8, samples: 0, shadows: 4, shadowSize: 1024, bloom: true },
  { ratio: .62, samples: 0, shadows: 6, shadowSize: 1024, bloom: false },
]
const slowFrameMs = 22
/** Au-delà, l’image est si lente qu’on descend de deux crans d’un coup. */
const crawlingFrameMs = 60
const patienceMs = 1500
const settlingMs = 2500
const memory = 'zone04.qualite'

function remembered() {
  // On retente un cran au-dessus à chaque visite : la lenteur venait peut-être d’un autre programme.
  try { return Math.min(qualities.length - 1, Math.max(0, Number(localStorage.getItem(memory) ?? 0) - 1)) } catch { return 0 }
}

/** Chaîne de rendu : scène lissée, halo des seules sources vives, finition. Se simplifie si la machine peine. */
export function createRendering(renderer: T.WebGLRenderer, scene: T.Scene, camera: T.Camera, setShadowSize: (size: number) => void) {
  const target = new T.WebGLRenderTarget(1, 1, { type: T.HalfFloatType, samples: 4 })
  const composer = new EffectComposer(renderer, target)
  const main = new RenderPass(scene, camera)
  const bloom = new UnrealBloomPass(new T.Vector2(1, 1), .42, .62, 1.05)
  const last = new ShaderPass(finish)
  composer.addPass(main)
  composer.addPass(bloom)
  composer.addPass(last)

  const sharpest = renderer.getPixelRatio()
  let level = remembered()
  let slow = 0
  let settled = 0
  let average = 16
  let frame = 0
  let drawnAt = 0

  function apply() {
    const quality = qualities[level]
    for (const buffer of [composer.renderTarget1, composer.renderTarget2]) {
      if (buffer.samples === quality.samples) continue
      buffer.samples = quality.samples
      buffer.dispose()
    }
    composer.setPixelRatio(Math.min(sharpest, quality.ratio))
    bloom.enabled = quality.bloom
    setShadowSize(quality.shadowSize)
    renderer.shadowMap.autoUpdate = quality.shadows === 1
    renderer.shadowMap.needsUpdate = true
  }
  apply()

  return {
    /** Prépare les nuanceurs en parallèle, sans figer la page. */
    prepare(object: T.Object3D = scene) {
      const current = renderer.getRenderTarget()
      renderer.setRenderTarget(composer.renderTarget1)
      const ready = renderer.compileAsync(object, camera, scene)
      renderer.setRenderTarget(current)
      return ready
    },
    resize(width: number, height: number) {
      composer.setSize(width, height)
    },
    render(delta: number, time: number) {
      // Sous 45 images par seconde pendant une seconde et demie, l’image passe au cran plus léger.
      // Durée réelle : celle des animations est plafonnée et cacherait une machine très lente.
      const now = performance.now()
      const spent = drawnAt ? Math.min(1000, now - drawnAt) : delta
      drawnAt = now
      settled += spent
      average += (spent - average) * (1 - Math.exp(-spent / 270))
      slow = settled > settlingMs && average > slowFrameMs && document.visibilityState === 'visible' ? slow + spent : 0
      if (slow > patienceMs && level < qualities.length - 1) {
        level = Math.min(qualities.length - 1, level + (average > crawlingFrameMs ? 2 : 1))
        slow = settled = 0
        average = 16
        apply()
        try { localStorage.setItem(memory, String(level)) } catch { /* Navigation privée : le réglage vaut pour cette visite. */ }
      }
      const { shadows } = qualities[level]
      if (shadows > 1 && ++frame % shadows === 0) renderer.shadowMap.needsUpdate = true
      last.uniforms.time.value = time
      composer.render(delta / 1000)
    },
    dispose() {
      composer.passes.forEach(pass => pass.dispose())
      composer.dispose()
    },
  }
}
