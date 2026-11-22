import * as T from 'three'
import type { BoardTile } from '../../board/types'
import type { MeshFactory } from '../meshFactory'

type Hedge = { x: number; z: number; width: number; depth: number }

export function drawHedge({ box, mesh }: MeshFactory, { x, z, width, depth }: Hedge) {
  box(width * .97, .36, depth * .97, 0x375c39, x, .245, z)
  const alongX = width > depth
  for (const offset of [-.31, -.1, .12, .32]) {
    const crown = mesh(new T.IcosahedronGeometry(.16, 1), 0x658c43,
      x + (alongX ? offset * width : 0), .445, z + (alongX ? 0 : offset * depth))
    crown.scale.set(alongX ? 1 : .61, .68, alongX ? .61 : 1)
  }
}

export function drawFloodedRoad({ box }: MeshFactory, tile: BoardTile) {
  const { x, z } = tile
  const ground = box(.97, .13, .97, 0x2d6782, x, 0, z)
  for (const [dx, dz, width] of [[-.18, -.24, .32], [.2, .04, .31], [-.07, .26, .44]]) {
    box(width, .008, .032, 0x8bd8e3, x + dx, .07, z + dz)
  }
  for (const side of [-1, 1]) {
    const slab = box(.22, .09, .38, 0x5b6268, x + side * .368, .087, z + side * .12)
    slab.rotation.y = side * .24
    slab.rotation.z = side * .14
  }
  return ground
}
