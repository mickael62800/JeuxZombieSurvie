import * as T from 'three'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'

export type DiceTone = 'survivor' | 'robot' | 'defense'
export type DiceGroup = { label: string; values: number[]; tone: DiceTone; /** Réussite à partir de cette face. */ threshold?: number }

/** Durée du roulement d’un dé, puis décalage entre deux dés, en millisecondes. */
const rollMs = 760
const staggerMs = 45
const verdictMs = 180
const tableWidth = 10.6
const half = .5

const tones: Record<DiceTone, { body: string; edge: string; pip: string }> = {
  survivor: { body: '#f2dcb0', edge: '#c39a5c', pip: '#2b2320' },
  robot: { body: '#33383d', edge: '#17191c', pip: '#ff5a3c' },
  defense: { body: '#2f7f8f', edge: '#17495a', pip: '#f3fbfa' },
}
const spots = [[], [4], [0, 8], [0, 4, 8], [0, 2, 6, 8], [0, 2, 4, 6, 8], [0, 2, 3, 5, 6, 8]]
/** Faces dans l’ordre de Three.js : +x, −x, +y, −y, +z, −z. Deux faces opposées totalisent sept. */
const faceValues = [3, 4, 1, 6, 2, 5]
const normals = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]].map(axis => new T.Vector3(...axis))
const up = new T.Vector3(0, 1, 0)

export const settleMs = (groups: DiceGroup[]) => rollMs + staggerMs * Math.min(6, Math.max(...groups.map(group => group.values.length)) - 1) + verdictMs

function paintFaces(tone: DiceTone) {
  const size = 128
  const color = document.createElement('canvas')
  color.width = size * 3
  color.height = size * 2
  const relief = color.cloneNode() as HTMLCanvasElement
  const paint = color.getContext('2d')!
  const bumps = relief.getContext('2d')!
  const { body, edge, pip } = tones[tone]
  bumps.fillStyle = '#fff'
  bumps.fillRect(0, 0, relief.width, relief.height)
  for (let value = 1; value <= 6; value++) {
    const left = (value - 1) % 3 * size
    const top = Math.floor((value - 1) / 3) * size
    const shade = paint.createRadialGradient(left + size / 2, top + size / 2, size * .3, left + size / 2, top + size / 2, size * .74)
    shade.addColorStop(0, body)
    shade.addColorStop(1, edge)
    paint.fillStyle = shade
    paint.fillRect(left, top, size, size)
    for (const spot of spots[value]) {
      const x = left + size * (.25 + spot % 3 * .25)
      const y = top + size * (.25 + Math.floor(spot / 3) * .25)
      for (const [layer, ink, radius] of [[paint, pip, .092], [bumps, '#000', .1]] as const) {
        layer.fillStyle = ink
        layer.beginPath()
        layer.arc(x, y, size * radius, 0, Math.PI * 2)
        layer.fill()
      }
    }
  }
  const map = new T.CanvasTexture(color)
  map.colorSpace = T.SRGBColorSpace
  map.anisotropy = 4
  return { map, bumpMap: new T.CanvasTexture(relief) }
}

/** Dé arrondi dont chaque face lit sa case dans la planche des six valeurs. */
function dieShape() {
  const shape = new RoundedBoxGeometry(1, 1, 1, 4, .13)
  const uv = shape.getAttribute('uv') as T.BufferAttribute
  for (const [face, { start, count }] of shape.groups.entries()) {
    const value = faceValues[face] - 1
    for (let index = start; index < start + count; index++) {
      const inset = (part: number) => .012 + part * .976
      uv.setXY(index, (value % 3 + inset(uv.getX(index))) / 3, 1 - (Math.floor(value / 3) + 1 - inset(uv.getY(index))) / 2)
    }
  }
  shape.clearGroups()
  return shape
}

type Die = {
  mesh: T.Mesh<T.BufferGeometry, T.MeshStandardMaterial>; halo: T.Mesh<T.BufferGeometry, T.MeshBasicMaterial>
  from: T.Vector3; to: T.Vector3; axis: T.Vector3; turns: number; rest: T.Quaternion; delay: number; size: number; success?: boolean
}

