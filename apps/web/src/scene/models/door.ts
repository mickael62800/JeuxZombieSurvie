import * as T from 'three'
import type { Door } from '../../board/arcades'
import type { MeshFactory } from '../meshFactory'

export function drawDoor({ box }: MeshFactory, board: T.Group, door: Door) {
  const hinge = new T.Group()
  hinge.position.set(door.x - .35, .065, door.z)
  board.add(hinge)
  const panel = box(.7, .64, .085, 0xb96b35, .35, .32, 0, hinge)
  box(.63, .045, .09, 0xe6ae60, .35, .58, 0, hinge)
  box(.075, .08, .13, 0xffd184, .59, .32, 0, hinge)
  return { panel, setOpen: (open: boolean) => { hinge.rotation.y = open ? Math.PI / 2 : 0 } }
}
