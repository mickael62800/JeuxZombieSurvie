import * as T from 'three'
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js'
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js'
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js'

/** Dernière passe : rendu des tons, étalonnage chaud/froid, vignettage et grain contre les paliers. */
const finish = {
  name: 'Finition',
  uniforms: { tDiffuse: { value: null }, time: { value: 0 }, toneMappingExposure: { value: 1.14 }, pixel: { value: new T.Vector2(1, 1) }, sharpen: { value: .6 }, storm: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: /* glsl */`
    #include <common>
    #include <tonemapping_pars_fragment>
    uniform sampler2D tDiffuse;
    uniform float time;
    uniform vec2 pixel;
    uniform float sharpen;
    uniform float storm;
    varying vec2 vUv;
    float grit(vec2 place) { return fract(sin(dot(place, vec2(127.1, 311.7))) * 43758.5453); }
    float veil(vec2 place) {
      vec2 corner = floor(place), inside = smoothstep(0., 1., fract(place));
      return mix(mix(grit(corner), grit(corner + vec2(1., 0.)), inside.x), mix(grit(corner + vec2(0., 1.)), grit(corner + 1.), inside.x), inside.y);
    }
    // Tempête : nappes de sable couchées par le vent, plus denses vers les bords, et filets rapides devant.
    vec3 blowSand(vec3 color) {
      vec2 wind = vec2(vUv.x * 2. + vUv.y * .7, vUv.y * 5. - vUv.x * 1.6);
      float sheets = veil(wind * 1.3 - vec2(time * .9, 0.)) * .6 + veil(wind * vec2(2.4, 3.1) - vec2(time * 1.9, time * .1)) * .4;
      float threads = smoothstep(.72, .98, veil(wind * vec2(5., 46.) - vec2(time * 9., 0.)));
      float density = storm * clamp(.1 + sheets * .46 + .32 * smoothstep(.2, .75, length(vUv - .5)), 0., .86);
      return mix(color, vec3(.62, .42, .25) * (.62 + .6 * sheets), density) + storm * threads * vec3(.16, .115, .07);
    }
    void main() {
      // Accentuation bornée par les points voisins : les détails ressortent sans liseré clair.
      vec3 color = texture2D(tDiffuse, vUv).rgb;
      vec3 up = texture2D(tDiffuse, vUv + vec2(0., pixel.y)).rgb, down = texture2D(tDiffuse, vUv - vec2(0., pixel.y)).rgb;
      vec3 left = texture2D(tDiffuse, vUv - vec2(pixel.x, 0.)).rgb, right = texture2D(tDiffuse, vUv + vec2(pixel.x, 0.)).rgb;
      vec3 low = min(color, min(min(up, down), min(left, right))), high = max(color, max(max(up, down), max(left, right)));
      color = clamp(color + (color - (up + down + left + right) * .25) * sharpen * 1.6, low * .88, high * 1.1);
      if (storm > .002) color = blowSand(color);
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

/**
 * Du plus beau au plus léger. `ratio` : points calculés par point d’écran, le premier cran calcule deux fois plus fin que l’écran puis réduit.
 * `shadows` : une mise à jour des ombres toutes les n images.
 */
const qualities = [
  { ratio: (screen: number) => Math.min(2, screen * 2), samples: 4, shadows: 2, shadowSize: 4096, bloom: true, sharpen: .55 },
  { ratio: (screen: number) => Math.min(1.5, screen * 1.5), samples: 4, shadows: 2, shadowSize: 4096, bloom: true, sharpen: .6 },
  { ratio: (screen: number) => Math.min(1.25, screen), samples: 4, shadows: 2, shadowSize: 2048, bloom: true, sharpen: .7 },
  { ratio: () => 1, samples: 2, shadows: 3, shadowSize: 2048, bloom: true, sharpen: .7 },
  { ratio: () => .8, samples: 0, shadows: 4, shadowSize: 1024, bloom: true, sharpen: .8 },
  { ratio: () => .62, samples: 0, shadows: 6, shadowSize: 1024, bloom: false, sharpen: .8 },
]
/** Durée médiane d’une image au-delà de laquelle on allège, puis en deçà de laquelle on retente mieux. */
const slowFrameMs = 24
const smoothFrameMs = 18
/** Les deux derniers crans sont flous : ils sont réservés aux machines vraiment à la peine. */
const blurryLevel = 4
const crawlingFrameMs = 42
const windowMs = 1500
const settlingMs = 2500
const recoveryMs = 6000
const memory = 'zone04.nettete'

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

  const screen = renderer.getPixelRatio()
  let level = remembered()
  /** Temps fluide exigé avant de remonter : quatre fois plus long après chaque échec. */
  let recovery = recoveryMs
  let climbed = false
  let settled = 0
  let slowWindows = 0
  let smooth = 0
  let elapsed = 0
  let spans: number[] = []
  let frame = 0
  let stormGoal = 0
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
  let drawnAt = 0

  function change(next: number) {
    level = next
    settled = slowWindows = smooth = 0
    apply()
    try { localStorage.setItem(memory, String(level)) } catch { /* Navigation privée : le réglage vaut pour cette visite. */ }
  }

  /** Juge la médiane d’une série d’images : un à-coup isolé, même long, ne change rien. */
  function judge() {
    const median = spans.sort((a, b) => a - b)[spans.length >> 1]
    spans = []
    elapsed = 0
    if (settled < settlingMs) return
    const limit = level + 1 >= blurryLevel ? crawlingFrameMs : slowFrameMs
    slowWindows = median > limit ? slowWindows + 1 : 0
    smooth = median < smoothFrameMs ? smooth + windowMs : 0
    if (slowWindows > 1 && level < qualities.length - 1) {
      if (climbed) recovery *= 4
      climbed = false
      change(level + 1)
    } else if (smooth >= recovery && level > 0) {
      climbed = true
      change(level - 1)
    }
  }

  function apply() {
    const quality = qualities[level]
    for (const buffer of [composer.renderTarget1, composer.renderTarget2]) {
      if (buffer.samples === quality.samples) continue
      buffer.samples = quality.samples
      buffer.dispose()
    }
    composer.setPixelRatio(quality.ratio(screen))
    last.uniforms.sharpen.value = quality.sharpen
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
    setStorm(blowing: boolean) { stormGoal = blowing ? 1 : 0 },
    resize(width: number, height: number) {
      composer.setSize(width, height)
      last.uniforms.pixel.value.set(1 / (width * screen), 1 / (height * screen))
    },
    render(delta: number, time: number) {
      // Sous 45 images par seconde pendant une seconde et demie, l’image passe au cran plus léger.
      // Durée réelle : celle des animations est plafonnée et cacherait une machine très lente.
      const now = performance.now()
      const spent = drawnAt ? now - drawnAt : delta
      drawnAt = now
      if (document.visibilityState === 'visible') {
        spans.push(spent)
        settled += spent
        elapsed += spent
        if (elapsed >= windowMs && spans.length > 2) judge()
      }
      const { shadows } = qualities[level]
      if (shadows > 1 && ++frame % shadows === 0) renderer.shadowMap.needsUpdate = true
      last.uniforms.time.value = calm ? 0 : time
      last.uniforms.storm.value += (stormGoal - last.uniforms.storm.value) * (1 - Math.exp(-delta / 900))
      composer.render(delta / 1000)
    },
    dispose() {
      composer.passes.forEach(pass => pass.dispose())
      composer.dispose()
    },
  }
}
