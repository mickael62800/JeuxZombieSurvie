import * as T from 'three'
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js'
import { clone } from 'three/addons/utils/SkeletonUtils.js'
import { finishFigure } from './figureFinish'

type Gesture = 'tir' | 'attaque' | 'soin' | 'coup' | 'mort'
type Loop = 'repos' | 'marche' | 'course'

const height = 1.15
const brightness = 1.15
const baseTop = .085
const turnMs = 90
const fade = .16
const downMs = 4500

/** Un fichier n’est lu qu’une fois : chaque pion en reçoit une copie qui partage formes et textures. */
const files = new Map<string, Promise<GLTF>>()
function load(file: string) {
  const known = files.get(file)
  if (known) return known
  const loading = new GLTFLoader().loadAsync(`/models/${file}.glb`)
  files.set(file, loading)
  loading.catch(() => files.delete(file))
  return loading
}

/** Lit les modèles à l’avance, pendant que l’équipe choisit sa mission. */
export const preloadModels = (names: string[]) => names.forEach(name => void load(name).catch(() => undefined))

/** Remplace le corps d’un pion par un personnage animé ; le pion d’origine reste affiché si le modèle manque. */
export function createSurvivor(piece: T.Group, body: T.Object3D[], file: string, { weaponName, pace = 1.05, prepare }: { weaponName?: string; pace?: number; prepare?: (model: T.Object3D) => Promise<unknown> } = {}) {
  const actions = new Map<string, T.AnimationAction>()
  const pending: { gesture: Gesture; towards?: T.Vector3 }[] = []
  let mixer: T.AnimationMixer | undefined
  let model: T.Object3D | undefined
  let weapon: T.Object3D | undefined
  let current: T.AnimationAction | undefined
  let gesture: Gesture | undefined
  let heading = piece.rotation.y
  let speed = 0
  let covered = false
  let near = true
  let armed = true
  let downFor = 0
  let disposed = false

  function release(root: T.Object3D) {
    root.traverse(object => {
      if (!(object instanceof T.Mesh)) return
      object.geometry.dispose()
      if (object instanceof T.SkinnedMesh) object.skeleton.dispose()
      const material = object.material as T.MeshStandardMaterial
      material.map?.dispose()
      material.normalMap?.dispose()
      material.emissiveMap?.dispose()
      material.dispose()
    })
  }

  function play(name: Gesture | Loop, once = false) {
    // Les robots n’ont pas de course : ils accélèrent le pas.
    const next = actions.get(name) ?? (name === 'course' ? actions.get('marche') : undefined)
    if (!next || (next === current && !once)) return
    next.reset().setLoop(once ? T.LoopOnce : T.LoopRepeat, Infinity)
    next.clampWhenFinished = once
    next.timeScale = next === actions.get('marche') ? 1.9 : name === 'course' ? 1.3 : 1
    if (current && current !== next) next.crossFadeFrom(current, fade, false)
    next.play()
    current = next
  }

  load(file).then(async ({ scene, animations }) => {
    if (disposed) return
    model = clone(scene)
    model.scale.setScalar(height)
    model.position.y = baseTop
    model.traverse(object => {
      if (!(object instanceof T.Mesh)) return
      object.castShadow = object.receiveShadow = true
      object.frustumCulled = false
      const material = object.material as T.MeshStandardMaterial
      if (!material.emissiveMap) material.color.setScalar(brightness)
      finishFigure(material, ['rodeur', 'rapide', 'titan'].includes(file))
      if (weaponName && object.name === weaponName) weapon = object
    })
    await prepare?.(model)
    if (disposed) return
    if (weapon) weapon.visible = armed
    mixer = new T.AnimationMixer(model)
    for (const clip of animations) actions.set(clip.name, mixer.clipAction(clip))
    mixer.addEventListener('finished', () => { if (gesture !== 'mort') gesture = undefined })
    for (const part of body) {
      part.removeFromParent()
      if (part instanceof T.Mesh) part.geometry.dispose()
    }
    if (near) piece.add(model)
    play('repos')
  }).catch(cause => console.error(`Modèle « ${file} » indisponible.`, cause))

  function face(point: T.Vector3) {
    const dx = point.x - piece.position.x
    const dz = point.z - piece.position.z
    if (Math.hypot(dx, dz) > .05) heading = Math.atan2(dx, dz)
  }

  return {
    react(next: Gesture, towards?: T.Vector3) {
      if (next === 'mort') pending.length = 0
      pending.push({ gesture: next, towards })
    },
    setArmed(value: boolean) {
      armed = value
      if (weapon) weapon.visible = value
    },
    setCovered(value: boolean) { covered = value },
    /** Hors du champ, le personnage quitte la scène : ni squelette à calculer, ni ombre à dessiner. */
    setNear(value: boolean) {
      if (near === value) return
      near = value
      if (!model || !mixer) return
      if (near) piece.add(model)
      else model.removeFromParent()
    },
    /** Le corps reste visible le temps de la chute, puis disparaît comme les autres pions. */
    isFalling: () => gesture === 'mort' ? downFor < downMs : pending.some(entry => entry.gesture === 'mort'),
    revive() {
      if (gesture === 'mort') gesture = undefined
      downFor = 0
    },
    /** Fait avancer le pion à vitesse constante et choisit le mouvement affiché. */
    update(delta: number, target: T.Vector3) {
      const distance = Math.hypot(target.x - piece.position.x, target.z - piece.position.z)
      if (!gesture && distance > .015) {
        if (!speed) speed = distance > .5 ? Math.max(pace, distance / 1.4) : .45
        face(target)
        piece.position.lerp(target, Math.min(1, speed * delta / 1000 / distance))
        play(speed > .5 ? 'course' : 'marche')
      } else {
        if (!gesture) piece.position.copy(target)
        speed = 0
        if (!gesture && !covered && pending.length) {
          const next = pending.shift()!
          gesture = mixer ? next.gesture : undefined
          if (next.towards) face(next.towards)
          play(next.gesture, true)
        }
        if (!gesture) play('repos')
      }
      if (gesture === 'mort') downFor += delta
      const gap = Math.atan2(Math.sin(heading - piece.rotation.y), Math.cos(heading - piece.rotation.y))
      piece.rotation.y += gap * (1 - Math.exp(-delta / turnMs))
      // Un geste en cours va à son terme, sinon la suite resterait bloquée.
      if (near || gesture) mixer?.update(delta / 1000)
    },
    dispose() {
      disposed = true
      mixer?.stopAllAction()
      if (model) release(model)
    },
  }
}
