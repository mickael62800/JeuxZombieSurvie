import * as T from 'three'
import type { Figurine } from '../../board/types'
import type { MeshFactory } from '../meshFactory'

export function createFigurine({ box, mesh }: MeshFactory, kind: Figurine['kind'], tint = 0x46b6cf) {
  const robot = kind === 'robot'
  const piece = new T.Group()
  piece.rotation.y = robot ? -.36 : .44
  // Socle assombri : sous le soleil bas, la teinte pure virait au fluo.
  const base = new T.Color(tint).multiplyScalar(robot ? .5 : .72).getHex()
  mesh(new T.CylinderGeometry(.34, .38, .085, 32), base, 0, .043, 0, piece)
  for (const foot of [-.12, .12]) box(.15, .28, .19, 0x24313a, foot, .23, 0, piece)
  box(.43, .35, .28, tint, 0, .51, 0, piece)
  for (const arm of [-.28, .28]) box(.13, .27, .16, tint, arm, .5, 0, piece)
  if (robot) {
    box(.39, .27, .31, 0x56494b, 0, .83, 0, piece)
    box(.28, .088, .019, tint, 0, .84, .165, piece)
    box(.035, .16, .035, 0x374850, .12, 1.03, 0, piece)
  } else {
    mesh(new T.SphereGeometry(.19, 20, 12), 0xdfa881, 0, .83, 0, piece)
    mesh(new T.SphereGeometry(.198, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), 0x31444c, 0, .86, 0, piece)
    box(.21, .23, .115, 0x34454d, 0, .53, -.18, piece)
  }
  return piece
}


