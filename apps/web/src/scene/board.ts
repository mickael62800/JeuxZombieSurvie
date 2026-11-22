import * as T from 'three'
import type { GameState } from '../../../../packages/protocol/game'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

import { barricades, boardCenter, buildDoors, buildHedges, buildTiles, district, portalDefinitions, type Door } from '../board/arcades'
import { enemyAppearance } from '../board/enemies'
import { survivorColor } from '../board/survivors'
import type { BoardTile, Cell } from '../board/types'
import { createMeshFactory } from './meshFactory'
import { drawPortal } from './models/portal'
import { drawGround } from './ground'
import { drawDoor } from './models/door'
import { drawHedge } from './models/terrain'
import { drawBarricade } from './models/barricade'
import { drawBuilding } from './models/building'
import { drawArcadesScenery } from './models/arcadesScenery'
import { createFigurine } from './models/figurine'

export function createBoard(host: HTMLElement, onSelect: (cell: Cell) => void, onDoor: (door: Door) => void) {
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.shadowMap.enabled = true
  host.append(renderer.domElement)

  const scene = new T.Scene()
  const { cellScale, columns, rows } = district
  const board = new T.Group()
  board.scale.set(cellScale, 1, cellScale)
  scene.add(board)
  const camera = new T.OrthographicCamera(-8, 8, 8, -8, .1, 200)
  camera.position.set(7 + boardCenter.x, 23, 14 + boardCenter.z).multiplyScalar(cellScale)
  const controls = new OrbitControls(camera, renderer.domElement)
  controls.enablePan = true
  controls.enableDamping = true
  controls.minZoom = .25
  controls.maxZoom = 2.7
  controls.minPolarAngle = .25
  controls.maxPolarAngle = 1.38
  controls.target.set(boardCenter.x * cellScale, .25, boardCenter.z * cellScale)
  controls.update()
  controls.saveState()

  scene.add(new T.HemisphereLight(0xe1f6ff, 0x655364, 2))
  const sun = new T.DirectionalLight(0xffdfad, 2.7)
  sun.position.set(-4 + boardCenter.x, 12, 6 + boardCenter.z).multiplyScalar(cellScale)
  sun.target.position.copy(controls.target)
  scene.add(sun.target)
  sun.castShadow = true
  sun.shadow.mapSize.set(2048, 2048)
  const shadowSpan = (columns / 2 + 3) * cellScale
  Object.assign(sun.shadow.camera, { left: -shadowSpan, right: shadowSpan, top: shadowSpan, bottom: -shadowSpan })
  sun.shadow.normalBias = .025
  scene.add(sun)

  const factory = createMeshFactory(board)
  const { box } = factory
  box(columns + .25, .25, rows + .25, 0x202d30, boardCenter.x, -.42, boardCenter.z)
  box(columns + .04, .26, rows + .04, 0x42565a, boardCenter.x, -.2, boardCenter.z)

  const tileByMesh = new Map<T.Object3D, BoardTile>()
  const tiles = buildTiles()
  const tileById = new Map(tiles.map(tile => [tile.cell.id, tile]))
  for (const tile of tiles) {
    tileByMesh.set(drawGround(factory, tile), tile)
  }
  const doors = buildDoors().map(door => ({ door, ...drawDoor(factory, board, door) }))
  const doorByMesh = new Map<T.Object3D, Door>(doors.map(({ panel, door }) => [panel, door]))
  const openDoors = new Set<string>()
  const pickable = [...tileByMesh.keys(), ...doorByMesh.keys()]
  district.buildings.forEach(building => drawBuilding(factory, building))
  drawArcadesScenery(factory, board, cellScale)
  for (const hedge of buildHedges(tiles)) drawHedge(factory, hedge)
  for (const barricade of barricades) {
    const from = tileById.get(barricade.from)
    const to = tileById.get(barricade.to)
    if (from && to) drawBarricade(factory, board, from, to)
  }
  const portalIndicators = new Map(portalDefinitions.map(portal => {
    const tile = tileById.get(portal.cell)!
    return [portal.cell, drawPortal(factory, tile.x, tile.z)]
  }))

  function placeFigurine(kind: 'survivor' | 'robot', x: number, z: number, scale = 1, tint?: number) {
    const piece = createFigurine(factory, kind, tint)
    piece.position.set(x, .07, z)
    piece.scale.set(scale / cellScale, scale, scale / cellScale)
    board.add(piece)
    return { piece, target: piece.position.clone() }
  }

  const pieces = district.figurines.map(({ kind, x, z }, index) => placeFigurine(kind, x, z, 1, survivorColor(index + 1)))
  const overviewTarget = controls.target.clone()
  const viewTarget = overviewTarget.clone()
  const cameraDelta = new T.Vector3()
  const cameraRight = new T.Vector3()
  const cameraUp = new T.Vector3()
  let follow = true
  let manualView = false
  const followZoom = 1.48
  let focusIndex: number | undefined
  let arrivalTile: BoardTile | undefined

  function releaseCamera() {
    manualView = true
  }

  function dragCamera(event: PointerEvent) {
    if (event.buttons && Math.hypot(event.clientX - start.x, event.clientY - start.y) > 6) releaseCamera()
  }

  function updateCamera(delta: number) {
    if (!manualView) {
      const focus = follow && focusIndex !== undefined ? pieces[focusIndex] : undefined
      if (follow && arrivalTile) viewTarget.set(arrivalTile.x * cellScale, .3, arrivalTile.z * cellScale)
      else if (focus) viewTarget.set(focus.piece.position.x * cellScale, .3, focus.piece.position.z * cellScale)
      else if (!follow) viewTarget.copy(overviewTarget)
      const smoothing = 1 - Math.exp(-delta / 330)
      cameraDelta.copy(viewTarget).sub(controls.target).multiplyScalar(smoothing)
      controls.target.add(cameraDelta)
      camera.position.add(cameraDelta)
      cameraRight.setFromMatrixColumn(camera.matrixWorld, 0)
      cameraUp.setFromMatrixColumn(camera.matrixWorld, 1)
      const extent = (axis: T.Vector3) =>
        (Math.abs(axis.x) * (columns + .5) + Math.abs(axis.z) * (rows + .5)) * cellScale / 2 + Math.abs(axis.y) * 1.5
      const overviewZoom = .91 * Math.min(camera.right / extent(cameraRight), camera.top / extent(cameraUp))
      const desiredZoom = follow && (arrivalTile || focus) ? followZoom : overviewZoom
      camera.zoom += (desiredZoom - camera.zoom) * smoothing
      camera.updateProjectionMatrix()
    }
    controls.update()
  }

  const noiseMarkers = new Map<string, T.Mesh[]>()
  function updateNoiseMarkers(state: GameState) {
    for (const rings of noiseMarkers.values()) rings.forEach(ring => { ring.visible = false })
    for (const noise of state.noises ?? []) {
      const tile = tileById.get(noise.cell)
      if (!tile) continue
      let rings = noiseMarkers.get(noise.cell)
      if (!rings) {
        rings = [.12, .19, .26].map(radius => {
          const ring = factory.mesh(new T.RingGeometry(radius, radius + .02, 24), 0xffa459, tile.x, .087, tile.z)
          ring.rotation.x = -Math.PI / 2
          ring.castShadow = false
          return ring
        })
        noiseMarkers.set(noise.cell, rings)
      }
      rings.forEach((ring, index) => { ring.visible = index < noise.level })
    }
  }

  const fireMarkers = new Map<string, T.Mesh>()
  function updateFireMarkers(state: GameState) {
    for (const marker of fireMarkers.values()) marker.visible = false
    for (const fire of state.fires) {
      const tile = tileById.get(fire.cell)
      if (!tile) continue
      let marker = fireMarkers.get(fire.cell)
      if (!marker) {
        const radius = tile.span * .4
        marker = factory.mesh(new T.RingGeometry(radius - .055, radius, 32), 0xf75827, tile.x, .09, tile.z)
        marker.rotation.x = -Math.PI / 2
        marker.castShadow = false
        fireMarkers.set(fire.cell, marker)
      }
      marker.visible = true
    }
  }

  const missionMarkers = new Map<string, T.Mesh>()
  function updateMissionMarkers(state: GameState) {
    for (const item of state.mission.objects) {
      const tile = tileById.get(item.cell)
      if (!tile) continue
      let marker = missionMarkers.get(item.cell)
      if (!marker) {
        marker = factory.mesh(new T.RingGeometry(.30, .35, 32), 0xffd36a, tile.x, .082, tile.z)
        marker.rotation.x = -Math.PI / 2
        marker.castShadow = false
        missionMarkers.set(item.cell, marker)
      }
      marker.visible = !item.found
    }
  }

  const activeRing = factory.mesh(new T.RingGeometry(.41, .49, 36), 0xf1b95c, 0, .017, 0, pieces[0].piece)
  activeRing.rotation.x = -Math.PI / 2
  activeRing.castShadow = false
  activeRing.visible = false

  const highlight = box(1, .008, 1, 0xf1b95c, 0, .071, 0)
  highlight.material = new T.MeshStandardMaterial({ color: 0xf1b95c, transparent: true, opacity: .28, depthWrite: false })
  highlight.visible = false
  highlight.castShadow = false
  const ray = new T.Raycaster()
  let start = new T.Vector2()
  let targeting = false
  const attackMarkers = new Map<string, T.Mesh>()

  function setAttackZones(cells: string[], enabled: boolean) {
    targeting = enabled
    const visible = new Set(cells)
    for (const [cell, marker] of attackMarkers) marker.visible = visible.has(cell)
    for (const cell of cells) {
      const tile = tileById.get(cell)
      if (!tile || attackMarkers.has(cell)) continue
      const radius = tile.span * .43
      const marker = factory.mesh(new T.RingGeometry(radius - .06, radius, 32), 0xff6359, tile.x, .105, tile.z)
      marker.rotation.x = -Math.PI / 2
      marker.castShadow = false
      attackMarkers.set(cell, marker)
    }
  }

  function pointerDown(event: PointerEvent) {
    start.set(event.clientX, event.clientY)
  }
  function select(event: PointerEvent) {
    if (!event.isPrimary || event.button !== 0 || start.distanceTo(new T.Vector2(event.clientX, event.clientY)) > 6) return
    const rect = renderer.domElement.getBoundingClientRect()
    ray.setFromCamera(new T.Vector2(
      (event.clientX - rect.left) / rect.width * 2 - 1,
      -(event.clientY - rect.top) / rect.height * 2 + 1,
    ), camera)
    const hit = ray.intersectObjects(pickable, false).find(({ object }) => {
      const door = doorByMesh.get(object)
      return !door || (!targeting && !openDoors.has(door.id))
    })
    const door = hit && doorByMesh.get(hit.object)
    if (door) {
      onDoor(door)
      return
    }
    const tile = hit && tileByMesh.get(hit.object)
    if (!tile) return
    highlight.position.set(tile.x, .071, tile.z)
    const size = tile.span - .03
    highlight.scale.set(size, 1, size)
    highlight.visible = !targeting
    onSelect(tile.cell)
  }
  renderer.domElement.addEventListener('pointerdown', pointerDown)
  renderer.domElement.addEventListener('pointerup', select)
  renderer.domElement.addEventListener('pointermove', dragCamera)
  renderer.domElement.addEventListener('wheel', releaseCamera, { passive: true })

  function resize() {
    const { clientWidth: width, clientHeight: height } = host
    if (!width || !height) return
    const aspect = width / height
    const span = cellScale * Math.max(7.9, 8.25 / aspect)
    camera.left = -span * aspect
    camera.right = span * aspect
    camera.top = span
    camera.bottom = -span
    camera.updateProjectionMatrix()
    renderer.setSize(width, height, false)
  }
  const observer = new ResizeObserver(resize)
  observer.observe(host)
  resize()
  let lastFrame: number | undefined
  renderer.setAnimationLoop(time => {
    const delta = lastFrame === undefined ? 16.7 : Math.min(50, time - lastFrame)
    lastFrame = time
    const smoothing = 1 - Math.exp(-delta / 115)
    for (const { piece, target } of pieces) piece.position.lerp(target, smoothing)
    updateCamera(delta)
    renderer.render(scene, camera)
  })

  return {
    setAttackZones,
    setState(state: GameState, focusCell?: string) {
      updateFireMarkers(state)
      updateMissionMarkers(state)
      updateNoiseMarkers(state)
      const nextArrival = focusCell ? tileById.get(focusCell) : undefined
      if (follow && arrivalTile !== nextArrival) manualView = false
      arrivalTile = nextArrival
      for (const { door, setOpen } of doors) {
        const open = state.doors[door.id]
        setOpen(open)
        if (open) openDoors.add(door.id)
        else openDoors.delete(door.id)
      }
      for (const portal of state.portals) {
        portalIndicators.get(portal.cell)?.(portal.reserve.reduce((sum, count) => sum + count, 0))
      }

      const units = [...state.players, ...state.enemies]
      const occupied = new Map<string, number[]>()
      for (const [index, unit] of units.entries()) {
        const tile = tileById.get(unit.cell)
        if (!tile) continue
        if (!pieces[index]) {
          const enemy = state.enemies[index - state.players.length]
          pieces[index] = placeFigurine('robot', tile.x, tile.z, enemy.kind === 3 ? 1.4 : 1, enemyAppearance[enemy.kind].color)
        }
        pieces[index].piece.visible = unit.hp > 0
        if (unit.hp > 0) {
          const group = occupied.get(unit.cell) ?? []
          group.push(index)
          occupied.set(unit.cell, group)
        }
      }

      for (const [id, group] of occupied) {
        const tile = tileById.get(id)!
        const columns = Math.ceil(Math.sqrt(group.length))
        const rows = Math.ceil(group.length / columns)
        const spacing = Math.min(.32, (tile.span - .25) / Math.max(columns, rows))
        for (const [slot, index] of group.entries()) {
          const x = (slot % columns - (columns - 1) / 2) * spacing
          const z = (Math.floor(slot / columns) - (rows - 1) / 2) * spacing
          pieces[index].target.set(tile.x + x, .07, tile.z + z)
        }
      }

      const nextFocus = state.phase === 'players' ? state.active - 1
        : state.phase === 'enemies' && state.activeEnemy ? state.players.length + state.activeEnemy - 1 : undefined
      if (nextFocus !== undefined && nextFocus !== focusIndex) {
        focusIndex = nextFocus
        manualView = false
      }
      activeRing.visible = nextFocus !== undefined
      if (nextFocus !== undefined) pieces[nextFocus].piece.add(activeRing)
    },
    setFollow(value: boolean) {
      follow = value
      manualView = false
    },
    dispose() {
      observer.disconnect()
      renderer.setAnimationLoop(null)
      controls.dispose()
      renderer.domElement.removeEventListener('pointerdown', pointerDown)
      renderer.domElement.removeEventListener('pointerup', select)
      renderer.domElement.removeEventListener('pointermove', dragCamera)
      renderer.domElement.removeEventListener('wheel', releaseCamera)
      scene.traverse(object => {
        if (object instanceof T.Mesh || object instanceof T.LineSegments) object.geometry.dispose()
      })
      highlight.material.dispose()
      factory.dispose()
      sun.shadow.dispose()
      renderer.dispose()
      renderer.domElement.remove()
    },
  }
}
















