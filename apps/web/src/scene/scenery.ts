import * as T from 'three'
import { grid, type MapId, plan } from '../board/maps'
import type { BoardTile } from '../board/types'
import { createGround } from './ground'
import { drawArcadesScenery } from './models/arcadesScenery'
import { drawDesertScenery } from './models/desertScenery'
import { drawBarricades } from './models/barricade'
import { drawBuildings } from './models/building'
import { createDoor } from './models/door'
import { dressFigures } from './models/figureFinish'
import { createExit, createHoldBeacon, createPortal, type HoldState } from './models/portal'
import { createSceneryMaterial, createSharedUniforms, maxFigures } from './scenery/materials'
import { createNoise, createNoiseTexture } from './scenery/noise'
import { createParticles, type Flame } from './scenery/particles'
import { createSigns } from './scenery/signs'
import { theme } from './scenery/theme'
import { cell, createStage, type LightSource } from './scenery/stage'
import type { HeightAt } from './scenery/relief'
import type { SurfaceSheet } from './scenery/surfaces'

/** Lampes réelles, prêtées aux sources les plus proches de la vue ; les autres n’ont que leur halo peint. */
const lampCount = 6
const flamesPerFire = 7
/** Côté des morceaux de décor, en unités du monde. */
const chunkSize = 8 * grid.cellScale
const fireCapacity = 10

