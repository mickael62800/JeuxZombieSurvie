import * as T from 'three'
import { boardCenter, grid } from '../board/maps'
import { theme } from './scenery/theme'

const { cellScale, columns, rows } = grid

/** Ciel de fin de journée, réduit à ce que les surfaces brillantes ont besoin de refléter. */
function createSkyReflection(renderer: T.WebGLRenderer) {
  const { horizon, zenith } = theme().light
  const sky = new T.Scene()
  const material = new T.ShaderMaterial({
    side: T.BackSide,
    depthWrite: false,
    vertexShader: 'varying vec3 vWay; void main() { vWay = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: /* glsl */`
      varying vec3 vWay;
      void main() {
        vec3 way = normalize(vWay);
        float height = way.y;
        float west = dot(normalize(way.xz + 1e-4), normalize(vec2(-.82, .57))) * .5 + .5;
        west = clamp(west, 0., 1.);
        vec3 horizon = mix(vec3(${horizon[0]}), vec3(${horizon[1]}), pow(west, 3.));
        vec3 color = mix(horizon, vec3(${zenith}), smoothstep(0., .6, height));
        color += vec3(1.4, .7, .32) * smoothstep(.35, .0, abs(height - .34 - .07 * sin(way.x * 9. + way.z * 5.))) * pow(west, 2.) * .55;
        color = mix(color, vec3(.05, .045, .04), smoothstep(.02, -.12, height));
        gl_FragColor = vec4(color, 1.);
      }`,
  })
  const dome = new T.Mesh(new T.SphereGeometry(50, 48, 32), material)
  sky.add(dome)
  const generator = new T.PMREMGenerator(renderer)
  const target = generator.fromScene(sky, .015)
  generator.dispose()
  dome.geometry.dispose()
  material.dispose()
  return target
}

/** Soleil bas et chaud à l’avant gauche, contre un ciel froid : l’heure où les machines s’allument. */
export function createLighting(renderer: T.WebGLRenderer, scene: T.Scene) {
  const reflection = createSkyReflection(renderer)
  scene.environment = reflection.texture
  const { light } = theme()
  scene.environmentIntensity = light.reflection

  const sky = new T.HemisphereLight(light.sky, light.ground, light.fill)
  scene.add(sky)

  const middle = new T.Vector3(boardCenter.x, 0, boardCenter.z).multiplyScalar(cellScale)
  const sun = new T.DirectionalLight(light.sun, light.power)
  sun.position.copy(middle).add(new T.Vector3(-46, 47, 32))
  sun.target.position.copy(middle)
  sun.castShadow = true
  sun.shadow.mapSize.set(4096, 4096)
  const reach = Math.hypot(columns, rows) / 2 * cellScale + 3
  Object.assign(sun.shadow.camera, { left: -reach, right: reach, top: reach * .78, bottom: -reach * .78, near: 10, far: 135 })
  sun.shadow.normalBias = .035
  sun.shadow.bias = -.0004
  sun.shadow.radius = 2.4
  scene.add(sun, sun.target)

  // La carte d’ombre ne couvre que ce que la caméra regarde : moins d’objets à y dessiner et des ombres plus nettes.
  const offset = sun.position.clone().sub(sun.target.position)
  const across = new T.Vector3().crossVectors(new T.Vector3(0, 1, 0), offset).normalize()
  const upward = new T.Vector3().crossVectors(offset, across).normalize()
  const center = new T.Vector3()
  let covered = 0

  return {
    /** `span` : rayon du sol visible autour de `focus`. */
    follow(focus: T.Vector3, span: number) {
      const wanted = Math.min(reach, Math.max(9, span))
      // Le rayon change par paliers, sinon le bord des ombres tremblerait pendant un zoom.
      const step = Math.min(reach, 9 * 1.22 ** Math.ceil(Math.log(wanted / 9) / Math.log(1.22) - 1e-6))
      if (step !== covered) {
        covered = step
        Object.assign(sun.shadow.camera, { left: -step, right: step, top: step, bottom: -step })
        if (step === reach) Object.assign(sun.shadow.camera, { top: reach * .78, bottom: -reach * .78 })
        sun.shadow.camera.updateProjectionMatrix()
        sun.shadow.radius = Math.min(4, 2.4 * Math.sqrt(reach / step))
      }
      const texel = step * 2 / sun.shadow.mapSize.width
      center.copy(step === reach ? middle : focus).setY(0)
      const [side, rise] = [across, upward].map(axis => Math.round(center.dot(axis) / texel) * texel - center.dot(axis))
      center.addScaledVector(across, side).addScaledVector(upward, rise)
      sun.target.position.copy(center)
      sun.position.copy(center).add(offset)
    },
    setShadowSize(size: number) {
      if (sun.shadow.mapSize.width === size) return
      sun.shadow.mapSize.set(size, size)
      sun.shadow.map?.dispose()
      sun.shadow.map = null
    },
    dispose() {
      reflection.dispose()
      sun.shadow.dispose()
    },
  }
}
