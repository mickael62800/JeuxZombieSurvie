export type Cell = { id: string; zone: string }

export type Building = {
  name: string
  x: number
  z: number
  front: -1 | 1
  kind: 'residence' | 'cafe' | 'shop' | 'workshop'
  color: number
}

export type Figurine = {
  x: number
  z: number
  kind: 'survivor' | 'robot'
  scale?: number
}

export type BoardTile = {
  cell: Cell
  x: number
  z: number
  span: 1 | 2
  surface: 'road' | 'water' | 'exit' | 'garden' | 'interior' | 'plaza'
  room?: number
}