/** Hauteur des rebonds : chute, puis trois sauts de plus en plus bas. */
function bounce(progress: number) {
  const arcs = [[0, .3, 2.6], [.3, .62, .95], [.62, .83, .3], [.83, .95, .07]] as const
  const arc = arcs.find(([, end]) => progress < end)
  if (!arc) return 0
  const local = (progress - arc[0]) / (arc[1] - arc[0])
  return arc[0] === 0 ? arc[2] * (1 - local * local) : arc[2] * 4 * local * (1 - local)
}

function createTable() {
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' })
  renderer.toneMapping = T.NeutralToneMapping
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFShadowMap
  const canvas = renderer.domElement
  canvas.setAttribute('aria-hidden', 'true')
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(26, 2, 1, 60)
  scene.add(new T.HemisphereLight(0xdcebf2, 0x57412f, 1.7))
  const sun = new T.DirectionalLight(0xffe0b4, 3.1)
  sun.position.set(-4, 9, 5)
  sun.castShadow = true
  sun.shadow.mapSize.set(1024, 1024)
  sun.shadow.radius = 5
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 5, bottom: -5, near: 1, far: 22 })
  scene.add(sun)
  const floor = new T.Mesh(new T.PlaneGeometry(40, 30).rotateX(-Math.PI / 2), new T.ShadowMaterial({ opacity: .5 }))
  floor.receiveShadow = true
  scene.add(floor)

  const shape = dieShape()
  const ring = new T.RingGeometry(.72, .9, 40).rotateX(-Math.PI / 2)
  const faces = Object.fromEntries((Object.keys(tones) as DiceTone[]).map(tone => [tone, paintFaces(tone)])) as Record<DiceTone, ReturnType<typeof paintFaces>>
  const pool: Die[] = []
  let dice: Die[] = []
  let frame = 0
  let started = 0
  const spin = new T.Quaternion()
  const turn = new T.Matrix4()

  function take(index: number): Die {
    pool[index] ??= {
      mesh: new T.Mesh(shape, new T.MeshStandardMaterial({ roughness: .36, metalness: .04, bumpScale: 2.4 })),
      halo: new T.Mesh(ring, new T.MeshBasicMaterial({ transparent: true, depthWrite: false })),
      from: new T.Vector3(), to: new T.Vector3(), axis: new T.Vector3(), turns: 0, rest: new T.Quaternion(), delay: 0, size: 1,
    }
    const die = pool[index]
    die.mesh.castShadow = die.mesh.receiveShadow = true
    scene.add(die.mesh, die.halo)
    return die
  }

  function draw(elapsed: number) {
    for (const die of dice) {
      const progress = T.MathUtils.clamp((elapsed - die.delay) / rollMs, 0, 1)
      const verdict = T.MathUtils.smoothstep(elapsed - die.delay - rollMs, 0, verdictMs)
      const { mesh, halo, size } = die
      const travel = 1 - (1 - Math.min(1, progress / .95)) ** 2.4
      spin.setFromAxisAngle(die.axis, die.turns * (1 - travel))
      mesh.quaternion.multiplyQuaternions(spin, die.rest)
      mesh.position.lerpVectors(die.from, die.to, travel)
      // Le dé pose toujours sur son point le plus bas : il bascule d’arête en arête sans s’enfoncer.
      const { elements } = turn.makeRotationFromQuaternion(mesh.quaternion)
      const lowest = (Math.abs(elements[1]) + Math.abs(elements[5]) + Math.abs(elements[9])) * (half - .13) + .13
      const won = die.success === true ? verdict : 0
      const missed = die.success === false ? verdict : 0
      mesh.position.y = (lowest + bounce(progress)) * size + won * .16
      mesh.scale.setScalar(size * (1 + won * .07 - missed * .08))
      mesh.material.color.setScalar(1 - missed * .62)
      mesh.material.emissive.setRGB(.42 * won, .34 * won, .2 * won)
      halo.position.set(die.to.x, .02, die.to.z)
      halo.scale.setScalar(size * (.7 + .35 * won))
      halo.material.color.setHex(0xffc65c)
      halo.material.opacity = won * .95
      halo.visible = won > 0
    }
    renderer.render(scene, camera)
  }

  return {
    canvas,
    /** Lance les dés dans l’élément donné. Sans animation, ils apparaissent posés. */
    roll(host: HTMLElement, groups: DiceGroup[], still: boolean) {
      cancelAnimationFrame(frame)
      for (const die of dice) scene.remove(die.mesh, die.halo)
      dice = []
      host.append(canvas)
      const width = Math.max(1, host.clientWidth)
      const height = Math.max(1, host.clientHeight)
      renderer.setPixelRatio(Math.min(2, devicePixelRatio))
      renderer.setSize(width, height)
      camera.aspect = width / height
      const distance = tableWidth / (2 * Math.tan(T.MathUtils.degToRad(camera.fov / 2)) * camera.aspect)
      camera.position.set(0, distance * .95 + .5, distance * .31)
      camera.lookAt(0, .5, 0)
      camera.updateProjectionMatrix()

      const usable = tableWidth - 1.3
      const lane = usable / groups.length
      const deep = tableWidth / camera.aspect - .7
      for (const [side, { values, tone, threshold }] of groups.entries()) {
        const middle = (side + .5) * lane - usable / 2
        // Les dés rétrécissent jusqu’à tenir dans leur moitié de table.
        let size = 1.12
        let columns = 1
        for (; size > .4; size -= .06) {
          columns = Math.max(1, Math.floor((lane - .2) / (size * 1.42)))
          if (Math.ceil(values.length / columns) * size * 1.42 <= deep) break
        }
        columns = Math.min(columns, Math.ceil(values.length / Math.ceil(values.length / columns)))
        const rows = Math.ceil(values.length / columns)
        for (const [index, value] of values.entries()) {
          const die = take(dice.length)
          const row = Math.floor(index / columns)
          const inRow = row === rows - 1 ? values.length - row * columns : columns
          const gap = size * 1.42
          die.to.set(middle + (index % columns - (inRow - 1) / 2) * gap, 0, (row - (rows - 1) / 2) * gap)
          const entry = groups.length > 1 && side === 1 ? 1 : -1
          die.from.set(die.to.x + entry * (4.5 + Math.random() * 1.5), 0, die.to.z + (Math.random() - .3) * 2.6)
          die.axis.subVectors(die.to, die.from).normalize().cross(up).negate().normalize()
          die.turns = -(1.9 + Math.random() * .5) * Math.PI * 2
          die.rest.setFromAxisAngle(up, (Math.random() - .5) * .5)
            .multiply(spin.setFromUnitVectors(normals[faceValues.indexOf(value)], up))
          die.delay = Math.min(6, index) * staggerMs
          die.size = size
          die.success = threshold === undefined ? undefined : value >= threshold
          const { map, bumpMap } = faces[tone]
          Object.assign(die.mesh.material, { map, bumpMap, emissiveMap: map })
          dice.push(die)
        }
      }
      const total = settleMs(groups)
      started = performance.now() - (still ? total : 0)
      const step = () => {
        const elapsed = performance.now() - started
        draw(elapsed)
        if (elapsed < total) frame = requestAnimationFrame(step)
      }
      step()
    },
    /** Pose tous les dés tout de suite. */
    skip() { started = -1e6 },
    /** Prépare matières et ombres avant le premier lancer. */
    warm() {
      const die = take(0)
      Object.assign(die.mesh.material, faces.survivor, { emissiveMap: faces.survivor.map })
      Object.values(faces).forEach(({ map, bumpMap }) => { renderer.initTexture(map); renderer.initTexture(bumpMap) })
      renderer.setSize(8, 8)
      renderer.render(scene, camera)
      scene.remove(die.mesh, die.halo)
    },
  }
}

let table: ReturnType<typeof createTable> | undefined
/** Une seule table pour toute la partie : ouvrir un contexte graphique par lancer coûterait une saccade. */
export const diceTable = () => table ??= createTable()
