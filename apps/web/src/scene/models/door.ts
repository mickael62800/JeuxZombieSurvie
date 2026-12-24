import * as T from 'three'
import { buildingAt, type Door } from '../../board/maps'
import { createAssembly, looks } from '../scenery/shapes'
import { theme } from '../scenery/theme'
import { cell } from '../scenery/stage'

const width = 1.82
const height = 1.96

/** Porte entière dans son cadre. Le panneau invisible reçoit les clics, le battant peint pivote vers l’intérieur. */
export function createDoor(scene: T.Object3D, material: T.Material, door: Door) {
  const building = buildingAt(door.x, Math.round(Number(door.inside.slice(1)) - 5))!
  const { shutter } = theme()
  const hinge = new T.Group()
  hinge.position.set(door.x * cell - width / 2, .085, door.z * cell)
  scene.add(hinge)

  const target = new T.Mesh(new T.BoxGeometry(width, height, .2))
  target.position.set(width / 2, height / 2, 0)
  target.visible = false
  hinge.add(target)

  const leaf = createAssembly()
  leaf.at({ x: width / 2 }, () => {
    const faces = [-1, 1]
    if (building.kind === 'residence') {
      leaf.box(width, height, .09, 0x6b4a34, 0, 0, 0)
      for (const face of faces) {
        for (const x of [-.44, .44]) {
          leaf.box(.62, .72, .03, 0x583a28, x, .16, face * .045)
          leaf.box(.46, .56, .03, 0x75523a, x, .24, face * .055)
          leaf.box(.62, .74, .03, 0x583a28, x, 1.06, face * .045)
          leaf.box(.46, .58, .03, 0x75523a, x, 1.14, face * .055)
        }
        leaf.box(.34, .05, .03, 0x8f8a74, 0, .96, face * .06, { look: looks.metal })
      }
    } else if (building.kind === 'workshop') {
      leaf.box(width, height, .1, 0x5d6a6c, 0, 0, 0, { look: looks.satin })
      for (const face of faces) {
        for (let rib = 0; rib < 9; rib++) leaf.box(width - .12, .05, .035, 0x69787a, 0, .14 + rib * .21, face * .05, { look: looks.metal })
        leaf.box(width - .1, .12, .03, 0x3a4244, 0, .02, face * .055, { look: looks.metal })
        for (let stripe = 0; stripe < 7; stripe++) leaf.box(.12, .11, .012, 0x7c7a66, -.72 + stripe * .24, .025, face * .072, { rz: 0, bevel: 0 })
      }
    } else {
      leaf.box(width, .62, .09, shutter.main, 0, 0, 0)
      leaf.box(width, .14, .09, shutter.main, 0, height - .14, 0)
      for (const x of [-.84, 0, .84]) leaf.box(.14, height, .09, shutter.main, x, 0, 0)
      for (const x of [-.42, .42]) {
        leaf.box(.72, 1.2, .025, 0x6d8d92, x, .62, 0, { look: looks.glass, bevel: 0 })
        leaf.box(.5, .36, .03, shutter.pale, x, .13, .045)
        leaf.box(.5, .36, .03, shutter.pale, x, .13, -.045)
        leaf.box(.78, .05, .05, shutter.main, x, 1.18, 0)
      }
    }
    for (const face of faces) {
      leaf.box(.06, .26, .03, 0x3a3428, .74, .84, face * .07, { look: looks.metal })
      leaf.cylinder(.028, .028, .16, 0xa5987a, .74, 1, face * .12, { rz: Math.PI / 2, sides: 8, look: looks.metal })
    }
  })
  const panel = new T.Mesh(leaf.build(), material)
  panel.castShadow = panel.receiveShadow = true
  hinge.add(panel)

  const inward = Math.round(Number(door.inside.slice(1)) - 5) < door.z ? 1 : -1
  let goal = 0
  let settled = false
  return {
    panel: target,
    setOpen(open: boolean) {
      goal = open ? inward * Math.PI / 2 * .96 : 0
      // Au premier état reçu, la porte prend sa place sans mouvement.
      if (!settled) hinge.rotation.y = goal
      settled = true
    },
    update(delta: number) {
      hinge.rotation.y += (goal - hinge.rotation.y) * (1 - Math.exp(-delta / 170))
    },
  }
}
