import * as T from 'three'
import type { Building } from '../../board/types'
import type { MeshFactory } from '../meshFactory'

export function drawBuilding({ box, mesh }: MeshFactory, home: Building) {
  function wall(x: number, z: number, width: number, depth: number, height: number) {
    box(width, height, depth, home.color, x, .065 + height / 2, z)
    box(width + .014, .044, depth + .014, 0xe1cead, x, .087 + height, z)
  }

  const center = home.x + 1
  const front = home.z + home.front * .5
  const back = home.z - home.front * .5
  wall(center, back, 3, .105, .61)
  for (const side of [-1, 1]) {
    wall(center + side * 1.5, home.z, .105, 1, .52)
    wall(center + side * .94, front, 1.1, .105, .47)
    wall(center + side * .5, home.z - home.front * .25, .075, .43, .31)
  }
  box(.76, .028, .24, 0xe6bc75, center, .082, front)

  const left = home.x
  const right = home.x + 2
  const rear = home.z - home.front * .24
  if (home.kind === 'residence') {
    box(.67, .19, .32, 0x596c85, left, .16, rear)
    box(.67, .25, .09, 0x778cad, left, .26, rear - home.front * .125)
    box(.65, .23, .27, 0xd5c6a6, right, .18, rear)
    box(.19, .065, .17, 0x69777b, right + .15, .328, rear)
  } else if (home.kind === 'cafe') {
    for (const x of [left, right]) {
      mesh(new T.CylinderGeometry(.21, .21, .07, 16), 0xd3ae7f, x, .33, rear)
      mesh(new T.CylinderGeometry(.05, .085, .23, 8), 0x5f5449, x, .19, rear)
      for (const offset of [-.29, .29]) box(.14, .13, .16, 0xa77a65, x + offset, .13, rear)
    }
  } else {
    const counter = home.kind === 'workshop' ? 0x65868b : 0xb78a57
    for (const x of [left, right]) {
      box(.61, .27, .34, counter, x, .2, rear)
      box(.28, .09, .19, 0xddd0ae, x + .05, .38, rear)
    }
  }
}
