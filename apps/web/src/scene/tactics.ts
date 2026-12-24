import * as T from 'three'
import type { BoardTile } from '../board/types'
import type { GameState } from '../../../../packages/protocol/game'
import type { MeshFactory } from './meshFactory'

const relayColor = 0xff4d5e
const reactorColor = 0xff5a26
const fallenColor = 0xff8fc4
const blastMs = 900

/** Boule de feu : cœur blanc, volutes orange qui s’ouvrent en montant. */
function blastMaterial() {
  return new T.ShaderMaterial({
    transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { progress: { value: 0 } },
    vertexShader: /* glsl */`
      varying vec3 vFacing; varying vec3 vSpot;
      void main() {
        vSpot = position;
        vec4 seen = modelViewMatrix * vec4(position, 1.);
        vFacing = vec3(dot(normalize(normalMatrix * normal), vec3(0., 0., 1.)));
        gl_Position = projectionMatrix * seen;
      }`,
    fragmentShader: /* glsl */`
      uniform float progress; varying vec3 vFacing; varying vec3 vSpot;
      void main() {
        float swirl = .5 + .5 * sin(vSpot.x * 9. + sin(vSpot.y * 7. - progress * 9.) * 2.) * sin(vSpot.z * 8. + vSpot.y * 6. - progress * 7.);
        float body = pow(clamp(vFacing.x, 0., 1.), 1.7);
        float burn = smoothstep(progress * 1.25 - .25, progress * 1.25 + .2, swirl * .6 + body * .5);
        vec3 fire = mix(vec3(1.6, .32, .05), vec3(3.4, 2.3, 1.1), body * (1. - progress));
        gl_FragColor = vec4(fire * body * burn * (1. - progress * progress) * 1.4, 1.);
      }`,
  })
}

/** Repères de tactique : liaisons des Rôdeurs, réacteurs instables, alliés à relever et explosions. */
export function createTactics(factory: MeshFactory, board: T.Group, tileById: Map<string, BoardTile>) {
  const layer = new T.Group()
  layer.userData.sol = true
  board.add(layer)
  const blasts: { shell: T.Mesh; wave: T.Mesh; material: T.ShaderMaterial; age: number; reach: number }[] = []
  let pulsing: T.Mesh[] = []
  let seen: number | undefined
  let drawn = ''
  let clock = 0

  function clear() {
    layer.traverse(object => { if (object instanceof T.Mesh) object.geometry.dispose() })
    layer.clear()
    pulsing = []
  }

  function link(from: BoardTile, to: BoardTile) {
    const [dx, dz] = [to.x - from.x, to.z - from.z]
    const length = Math.hypot(dx, dz)
    const dashes = Math.floor(length / .3)
    for (let dash = 1; dash < dashes; dash++) {
      const step = dash / dashes
      const mark = factory.signal(new T.PlaneGeometry(.15, .035), relayColor, from.x + dx * step, .134, from.z + dz * step, layer)
      mark.rotation.z = -Math.atan2(dz, dx)
    }
  }

  return {
    setState(state: GameState) {
      const relays = state.phase === 'players' ? state.options.relays : []
      const reactors = state.enemies.filter(enemy => enemy.hp > 0 && enemy.overheat).map(({ cell }) => cell)
      const fallen = state.players.filter(player => player.hp <= 0).map(({ cell }) => cell)
      const next = JSON.stringify([relays, reactors, fallen])
      if (next !== drawn) {
        drawn = next
        clear()
        for (const { cell, target } of relays) {
          const [from, to] = [tileById.get(cell), tileById.get(target)]
          if (!from || !to) continue
          pulsing.push(factory.ring(.37, .4, relayColor, from.x, .127, from.z, layer))
          if (from !== to) link(from, to)
        }
        for (const cell of new Set(reactors)) {
          const tile = tileById.get(cell)
          if (tile) pulsing.push(factory.ring(tile.span * .44, tile.span * .49, reactorColor, tile.x, .129, tile.z, layer))
        }
        for (const cell of new Set(fallen)) {
          const tile = tileById.get(cell)
          if (!tile) continue
          factory.ring(.2, .23, fallenColor, tile.x, .131, tile.z, layer)
          factory.signal(new T.PlaneGeometry(.22, .06), fallenColor, tile.x, .132, tile.z, layer)
          factory.signal(new T.PlaneGeometry(.06, .22), fallenColor, tile.x, .133, tile.z, layer)
        }
      }
      // Au premier état reçu, les explosions déjà passées ne se rejouent pas.
      const latest = Math.max(0, ...state.blasts.map(({ sequence }) => sequence))
      if (seen !== undefined && latest > seen) for (const blast of state.blasts) {
        const tile = tileById.get(blast.cell)
        if (!tile) continue
        const material = blastMaterial()
        const shell = new T.Mesh(new T.SphereGeometry(1, 28, 18), material)
        shell.position.set(tile.x, .2, tile.z)
        const wave = factory.ring(.9, 1, reactorColor, tile.x, .135, tile.z)
        board.add(shell)
        blasts.push({ shell, wave, material, age: 0, reach: tile.span / 2 + .9 })
      }
      seen = Math.max(latest, seen ?? 0)
    },
    update(delta: number) {
      clock += delta / 1000
      pulsing.forEach(ring => ring.scale.setScalar(1 + .05 * Math.sin(clock * 6)))
      for (const blast of [...blasts]) {
        blast.age += delta
        const progress = Math.min(1, blast.age / blastMs)
        const size = blast.reach * (1 - (1 - progress) ** 3)
        blast.shell.scale.set(size * .85, size * 1.5, size * .85)
        blast.wave.scale.setScalar(size * 1.15)
        blast.wave.visible = progress < .7
        blast.material.uniforms.progress.value = progress
        if (progress < 1) continue
        blast.shell.removeFromParent()
        blast.shell.geometry.dispose()
        blast.wave.removeFromParent()
        blast.wave.traverse(object => { if (object instanceof T.Mesh) object.geometry.dispose() })
        blast.material.dispose()
        blasts.splice(blasts.indexOf(blast), 1)
      }
    },
    dispose: () => blasts.forEach(({ material }) => material.dispose()),
  }
}
