import * as T from 'three'
import type { GameState } from '../../../../packages/protocol/game'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

import { boardCenter, type Door, grid, plan } from '../board/maps'
import { enemyAppearance } from '../board/enemies'
import { survivorColor } from '../board/survivors'
import type { BoardTile, Cell } from '../board/types'
import { createMeshFactory } from './meshFactory'
import { createTileTargets } from './ground'
import { createLighting } from './lighting'
import { createRendering } from './rendering'
import { createScenery } from './scenery'
import { createRelief } from './scenery/relief'
import type { SurfaceSheet } from './scenery/surfaces'
import { createTactics } from './tactics'
import { createFigurine } from './models/figurine'
import { createSurvivor } from './models/survivor'

export function createBoard(host: HTMLElement, sheet: SurfaceSheet, onSelect: (cell: Cell) => void, onDoor: (door: Door) => void) {
  const renderer = new T.WebGLRenderer({ powerPreference: 'high-performance' })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.shadowMap.enabled = true
  // Lire le journal de chaque nuanceur fige la page : utile seulement pendant le développement.
  renderer.debug.checkShaderErrors = import.meta.env.DEV
  host.append(renderer.domElement)

  const scene = new T.Scene()
  const { cellScale, columns, rows } = grid
  const board = new T.Group()
  board.scale.set(cellScale, 1, cellScale)
  scene.add(board)
  const camera = new T.OrthographicCamera(-8, 8, 8, -8, .1, 200)
  camera.position.set(7 + boardCenter.x, 23, 14 + boardCenter.z).multiplyScalar(cellScale)
  const controls = new OrbitControls(camera, renderer.domElement)
  controls.enablePan = true
  controls.enableDamping = true
  controls.minZoom = .25
  controls.maxZoom = 4.5
  controls.minPolarAngle = .25
  controls.maxPolarAngle = 1.38
  controls.target.set(boardCenter.x * cellScale, .25, boardCenter.z * cellScale)
  controls.update()
  controls.saveState()

  const lighting = createLighting(renderer, scene)
  const rendering = createRendering(renderer, scene, camera, lighting.setShadowSize)

  const tiles = plan.buildTiles()
  const heightAt = createRelief(tiles)
  const factory = createMeshFactory(board, heightAt)
  const tileById = new Map(tiles.map(tile => [tile.cell.id, tile]))
  const tileByMesh = createTileTargets(board, tiles)
  const scenery = createScenery(scene, tiles, sheet, heightAt)
  const { doors } = scenery
  const tactics = createTactics(factory, board, tileById)
  const doorByMesh = new Map<T.Object3D, Door>(doors.map(({ panel, door }) => [panel, door]))
  const openDoors = new Set<string>()
  const pickable = [...tileByMesh.keys(), ...doorByMesh.keys()]

  function placeFigurine(kind: 'survivor' | 'robot', x: number, z: number, scale = 1, tint?: number) {
    const piece = createFigurine(factory, kind, tint)
    piece.position.set(x, .07, z)
    piece.scale.set(scale / cellScale, scale, scale / cellScale)
    board.add(piece)
    return { piece, target: piece.position.clone() }
  }

  const pieces = [1, 2, 3].map(player => placeFigurine('survivor', plan.start.x, plan.start.z, 1, survivorColor(player)))
  // Le premier enfant d’un pion est son socle, gardé pour la couleur du joueur.
  const survivors = [{ file: 'tireuse', weaponName: 'Fusil' }, { file: 'medecin' }, { file: 'combattant' }]
    .map(({ file, weaponName }, index) => createSurvivor(pieces[index].piece, pieces[index].piece.children.slice(1), file, { weaponName, prepare: rendering.prepare }))
  // Modèles animés des robots, par numéro de pion.
  const robotFiles: Partial<Record<keyof typeof enemyAppearance, string>> = { 1: 'rodeur', 2: 'rapide', 3: 'titan' }
  const robots = new Map<number, ReturnType<typeof createSurvivor>>()
  /** Cases par seconde : un robot finit son pas avant le suivant. */
  const robotPace = 1.6
  let previous: GameState | undefined
  const overviewTarget = controls.target.clone()
  const viewTarget = overviewTarget.clone()
  const cameraDelta = new T.Vector3()
  const cameraRight = new T.Vector3()
  const cameraUp = new T.Vector3()
  let follow = true
  let manualView = false
  /** Cadrages, du plus large au plus serré. */
  const zooms = { far: 1.25, arrival: 2.1, close: 2.7 }
  let desiredZoom = 1
  /** Rayon du sol visible autour du point visé, marge comprise. */
  let viewSpan = Infinity
  let hunted: number | undefined
  const framed: T.Vector3[] = []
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
      framed.length = 0
      if (follow && arrivalTile) framed.push(new T.Vector3(arrivalTile.x, 0, arrivalTile.z))
      else if (focus) {
        framed.push(focus.piece.position)
        // Pendant le tour des robots, le survivant menacé reste dans l’image avec eux.
        if (hunted !== undefined) framed.push(pieces[hunted].piece.position)
        for (const cell of aimedCells) framed.push(centerOf(cell)!)
      }
      if (framed.length) {
        const [xs, zs] = [framed.map(({ x }) => x), framed.map(({ z }) => z)]
        viewTarget.set((Math.min(...xs) + Math.max(...xs)) / 2 * cellScale, .3, (Math.min(...zs) + Math.max(...zs)) / 2 * cellScale)
      } else if (!follow) viewTarget.copy(overviewTarget)
      const smoothing = 1 - Math.exp(-delta / 330)
      cameraDelta.copy(viewTarget).sub(controls.target).multiplyScalar(smoothing)
      controls.target.add(cameraDelta)
      camera.position.add(cameraDelta)
      cameraRight.setFromMatrixColumn(camera.matrixWorld, 0)
      cameraUp.setFromMatrixColumn(camera.matrixWorld, 1)
      const extent = (axis: T.Vector3) =>
        (Math.abs(axis.x) * (columns + .5) + Math.abs(axis.z) * (rows + .5)) * cellScale / 2 + Math.abs(axis.y) * 1.5
      const overviewZoom = .91 * Math.min(camera.right / extent(cameraRight), camera.top / extent(cameraUp))
      if (!framed.length) desiredZoom = overviewZoom
      else if (arrivalTile) desiredZoom = zooms.arrival
      else {
        const room = (axis: T.Vector3) => Math.max(...framed.map(({ x, z }) =>
          Math.abs((x * cellScale - viewTarget.x) * axis.x + (z * cellScale - viewTarget.z) * axis.z))) + 2.6 * cellScale
        desiredZoom = T.MathUtils.clamp(Math.min(camera.right / room(cameraRight), camera.top / room(cameraUp)), zooms.far, zooms.close)
      }
      camera.zoom += (desiredZoom - camera.zoom) * smoothing
      camera.updateProjectionMatrix()
    }
    controls.update()
    const slope = Math.max(.35, Math.sin(Math.PI / 2 - controls.getPolarAngle()))
    viewSpan = Math.hypot(camera.right, camera.top / slope) / camera.zoom + 3
    lighting.follow(controls.target, viewSpan)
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
          const ring = factory.ring(radius, radius + .024, 0xffa459, tile.x, .122, tile.z)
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
        marker = factory.ring(radius - .055, radius, 0xf75827, tile.x, .125, tile.z)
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
        marker = factory.ring(.30, .35, 0xffd36a, tile.x, .119, tile.z)
        missionMarkers.set(item.cell, marker)
      }
      marker.visible = !item.found
    }
  }

  /** Anneau jaune sous le robot que la Tireuse a marqué. */
  const marks = new Map<number, T.Mesh>()
  const activeRing = factory.ring(.41, .49, 0xf1b95c, 0, .06, 0, pieces[0].piece)
  activeRing.visible = false

  const highlight = factory.signal(heightAt ? new T.PlaneGeometry(1, 1, 16, 16) : new T.PlaneGeometry(1, 1), 0xf1b95c, 0, .116, 0)
  highlight.material = new T.MeshBasicMaterial({ color: 0xf1b95c, transparent: true, opacity: .3, depthWrite: false })
  highlight.visible = false
  const ray = new T.Raycaster()
  let start = new T.Vector2()
  let targeting = false
  const attackMarkers = new Map<string, T.Mesh>()
  let aimedCells: string[] = []

  function setAttackZones(cells: string[], enabled: boolean) {
    targeting = enabled
    aimedCells = enabled ? cells.filter(cell => tileById.has(cell)) : []
    if (enabled) manualView = false
    const visible = new Set(cells)
    for (const [cell, marker] of attackMarkers) marker.visible = visible.has(cell)
    for (const cell of cells) {
      const tile = tileById.get(cell)
      if (!tile || attackMarkers.has(cell)) continue
      const radius = tile.span * .43
      const marker = factory.ring(radius - .06, radius, 0xff6359, tile.x, .13, tile.z)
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
    highlight.position.set(tile.x, .116, tile.z)
    const size = tile.span - .03
    highlight.scale.set(size, size, 1)
    factory.drape(highlight.geometry, tile.x, tile.z, size)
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
    rendering.resize(width, height)
  }
  const observer = new ResizeObserver(resize)
  observer.observe(host)
  resize()
  let lastFrame: number | undefined
  let compiled = false
  // Le message d’attente reste affiché jusqu’à la première image, la plus longue à dessiner.
  let firstImage: (() => void) | undefined
  const prepared = new Promise<void>(resolve => { firstImage = resolve })
  void rendering.prepare().catch(() => undefined).then(() => { compiled = true })
  const figures: T.Vector3[] = []
  renderer.setAnimationLoop(time => {
    const delta = lastFrame === undefined ? 16.7 : Math.min(50, time - lastFrame)
    lastFrame = time
    const smoothing = 1 - Math.exp(-delta / 115)
    for (const [index, survivor] of survivors.entries()) {
      survivor.update(delta, pieces[index].target)
      if (previous && previous.players[index].hp <= 0) pieces[index].piece.visible = survivor.isFalling()
    }
    for (const [index, { piece, target }] of pieces.entries()) {
      if (index < survivors.length) continue
      const robot = robots.get(index)
      if (!robot) {
        piece.position.lerp(target, smoothing)
        continue
      }
      robot.update(delta, target)
      if (previous && previous.enemies[index - previous.players.length]?.hp <= 0) piece.visible = robot.isFalling()
    }
    if (heightAt) for (const { piece: { position } } of pieces) position.y = .07 + heightAt(position.x, position.z)
    updateCamera(delta)
    for (const [index, { piece }] of pieces.entries()) {
      const { x, z } = piece.position
      const near = piece.visible && Math.hypot(x * cellScale - controls.target.x, z * cellScale - controls.target.z) < viewSpan
      const figure = index < survivors.length ? survivors[index] : robots.get(index)
      figure?.setNear(near)
    }
    const visible = pieces.filter(({ piece }) => piece.visible)
    visible.forEach(({ piece: { position } }, index) => figures[index] = (figures[index] ?? new T.Vector3()).set(position.x * cellScale, position.y + 1.03, position.z * cellScale))
    figures.length = visible.length
    tactics.update(delta)
    scenery.update(delta, camera, controls.target, figures)
    if (!compiled) return
    rendering.render(delta, time / 1000)
    firstImage?.()
    firstImage = undefined
  })

  function centerOf(cell: string) {
    const tile = tileById.get(cell)
    return tile && new T.Vector3(tile.x, 0, tile.z)
  }

  function animateSurvivors(state: GameState) {
    const combat = state.combat && state.combat.sequence !== previous?.combat?.sequence ? state.combat : undefined
    for (const [index, survivor] of survivors.entries()) {
      const player = state.players[index]
      const hands = [player.left, player.right].map(item => item ? state.catalog[item] : undefined)
      survivor.setArmed(hands.some(card => card?.mode === 'ranged'))
      if (player.hp > 0) survivor.revive()
      if (!previous) pieces[index].piece.position.copy(pieces[index].target)
      const before = previous?.players[index]
      if (!previous || !before || before.hp <= 0) continue
      if (previous.phase === 'players' && previous.active === index + 1) {
        const target = combat && centerOf(combat.target.replace('Case ', ''))
        if (combat && (player.classId === 'medic' || player.classId === 'brawler')) survivor.react('attaque', target)
        if (player.classId === 'medic') {
          const risen = state.players.some((ally, slot) => ally.hp > 0 && previous!.players[slot].hp <= 0)
          const boosted = state.players.some((ally, slot) => ally.buffs.rush && !previous!.players[slot].buffs.rush)
          if (risen || boosted || player.usedSkills.some((used, tier) => used && !before.usedSkills[tier])) {
            const healed = state.players.find((ally, slot) => ally.hp > previous!.players[slot].hp)
            survivor.react('soin', healed && healed.cell !== player.cell ? centerOf(healed.cell) : undefined)
          }
        } else if (player.classId === 'brawler') {
          const shoved = state.enemies.find((enemy, slot) => enemy.stunned && !previous!.enemies[slot]?.stunned)
          if (shoved) survivor.react('attaque', centerOf(shoved.cell))
        } else if (combat?.ranged) survivor.react('tir', target)
      }
      if (player.hp <= 0) survivor.react('mort')
      else if (player.hp < before.hp) survivor.react('coup')
    }
    animateRobots(state)
    previous = state
  }

  function animateRobots(state: GameState) {
    for (const [index, robot] of robots) {
      const slot = index - state.players.length
      const enemy = state.enemies[slot]
      const before = previous?.enemies[slot]
      if (!enemy || !before || before.hp <= 0) continue
      if (enemy.hp <= 0) robot.react('mort')
      else if (enemy.hp < before.hp) robot.react('coup')
      const victim = state.phase === 'enemies' && state.activeEnemy === slot + 1
        ? state.players.find((player, number) => player.hp < previous!.players[number].hp) : undefined
      if (victim) robot.react('attaque', victim.cell !== enemy.cell ? centerOf(victim.cell) : undefined)
    }
  }

  return {
    /** Tenue quand la première image est dessinée. */
    prepared,
    setAttackZones,
    setCovered: (value: boolean) => [...survivors, ...robots.values()].forEach(figure => figure.setCovered(value)),
    setState(state: GameState, focusCell?: string) {
      rendering.setStorm(!!state.storm?.active)
      updateFireMarkers(state)
      scenery.setBroken(state.broken)
      tactics.setState(state)
      scenery.setFires(state.fires.map(({ cell }) => cell))
      scenery.setExitOpen(!!state.mission.exit)
      scenery.setHold(state.mission.hold)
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
        scenery.setReserve(portal.cell, portal.reserve.reduce((sum, count) => sum + count, 0), portal.closed)
      }

      const units = [...state.players, ...state.enemies]
      const occupied = new Map<string, number[]>()
      for (const [index, unit] of units.entries()) {
        const tile = tileById.get(unit.cell)
        if (!tile) continue
        if (!pieces[index]) {
          const enemy = state.enemies[index - state.players.length]
          pieces[index] = placeFigurine('robot', tile.x, tile.z, enemy.kind === 3 ? 1.55 : 1, enemyAppearance[enemy.kind].color)
          const file = robotFiles[enemy.kind]
          if (file) robots.set(index, createSurvivor(pieces[index].piece, pieces[index].piece.children.slice(1), file, { pace: robotPace, prepare: rendering.prepare }))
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

      for (const [index, { piece }] of pieces.entries()) {
        const marked = state.enemies[index - state.players.length]?.marked === true
        if (marked && !marks.has(index)) marks.set(index, factory.ring(.5, .56, 0xffe14d, 0, .062, 0, piece))
        const mark = marks.get(index)
        if (mark) mark.visible = marked
      }

      animateSurvivors(state)
      const nextFocus = state.phase === 'players' ? state.active - 1
        : state.phase === 'enemies' && state.activeEnemy ? state.players.length + state.activeEnemy - 1 : undefined
      hunted = undefined
      if (state.phase === 'enemies' && nextFocus !== undefined) {
        const from = pieces[nextFocus].target
        const away = (index: number) => Math.hypot(pieces[index].target.x - from.x, pieces[index].target.z - from.z)
        const alive = state.players.flatMap(({ hp }, index) => hp > 0 ? [index] : []).sort((a, b) => away(a) - away(b))
        if (alive.length && away(alive[0]) < 7) hunted = alive[0]
      }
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
      survivors.forEach(survivor => survivor.dispose())
      robots.forEach(robot => robot.dispose())
      renderer.domElement.removeEventListener('pointerdown', pointerDown)
      renderer.domElement.removeEventListener('pointerup', select)
      renderer.domElement.removeEventListener('pointermove', dragCamera)
      renderer.domElement.removeEventListener('wheel', releaseCamera)
      scenery.dispose()
      scene.traverse(object => {
        if (object instanceof T.Mesh || object instanceof T.LineSegments) object.geometry.dispose()
      })
      highlight.material.dispose()
      factory.dispose()
      tactics.dispose()
      lighting.dispose()
      rendering.dispose()
      renderer.dispose()
      renderer.domElement.remove()
    },
  }
}
















