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
  surface: 'road' | 'water' | 'exit' | 'garden' | 'dune' | 'interior' | 'plaza'
  room?: number
}



export type Spot = { x: number; z: number }

/** Obstacle qui bouche la vue entre deux cases : haie, crête de dune ou rempart. */
export type Screen = { kind: 'hedge' | 'crest' | 'rampart'; from: string; to: string; cost: number; x: number; z: number; width: number; depth: number }
