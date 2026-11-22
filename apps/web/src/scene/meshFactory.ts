import * as T from 'three'

export function createMeshFactory(board: T.Group) {
  const materials = new Map<number, T.MeshStandardMaterial>()
  function material(color: number) {
    let result = materials.get(color)
    if (!result) {
      result = new T.MeshStandardMaterial({ color, roughness: .83 })
      materials.set(color, result)
    }
    return result
  }

  function mesh(geometry: T.BufferGeometry, color: number, x: number, y: number, z: number, parent: T.Object3D = board) {
    const item = new T.Mesh(geometry, material(color))
    item.position.set(x, y, z)
    item.castShadow = true
    item.receiveShadow = true
    parent.add(item)
    return item
  }

  function box(w: number, h: number, d: number, color: number, x: number, y: number, z: number, parent?: T.Object3D) {
    return mesh(new T.BoxGeometry(w, h, d), color, x, y, z, parent)
  }

  return {
    mesh,
    box,
    dispose() {
      materials.forEach(item => item.dispose())
    },
  }
}

export type MeshFactory = ReturnType<typeof createMeshFactory>
