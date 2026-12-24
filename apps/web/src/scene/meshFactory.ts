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

  const signals = new Map<number, { lit: T.MeshBasicMaterial; hidden: T.MeshBasicMaterial }>()
  const outline = new T.MeshBasicMaterial({ color: 0x05090b, transparent: true, opacity: .62, depthWrite: false })

  /** Marqueur de jeu plat : insensible à l’éclairage, et deviné en transparence là où le décor le cache. */
  function signal(geometry: T.BufferGeometry, color: number, x: number, y: number, z: number, parent: T.Object3D = board) {
    let paint = signals.get(color)
    if (!paint) {
      const vivid = new T.Color(color).multiplyScalar(1.3)
      paint = {
        lit: new T.MeshBasicMaterial({ color: vivid }),
        hidden: new T.MeshBasicMaterial({ color: vivid, transparent: true, opacity: .42, depthFunc: T.GreaterDepth, depthWrite: false }),
      }
      signals.set(color, paint)
    }
    const item = new T.Mesh(geometry, paint.lit)
    item.position.set(x, y, z)
    item.rotation.x = -Math.PI / 2
    const ghost = new T.Mesh(geometry, paint.hidden)
    ghost.renderOrder = 4
    item.add(ghost)
    parent.add(item)
    return item
  }

  /** Anneau de jeu cerné de sombre, lisible sur tous les sols. */
  function ring(inner: number, outer: number, color: number, x: number, y: number, z: number, parent?: T.Object3D) {
    const item = signal(new T.RingGeometry(inner, outer, 48), color, x, y, z, parent)
    const border = Math.min(.018, (outer - inner) * .5)
    const edge = new T.Mesh(new T.RingGeometry(inner - border, outer + border, 48), outline)
    edge.position.z = -.004
    edge.renderOrder = 1
    item.add(edge)
    return item
  }

  return {
    mesh,
    box,
    ring,
    signal,
    dispose() {
      signals.forEach(({ lit, hidden }) => { lit.dispose(); hidden.dispose() })
      outline.dispose()
      materials.forEach(item => item.dispose())
    },
  }
}

export type MeshFactory = ReturnType<typeof createMeshFactory>
