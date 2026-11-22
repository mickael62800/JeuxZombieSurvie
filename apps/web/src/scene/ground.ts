import type { BoardTile } from '../board/types'
import { isAvenue, isMainStreet, isRoad } from '../board/arcades'
import { drawFloodedRoad } from './models/terrain'
import type { MeshFactory } from './meshFactory'

const floors = [0xad8d68, 0xb2a697, 0xa5b8b5]

export function drawGround(factory: MeshFactory, tile: BoardTile) {
  if (tile.surface === 'water') return drawFloodedRoad(factory, tile)
  const { box } = factory
  const { x, z, surface, span } = tile
  const exit = surface === 'exit'
  const size = span - .03
  let color = 0x66884d
  if (exit) color = 0x4b996b
  else if (surface === 'plaza') color = 0xa49883
  else if (surface === 'road') color = z > 4 ? 0x585652 : 0x46525d
  else if (surface === 'garden' && z > 4) color = x < 5 ? 0x708659 : 0x788757
  else if (tile.room !== undefined) color = floors[tile.room]
  const ground = box(size, .13, size, color, x, 0, z)

  if (surface === 'plaza') {
    for (let index = 1; index < span * 3; index++) {
      const offset = index / 3 - span / 2
      box(size, .006, .012, 0x887c6a, x, .067, z + offset)
      box(.012, .006, size, 0x887c6a, x + offset, .067, z)
    }
  }
  if (surface !== 'road' && !exit) return ground
  const asphaltMarking = exit ? 0xccf7c1 : 0xe1d7b8
  const horizontal = isMainStreet(x, z)
  for (const side of [-1, 1]) {
    if (!isRoad(x + side, z)) box(.11, .055, .97, 0xb2aaa0, x + side * .429, .09, z)
    if (!isRoad(x, z + side)) box(.97, .055, .11, 0xb2aaa0, x, .09, z + side * .429)
  }

  if (horizontal && !isAvenue(x, z)) {
    const crossing = isAvenue(x - 1, z) || isAvenue(x + 1, z)
    if (crossing) {
      for (const offset of [-.27, -.09, .09, .27]) {
        box(.27, .008, .072, asphaltMarking, x, .071, z + offset)
      }
    } else {
      box(.32, .008, .042, asphaltMarking, x, .071, z)
    }
  }
  if (!horizontal) box(.042, .008, .34, asphaltMarking, x, .071, z)
  return ground
}




