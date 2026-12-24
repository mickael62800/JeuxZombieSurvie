import { createPlan } from './plan.ts'
import type { BoardTile, Screen } from './types.ts'

/** Les remparts passent entre deux rangées de cases : la ville au nord-ouest, les dunes au sud et à l’est. */
export const walls = { east: 11.5, south: 6.5 }
const inCity = (x: number, z: number) => x < walls.east && z < walls.south

const isMainStreet = (x: number, z: number) => z === 2 || z === 9 || (x <= 11 && (z === -2 || z === 6))
const isAvenue = (x: number, z: number) => (x === -2 && z <= 9) || (x === 4 && z >= -2) || (x === 11 && z <= 6) || (x === 15 && z >= 2)

function zoneOf(x: number, z: number, surface: BoardTile['surface']) {
  if (surface === 'plaza') return 'Souk'
  if (surface === 'water') return 'Sables mouvants'
  if (surface === 'garden') return 'Cour'
  if (surface === 'dune') return x >= 12 ? (z < 2 ? 'Dunes du Levant' : 'Grand Erg') : z < 9 ? 'Dunes du Rempart' : 'Dunes du Sud'
  if (inCity(x, z) && isMainStreet(x, z) && isAvenue(x, z)) return 'Carrefour'
  if (!inCity(x, z)) return z === 9 ? 'Piste du Sud' : z === 2 ? 'Piste du Levant' : 'Piste des Caravanes'
  if (z === 6 || x === 11) return 'Chemin de ronde'
  return isMainStreet(x, z) ? (z === 2 ? 'Rue de la Grande Porte' : 'Rue des Teinturiers') : 'Ruelle des Lanternes'
}

type Line = { kind: 'crest' | 'rampart'; cost: number; /** Ligne tenue à x ou à z constant, de `from` à `to`. */ x?: number; z?: number; from: number; to: number }

/** Portes et brèche du rempart : on y passe sans grimper. */
export const gates = [{ x: 11.5, z: 2, name: 'Porte du Levant' }, { x: 4, z: 6.5, name: 'Grande Porte' }, { x: -2, z: 6.5, name: 'Brèche' }]
const between = (from: number, to: number, holes: number[]) => {
  const parts: [number, number][] = []
  let start = from
  for (const hole of [...holes].sort((a, b) => a - b)) {
    parts.push([start, hole - .5])
    start = hole + .5
  }
  return [...parts, [start, to] as [number, number]].filter(([a, b]) => b > a)
}
const lines: Line[] = [
  ...between(-4.5, walls.south, [2]).map(([from, to]): Line => ({ kind: 'rampart', cost: 3, x: walls.east, from, to })),
  ...between(-6.5, walls.east, [-2, 4]).map(([from, to]): Line => ({ kind: 'rampart', cost: 3, z: walls.south, from, to })),
  { kind: 'crest', cost: 2, z: 8.5, from: 4.5, to: 10.5 },
  { kind: 'crest', cost: 2, z: 9.5, from: -6.5, to: -2.5 },
  { kind: 'crest', cost: 2, z: 9.5, from: 9.5, to: 14.5 },
  { kind: 'crest', cost: 2, z: 11.5, from: -4.5, to: 3.5 },
  { kind: 'crest', cost: 2, z: 11.5, from: 4.5, to: 12.5 },
  { kind: 'crest', cost: 2, z: 11.5, from: 15.5, to: 19.5 },
  { kind: 'crest', cost: 2, x: 13.5, from: -2.5, to: .5 },
  { kind: 'crest', cost: 2, z: -.5, from: 13.5, to: 17.5 },
  { kind: 'crest', cost: 2, z: 4.5, from: 11.5, to: 14.5 },
  { kind: 'crest', cost: 2, z: 4.5, from: 15.5, to: 19.5 },
  { kind: 'crest', cost: 2, x: 13.5, from: 4.5, to: 8.5 },
  { kind: 'crest', cost: 2, x: 15.5, from: 9.5, to: 11.5 },
]

/** Chaque ligne donne un obstacle par paire de cases qu’elle sépare. */
function buildScreens(tiles: BoardTile[]) {
  const edges: Screen[] = []
  const open = tiles.filter(tile => tile.surface !== 'interior')
  for (const { kind, cost, x, z, from, to } of lines) {
    const across = x === undefined ? 'z' : 'x'
    const along = x === undefined ? 'x' : 'z'
    const at = (x ?? z)!
    for (const first of open) {
      if (first[across] + first.span / 2 !== at) continue
      for (const second of open) {
        if (second[across] - second.span / 2 !== at) continue
        const low = Math.max(from, first[along] - first.span / 2, second[along] - second.span / 2)
        const high = Math.min(to, first[along] + first.span / 2, second[along] + second.span / 2)
        if (high <= low) continue
        const middle = (low + high) / 2
        edges.push({
          kind, cost, from: first.cell.id, to: second.cell.id,
          x: across === 'x' ? at : middle, z: across === 'z' ? at : middle,
          width: across === 'x' ? .14 : high - low, depth: across === 'x' ? high - low : .14,
        })
      }
    }
  }
  return edges
}

