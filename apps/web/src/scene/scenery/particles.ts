import * as T from 'three'
import { commonShader, type SharedUniforms } from './materials'

/** Emplacement d’une source de feu : `size` 0 l’éteint. */
export type Flame = { x: number; y: number; z: number; size: number; smokeOnly?: boolean }

const perFlame = { flame: 5, ember: 5, smoke: 3 }
const kinds = { flame: 0, ember: 1, smoke: 2, dust: 3 }
const dustCount = 170

/** Flammes, braises, fumée et poussière : des carrés face caméra animés par la carte graphique, en un seul appel. */
export function createParticles(shared: SharedUniforms, capacity: number) {
  const each = perFlame.flame + perFlame.ember + perFlame.smoke
  const count = capacity * each + dustCount
  const origins = new Float32Array(count * 4)
  const traits = new Float32Array(count * 2)
  for (let index = 0; index < count; index++) {
    const slot = index % each
    traits[index * 2] = index >= capacity * each ? kinds.dust : slot < perFlame.flame ? kinds.flame : slot < perFlame.flame + perFlame.ember ? kinds.ember : kinds.smoke
    traits[index * 2 + 1] = (index * .61803) % 1
  }
  for (let index = capacity * each; index < count; index++) {
    origins.set([Math.random() * 40, Math.random() * 4.5, Math.random() * 40, 1], index * 4)
  }
  const geometry = new T.InstancedBufferGeometry()
  geometry.setAttribute('position', new T.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3))
  geometry.setIndex([0, 1, 2, 0, 2, 3])
  const origin = new T.InstancedBufferAttribute(origins, 4)
  geometry.setAttribute('origin', origin)
  geometry.setAttribute('traits', new T.InstancedBufferAttribute(traits, 2))
  geometry.instanceCount = count
  const focus = { value: new T.Vector3() }

  const material = new T.ShaderMaterial({
    uniforms: { ...shared, focus },
    transparent: true,
    depthWrite: false,
    blending: T.CustomBlending,
    blendSrc: T.OneFactor,
    blendDst: T.OneMinusSrcAlphaFactor,
    vertexShader: commonShader + /* glsl */`
      attribute vec4 origin;
      attribute vec2 traits;
      uniform vec3 focus;
      varying vec2 vCorner;
      varying vec4 vLife;
      void main() {
        float kind = traits.x;
        float seed = traits.y;
        float power = origin.w;
        vec3 place = origin.xyz;
        vec2 size = vec2(0.);
        float life = 0.;
        float spin = 0.;
        float a = seed * 6.2832 * 7.;
        if (kind < .5) {
          life = fract(time * (.75 + seed * .5) + seed * 9.);
          place += vec3(cos(a) * .17, 0., sin(a) * .15) * power * (1. - life * .5);
          size = vec2(.52 + .2 * seed, .8 + .45 * fract(seed * 5.)) * power;
          place.y += size.y * .42;
        } else if (kind < 1.5) {
          life = fract(time * (.22 + seed * .25) + seed * 5.);
          place += vec3(sin(a + life * 7.) * .35 + life * .5, life * (1.7 + seed * 1.6), cos(a * 1.7 + life * 5.) * .3 - life * .25) * power;
          size = vec2(.055 * (1. - life * .6));
        } else if (kind < 2.5) {
          life = fract(time * (.1 + seed * .05) + seed * 3.);
          place += vec3(cos(a) * .12 + life * 1.1, .7 + life * 2.6, sin(a) * .12 - life * .7) * power;
          size = vec2(.55 + life * 1.7) * power;
          spin = a + life * 1.5;
        } else {
          vec3 drift = place + vec3(time * .22, sin(time * .3 + a) * .5, time * -.13);
          place.xz = focus.xz + mod(drift.xz - focus.xz, 40.) - 20.;
          place.y = .3 + mod(drift.y, 4.5);
          life = .5 + .5 * sin(time * (.5 + seed) + a);
          size = vec2(.05 + .035 * seed);
        }
        vCorner = position.xy * 2.;
        vLife = vec4(kind, seed, life, power * step(.01, power));
        vec4 view = viewMatrix * vec4(place, 1.);
        vec2 corner = position.xy * size;
        view.xy += mat2(cos(spin), sin(spin), -sin(spin), cos(spin)) * corner;
        view.z += .35;
        gl_Position = power < .01 ? vec4(2., 2., 2., 1.) : projectionMatrix * view;
      }`,
    fragmentShader: commonShader + /* glsl */`
      varying vec2 vCorner;
      varying vec4 vLife;
      void main() {
        float kind = vLife.x;
        float seed = vLife.y;
        float life = vLife.z;
        if (kind < .5) {
          vec2 spot = vCorner;
          float height = spot.y * .5 + .5;
          float lick = texture2D(noiseMap, vec2(spot.x * .16 + seed, height * .22 - time * .42 - seed * 3.)).r;
          spot.x += (lick - .5) * 1.1 * height;
          float width = mix(.86, .1, pow(max(height, 0.), 1.15)) * (1. - .25 * life);
          float body = smoothstep(width, width * .15, abs(spot.x)) * smoothstep(0., .14, height) * smoothstep(1., .45, height + (.5 - lick) * .7);
          float heat = body * (1.15 - height * .75);
          vec3 color = mix(vec3(.85, .09, .01), vec3(1.75, .55, .06), smoothstep(.2, .75, heat));
          color = mix(color, vec3(2.1, 1.25, .35), smoothstep(.8, 1.1, heat));
          gl_FragColor = vec4(color * body * .72, body * .6);
        } else if (kind < 1.5) {
          float body = smoothstep(1., .1, length(vCorner)) * (1. - life);
          gl_FragColor = vec4(vec3(4., 1.4, .3) * body, 0.);
        } else if (kind < 2.5) {
          float puff = texture2D(noiseMap, vCorner * .14 + seed).r;
          float body = smoothstep(1., .15, length(vCorner) + (puff - .5) * .9) * smoothstep(0., .18, life) * (1. - life) * .34;
          vec3 color = mix(vec3(.2, .11, .07), vec3(.06, .065, .07), smoothstep(0., .4, life));
          gl_FragColor = vec4(color * body, body);
        } else {
          float body = smoothstep(1., 0., length(vCorner)) * life * .34;
          gl_FragColor = vec4(vec3(1., .72, .42) * body, 0.);
        }
      }`,
  })
  const mesh = new T.Mesh(geometry, material)
  mesh.frustumCulled = false
  mesh.renderOrder = 5

  return {
    mesh,
    setFlames(flames: Flame[]) {
      for (let slot = 0; slot < capacity; slot++) {
        const flame = flames[slot]
        for (let part = 0; part < each; part++) {
          const shown = flame && !(flame.smokeOnly && part < perFlame.flame + perFlame.ember)
          origins.set(shown ? [flame.x, flame.y, flame.z, flame.size] : [0, 0, 0, 0], (slot * each + part) * 4)
        }
      }
      origin.needsUpdate = true
    },
    follow: (target: T.Vector3) => { focus.value.copy(target) },
  }
}
