import { barricades } from '../../board/arcades'
import type { BoardTile } from '../../board/types'
import { createRandom } from '../scenery/random'
import { createAssembly, looks } from '../scenery/shapes'
import { cell, setDown, type LightSource, type Stage } from '../scenery/stage'
import { tyre } from './furniture'

/** Barricade montée par les habitants : table renversée, planches, portière, pneus, fût en feu. Chacune garde sa forme, ses flammes et sa lumière, car un Titan peut l’enfoncer. */
export function drawBarricades(stage: Stage, tileById: Map<string, BoardTile>) {
  const wood = 0x6b4a32
  const charred = 0x352a24
  const shared = stage.props
  const result = barricades.flatMap(barricade => {
    const from = tileById.get(barricade.from)
    const to = tileById.get(barricade.to)
    if (!from || !to) return []
    const k = stage.props = createAssembly()
    const flames: Stage['flames'] = []
    const random = createRandom(barricade.from + barricade.to)
    const x = (from.x + to.x) / 2
    const z = (from.z + to.z) / 2
    const turn = from.x !== to.x ? Math.PI / 2 : 0
    setDown(stage, x, z, turn, [2.35, .6], () => {
      k.box(1.15, .72, .06, 0x5e4230, -.38, .04, .12, { rx: -.2, rz: .04 })
      for (const dx of [-.86, .1]) k.box(.05, .05, .5, 0x4a3326, dx, .62, -.1, { rx: -.2, bevel: .01 })
      for (const [y, tilt, tint] of [[.18, .1, wood], [.44, -.13, 0x7a573b], [.72, .07, charred], [.94, -.05, wood]] as const) {
        k.box(random.range(1.9, 2.2), .13, .045, tint, random.range(-.08, .08), y, .24, { rz: tilt, bevel: .012 })
      }
      for (const [dx, lean] of [[-.95, .08], [-.1, -.1], [.92, .05]]) k.box(.11, 1.16, .09, charred, dx, 0, .16, { rz: lean, rx: -.05, bevel: .015 })
      for (const dx of [-.6, .55]) k.box(.09, 1.15, .07, wood, dx, 0, -.38, { rx: .5, bevel: .015 })
      // Portière de voiture appuyée contre les planches.
      k.at({ x: .56, y: .02, z: .34, rx: -.16, rz: -.08 }, () => {
        k.box(.86, .5, .07, 0x55706e, 0, 0, 0, { look: looks.satin, bevel: .03 })
        k.box(.05, .36, .05, 0x55706e, -.4, .48, 0, { look: looks.satin })
        k.box(.05, .38, .05, 0x55706e, .3, .47, 0, { rz: .38, look: looks.satin })
        k.box(.66, .045, .05, 0x55706e, -.09, .82, 0, { look: looks.satin })
        k.box(.16, .03, .03, 0x868c8c, .24, .38, .045, { look: looks.metal, bevel: 0 })
      })
      tyre(k, -.92, 0, .3, true, .3)
      tyre(k, -.86, .2, .27, true, 1.1)
      tyre(k, .98, 0, .24, false, .2, true)
      for (let bag = 0; bag < 5; bag++) k.box(.44, .17, .26, 0x77705a, -.62 + (bag % 3) * .46 + (bag > 2 ? .22 : 0), bag > 2 ? .15 : 0, -.24, { ry: random.range(-.2, .2), bevel: .07 })
      // Fût percé où brûle encore le feu.
      k.cylinder(.2, .19, .62, 0x5a3b2e, .12, .02, -.12, { sides: 14, look: looks.rust })
      for (const y of [.06, .3, .58]) k.cylinder(.21, .21, .03, 0x4a3027, .12, y, -.12, { sides: 14, look: looks.rust })
      for (const [dx, y] of [[-.98, .7], [.4, 1]]) k.cable([[dx, y, .28], [dx + .4, y - .22, .33], [dx + .8, y - .05, .28]], .01, 0x6d7371, { look: looks.metal })
    })
    const c = Math.cos(turn)
    const s = Math.sin(turn)
    for (const [dx, dy, dz, size] of [[.12, .56, -.12, .82], [-.72, .45, .05, .55], [.72, .5, .02, .6], [-.3, .7, .1, .42]]) {
      flames.push({ x: x * cell + dx * c + dz * s, y: .06 + dy, z: z * cell - dx * s + dz * c, size })
    }
    stage.glows.pool(x * cell, .125, z * cell, 1.7, 0xff9a5a, .24, .53)
    const light: LightSource = { x: x * cell, y: 1.1, z: z * cell, color: 0xffb27c, power: 3.4, phase: -1, reach: 3.6 }
    stage.scorches.push({ x, z, size: .42 })
    return [{ key: [barricade.from, barricade.to].sort().join(':'), props: k, flames, light }]
  })
  stage.props = shared
  return result
}
