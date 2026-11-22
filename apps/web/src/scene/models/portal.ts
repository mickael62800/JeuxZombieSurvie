import * as T from 'three'
import type { MeshFactory } from '../meshFactory'

export function drawPortal({ mesh }: MeshFactory, x: number, z: number) {
  const base = mesh(new T.RingGeometry(.29, .36, 36), 0x8b64da, x, .083, z)
  base.rotation.x = -Math.PI / 2
  base.castShadow = false
  const core = mesh(new T.CylinderGeometry(.19, .23, .10, 24), 0x5d438d, x, .113, z)
  core.castShadow = false
  const charged = mesh(new T.RingGeometry(.19, .25, 36), 0xf2b6ff, x, .172, z)
  charged.rotation.x = -Math.PI / 2
  charged.castShadow = false
  charged.visible = false
  return (reserve: number) => { charged.visible = reserve > 0 }
}