/** Construit le décor et l’anime. Les cases, les règles et les clics restent l’affaire de `board.ts`. */
export function createScenery(scene: T.Scene, tiles: BoardTile[], sheet: SurfaceSheet, heightAt?: HeightAt) {
  scene.background = new T.Color(theme().surround)
  const noise = createNoise()
  const noiseTexture = createNoiseTexture(noise)
  const shared = createSharedUniforms(noiseTexture, sheet)
  dressFigures(sheet)
  const tileById = new Map(tiles.map(tile => [tile.cell.id, tile]))
  const stage = createStage()

  drawBuildings(stage)
  const barricades = drawBarricades(stage, tileById)
  const columns = tiles.map(tile => tile.x)
  const bounds = { west: Math.min(...columns), east: Math.min(...columns) + grid.columns - 1 }
  const portals = new Map(plan.portals.map(({ cell: id }) => [id, createPortal(stage, scene, shared, tileById.get(id)!, bounds)]))
  const exit = createExit(stage, scene, shared, tiles.find(tile => tile.surface === 'exit')!)
  const showHold = createHoldBeacon(scene, shared)
  const drawScenery: Record<MapId, typeof drawArcadesScenery> = { arcades: drawArcadesScenery, sables: drawDesertScenery }
  drawScenery[plan.id as MapId](stage, tiles)
  const rise = (x: number, z: number) => heightAt?.(x / cell, z / cell) ?? 0
  if (heightAt) for (const assembly of [stage.props, stage.walls, stage.leaves, stage.grass]) assembly.lift(rise)

  const ground = createGround(tiles, noise, sheet, shared, stage.footprints, stage.scorches, heightAt)
  scene.add(ground.group)
  const materials = {
    prop: createSceneryMaterial('prop', shared), wall: createSceneryMaterial('wall', shared), leaf: createSceneryMaterial('leaf', shared),
  }
  for (const [assembly, material, casts] of [
    [stage.props, materials.prop, true], [stage.walls, materials.wall, true], [stage.leaves, materials.leaf, true], [stage.grass, materials.leaf, false],
  ] as const) {
    for (const geometry of assembly.buildChunks(chunkSize)) {
      const mesh = new T.Mesh(geometry, material)
      mesh.castShadow = casts
      mesh.receiveShadow = true
      mesh.matrixAutoUpdate = false
      scene.add(mesh)
    }
  }
  const barriers = barricades.map(({ key, props, flames, light }) => {
    const mesh = new T.Mesh(props.build(), materials.prop)
    mesh.castShadow = mesh.receiveShadow = true
    scene.add(mesh)
    return { key, mesh, flames, light, down: false }
  })
  const signs = createSigns(stage.signs, shared)
  scene.add(signs.mesh, stage.glows.build(shared))

  const particles = createParticles(shared, stage.flames.length + barriers.flatMap(({ flames }) => flames).length + fireCapacity * flamesPerFire + plan.portals.length)
  particles.setFlames([...stage.flames, ...barriers.flatMap(({ flames }) => flames)])
  scene.add(particles.mesh)

  const doors = plan.buildDoors().map(door => ({ door, ...createDoor(scene, materials.prop, door) }))

  const lamps = Array.from({ length: lampCount }, () => {
    const lamp = new T.PointLight(0xffffff, 0, 8.5, 1.7)
    scene.add(lamp)
    return { lamp, source: undefined as LightSource | undefined }
  })
  let fires: LightSource[] = []
  let fireFlames: Flame[] = []
  const sabotaged = new Set<string>()
  let clock = 0

  const standing = () => barriers.filter(({ down }) => !down)

  function refreshFlames() {
    const smoke = [...sabotaged].map((id): Flame => {
      const tile = tileById.get(id)!
      return { x: tile.x * cell, y: .1, z: tile.z * cell, size: .8, smokeOnly: true }
    })
    particles.setFlames([...stage.flames, ...standing().flatMap(({ flames }) => flames), ...fireFlames, ...smoke])
  }

  /** Prête chaque lampe à la source la plus proche encore sans lampe, en fondu. */
  function lendLamps(delta: number, focus: T.Vector3) {
    const wanted = [...stage.lights, ...standing().map(({ light }) => light), ...fires]
      .map(source => ({ source, away: Math.hypot(source.x - focus.x, source.z - focus.z) - (fires.includes(source) ? 9 : 0) }))
      .sort((a, b) => a.away - b.away).slice(0, lampCount).map(({ source }) => source)
    const waiting = wanted.filter(source => lamps.every(entry => entry.source !== source))
    const ease = 1 - Math.exp(-delta / 160)
    for (const entry of lamps) {
      const { lamp } = entry
      const keep = entry.source && wanted.includes(entry.source)
      let goal = 0
      if (keep) goal = entry.source!.power * tremble(entry.source!)
      lamp.intensity += (goal - lamp.intensity) * ease
      if (!keep && lamp.intensity < .15 && waiting.length) {
        entry.source = waiting.shift()!
        lamp.position.set(entry.source.x, entry.source.y, entry.source.z)
        lamp.color.set(entry.source.color)
        lamp.distance = entry.source.reach ?? 8.5
        lamp.intensity = 0
      }
    }
  }

  function tremble({ phase, x }: LightSource) {
    if (!phase || !shared.restless.value) return 1
    if (phase < 0) return .82 + .13 * Math.sin(clock * 11 + x) + .1 * Math.sin(clock * 23.7 + x * 2)
    // Même formule que `flicker` dans les nuanceurs.
    const wave = Math.sin(Math.floor(clock * 17 + phase * 97) * 12.9898) * 43758.5453
    const cut = wave - Math.floor(wave)
    const burst = (clock * (.07 + phase * .09) + phase * 7.31) % 1
    return burst >= .66 && cut >= .45 ? .18 : 1
  }

  return {
    doors,
    setReserve(id: string, reserve: number, closed = false) {
      portals.get(id)?.setReserve(reserve, closed)
      if (sabotaged.has(id) === closed) return
      if (closed) sabotaged.add(id)
      else sabotaged.delete(id)
      refreshFlames()
    },
    /** Une barricade enfoncée s’affaisse et s’éteint. */
    setBroken(broken: Record<string, boolean>) {
      let changed = false
      for (const barrier of barriers) {
        const down = !!broken[barrier.key]
        if (down !== barrier.down) changed = true
        barrier.down = down
      }
      if (changed) refreshFlames()
    },
    setExitOpen: exit.setOpen,
    setHold: (hold?: HoldState) => showHold(hold && tileById.get(hold.cell), hold),
    setFires(cells: string[]) {
      const flames: Flame[] = []
      fires = []
      for (const id of cells.slice(0, fireCapacity)) {
        const tile = tileById.get(id)
        if (!tile) continue
        const [x, z] = [tile.x * cell, tile.z * cell]
        fires.push({ x, y: 1.5 + rise(x, z), z, color: 0xffa066, power: 4.2, phase: -1, reach: 4.4 })
        for (let index = 0; index < flamesPerFire; index++) {
          const angle = index / flamesPerFire * Math.PI * 2 + .4
          const reach = (.86 + index % 2 * .13) * tile.span ** .5
          const [px, pz] = [x + Math.cos(angle) * reach, z + Math.sin(angle) * reach]
          flames.push({ x: px, y: .1 + rise(px, pz), z: pz, size: Math.sin(angle) > .2 ? .42 : .9 })
        }
      }
      fireFlames = flames
      refreshFlames()
    },
    /** `figures` : centres des pions visibles, pour ouvrir le feuillage devant eux. */
    update(delta: number, camera: T.Camera, focus: T.Vector3, figures: T.Vector3[]) {
      clock += delta / 1000
      shared.time.value = clock
      camera.getWorldDirection(shared.towardsCamera.value).negate()
      for (let index = 0; index < maxFigures; index++) {
        const figure = figures[index]
        if (figure) shared.figures.value[index].copy(figure)
        else shared.figures.value[index].set(0, -100, 0)
      }
      shared.figureCount.value = Math.min(figures.length, maxFigures)
      particles.follow(focus)
      lendLamps(delta, focus)
      doors.forEach(door => door.update(delta))
      for (const { mesh, down } of barriers) mesh.scale.y += ((down ? .13 : 1) - mesh.scale.y) * (1 - Math.exp(-delta / 120))
      portals.forEach(portal => portal.update(delta))
    },
    dispose() {
      ground.dispose()
      signs.dispose()
      noiseTexture.dispose()
      sheet.texture.dispose()
      Object.values(materials).forEach(material => material.dispose())
      scene.traverse(object => {
        if (object instanceof T.Mesh && (object.material instanceof T.ShaderMaterial || object.material instanceof T.MeshBasicMaterial)) object.material.dispose()
      })
    },
  }
}
