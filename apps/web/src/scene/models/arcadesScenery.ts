import * as T from 'three'
import type { MeshFactory } from '../meshFactory'

export function drawArcadesScenery({ box, mesh }: MeshFactory, board: T.Group, cellScale: number) {
  function tree(x: number, z: number) {
    mesh(new T.CylinderGeometry(.065, .1, .6, 8), 0x76543f, x, .36, z)
    mesh(new T.IcosahedronGeometry(.42, 1), 0x477b48, x, .79, z)
    mesh(new T.IcosahedronGeometry(.31, 1), 0x729e54, x - .16, 1.01, z - .08)
  }

  // A town square occupies the open block between the main street and the east avenue.
  for (const [x, z] of [[1.9,-.65],[3.2,.9],[5.75,-.55],[-.25,3.75],[8.2,-.5],[11.7,.7],[14.6,-.65],[16.1,.8],[18.8,3.5]]) tree(x, z)
  for (const x of [1.55, 3.25]) {
    box(.56, .09, .2, 0xa67c54, x, .24, .5)
    for (const leg of [-.18, .18]) box(.065, .16, .15, 0x475358, x + leg, .15, .5)
  }
  mesh(new T.CylinderGeometry(.35, .39, .15, 24), 0xb3aea2, 2.43, .145, .42)
  mesh(new T.CylinderGeometry(.27, .27, .012, 24), 0x76aab2, 2.43, .227, .42)

  for (const [x, z] of [[-5.45,8.2],[-2.7,8],[-1.5,10.4],[2.5,7.3],[9.7,10.2],[11.2,7.8],[15.7,7.4],[18.7,11.2]]) tree(x, z)
  for (const x of [5.75, 7.85]) {
    box(.74, .08, .39, 0x866247, x, .27, 10.55)
    for (const offset of [-.25, .25]) box(.08, .19, .22, 0x4f5454, x + offset, .155, 10.55)
  }
  box(.45, .19, .45, 0x777d72, 6.63, .16, 11.37)
  mesh(new T.IcosahedronGeometry(.24, 1), 0x577746, 6.63, .46, 11.37)

  for (const [x, z] of [[-4.4,-1.56],[-2.44,2.4],[.44,-2.42],[3.44,2.42],[4.43,.55],[10.4,-1.6],[15.37,-2.73],[17.4,2.4]]) {
    mesh(new T.CylinderGeometry(.027, .045, .6, 8), 0x52636a, x, .39, z)
    box(.19, .09, .15, 0xf1d78b, x, .73, z)
  }

  for (const [x, z, color] of [[-4.7,2.17,0x769e9b],[2.8,-2.18,0xb48258],[4.13,.4,0x8293ae]]) {
    const vehicle = new T.Group()
    vehicle.position.set(x, .07, z)
    if (x > 4) vehicle.rotation.y = Math.PI / 2
    vehicle.scale.set(1 / cellScale, 1, 1 / cellScale)
    board.add(vehicle)
    box(.65, .15, .32, color, 0, .105, 0, vehicle)
    box(.32, .15, .28, 0x50636b, -.035, .22, 0, vehicle)
    for (const wheelX of [-.21, .21]) {
      for (const wheelZ of [-.145, .145]) box(.12, .13, .095, 0x293236, wheelX, .068, wheelZ, vehicle)
    }
  }

}