/** Ville fortifiée au bord du désert : ruelles au nord-ouest, dunes ouvertes aux portes. */
export const sables = createPlan({
  id: 'sables',
  title: 'Zone 07',
  name: 'Kasbah des Sables',
  summary: 'Ville fortifiée aux portes du désert. Dunes à gravir, sable qui ralentit les machines, tempêtes qui bouchent la vue.',
  buildings: [
    { name: 'Riad des Potiers', x: -6, z: -3, front: 1, kind: 'residence', color: 0xc79a68 },
    { name: 'Caravansérail', x: 0, z: -3, front: 1, kind: 'shop', color: 0xb9854f },
    { name: 'Forge du Nord', x: 5, z: -3, front: 1, kind: 'workshop', color: 0x9b8a72 },
    { name: 'Maison du Puits', x: 8, z: -3, front: 1, kind: 'residence', color: 0xc9a070 },
    { name: 'Échoppe des Tapis', x: -6, z: -1, front: -1, kind: 'shop', color: 0xb77f55 },
    { name: 'Atelier du Cuivre', x: 5, z: -1, front: -1, kind: 'workshop', color: 0xa3855f },
    { name: 'Dispensaire', x: 8, z: -1, front: -1, kind: 'residence', color: 0xcdb084 },
    { name: 'Maison aux Palmes', x: -6, z: 1, front: 1, kind: 'residence', color: 0xc08f62 },
    { name: 'Café des Dattes', x: -1, z: 1, front: 1, kind: 'cafe', color: 0x7fa09a },
    { name: 'Maison des Tisserands', x: 5, z: 1, front: 1, kind: 'residence', color: 0xc49a72 },
    { name: 'Herboristerie', x: 8, z: 1, front: 1, kind: 'shop', color: 0xae8a5a },
    { name: 'Hammam', x: -6, z: 3, front: -1, kind: 'residence', color: 0x8fa79f },
    { name: 'Boulangerie du Souk', x: 0, z: 3, front: -1, kind: 'shop', color: 0xbf8b5b },
    { name: 'Station de pompage', x: 5, z: 3, front: -1, kind: 'workshop', color: 0x8c8a78 },
    { name: 'Thé du Rempart', x: 8, z: 3, front: -1, kind: 'cafe', color: 0x82a098 },
    { name: 'Caserne', x: -6, z: 5, front: 1, kind: 'workshop', color: 0x9c8562 },
    { name: 'Maison du Gardien', x: 0, z: 5, front: 1, kind: 'residence', color: 0xc6a074 },
    { name: 'Entrepôt des Sels', x: 6, z: 5, front: 1, kind: 'workshop', color: 0xa99474 },
    { name: 'Relais du Désert', x: 14, z: 1, front: 1, kind: 'cafe', color: 0x8aa39a },
    { name: 'Campement des Fouilles', x: -1, z: 10, front: -1, kind: 'workshop', color: 0xb59a6c },
    { name: 'Observatoire', x: 7, z: 10, front: -1, kind: 'residence', color: 0xc3a57c },
    { name: 'Hangar du Convoi', x: 17, z: 8, front: 1, kind: 'workshop', color: 0x9a8a6e },
  ],
  start: { x: -6, z: 9 },
  exit: { x: 15, z: 13 },
  isMainStreet,
  isAvenue,
  isPlaza: (x, z) => x >= 0 && x <= 3 && z >= -1 && z <= 0,
  isFlooded: (x, z) => (z === 9 && (x === 11 || x === 12)) || (x === 15 && (z === 6 || z === 7)),
  isDune: (x, z) => !inCity(x, z),
  zoneOf,
  portals: [
    { name: 'Médina', cell: 'A3' },
    { name: 'Levant', cell: 'Z7' },
    { name: 'Erg', cell: 'K18' },
  ],
  barricades: [
    { from: 'E6', to: 'E7', cost: 2 },
    { from: 'K3', to: 'K4', cost: 2 },
    { from: 'P7', to: 'P8', cost: 2 },
  ],
  splitRows: [-1, 4, 11],
  ridges: lines.filter(({ kind }) => kind === 'crest'),
  buildScreens,
  storm: 4,
})
