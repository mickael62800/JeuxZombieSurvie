import * as T from 'three'
import type { BoardTile } from '../../board/types'
import type { MeshFactory } from '../meshFactory'

export function drawBarricade({ box, mesh }: MeshFactory, board: T.Group, from: BoardTile, to: BoardTile) {
  const barrier = new T.Group()
  barrier.position.set((from.x + to.x) / 2, .065, (from.z + to.z) / 2)
  if (from.x !== to.x) barrier.rotation.y = Math.PI / 2
  board.add(barrier)

  for (const side of [-1, 1]) box(.08, .42, .13, 0x544137, side * .36, .21, 0, barrier)
  box(.8, .13, .14, 0x874f32, 0, .31, 0, barrier).rotation.z = .13
  box(.8, .11, .13, 0x69442f, 0, .17, 0, barrier).rotation.z = -.11

  for (const [x, height] of [[-.29, .34], [-.1, .45], [.12, .31], [.3, .39]]) {
    const outer = mesh(new T.ConeGeometry(.095, height, 7), 0xf35f27, x, .33 + height / 2, 0, barrier)
    outer.rotation.z = x * .58
    mesh(new T.ConeGeometry(.05, height * .72, 7), 0xffcb61, x, .32 + height * .36, .038, barrier)
  }
}
