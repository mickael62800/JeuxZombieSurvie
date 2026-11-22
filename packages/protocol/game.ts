export type ItemCard = {
  name: string
  rarity: 'common' | 'uncommon' | 'rare' | 'epic' | 'legendary'
  hands: 0 | 1 | 2
  mode?: 'melee' | 'ranged'
  min?: number
  max?: number
  dice?: number
  hit?: number
  damage?: number
  accessory?: 'ranged' | 'weapon'
  component?: boolean
  throwable?: boolean
  description?: string
  bonusActions?: number
  bonusDice?: number
  bonusDamage?: number
  hitReduction?: number
  defenseDice?: number
}

export type CharacterClass = { name: string; description: string; skills: { name: string; description: string }[] }

export type PlayerState = { classId: string; skills: (number | false)[]; usedSkills: boolean[]; cell: string; hp: number; level: number; bag: string[]; left: string | false; right: string | false; attachments: Record<'left' | 'right', string | false> }
export type EnemyState = { kind: 1 | 2 | 3; name: string; cell: string; budget: number; remaining: number; hp: number; maxHp: number; biteDamage: number }
export type CombatRoll = { sequence?: number; attacker: string; target: string; dice: number[]; defense?: number[]; damage: number; eliminated?: number; friendlyFire?: { player: number; damage: number } }

export type ThreatState = { milestone: 0 | 5 | 10 | 15; multiplier: 0.5 | 1 | 2 | 3 }

export type PortalState = { name: string; cell: string; reserve: number[] }
export type AppearanceCard = { mode: 'immediate' | 'horde' | 'building' | 'ambush'; name: string; counts: number[] }
export type Appearance = {
  firstEnemy: number
  cards: AppearanceCard[]
  startsAt: number
  endsAt: number
  cardDuration: number
}

export type MissionState = {
  name: string
  objects: { name: string; building: string; cell: string; found: boolean }[]
  requiredKills: number
  kills: number
  remaining: number
  exit: string
  ready: boolean
  survivors: number
  atExit: number
}

export type MoveOption = {
  cell: string
  cost: number
  enemies: number
  obstacle?: 'hedge' | 'barricade'
  water: boolean
  ambush: boolean
}

export type GameState = {
  mission: MissionState
  round: number
  active: number
  actions: number
  actionLimit: number
  revision: number
  phase: 'setup' | 'players' | 'enemies' | 'won' | 'lost'
  players: PlayerState[]
  enemies: EnemyState[]
  noises: { cell: string; level: 1 | 2 | 3 }[]
  fires: { cell: string; player: number }[]
  recipes: { item: string; components: string[] }[]
  portals: PortalState[]
  appearance?: Appearance
  pendingLoot?: string
  doors: Record<string, boolean>
  catalog: Record<string, ItemCard>
  combinations: { items: [string, string]; name: string; defenseDice: number }[]
  classes: Record<string, CharacterClass>
  options: { moves: MoveOption[]; canSearch: boolean; searchError?: 'search_inside' | 'search_exhausted' | 'enemy_occupied'; targets: AttackZone[]; throwTargets: string[]; threat: ThreatState }
  combat?: CombatRoll
  activeEnemy?: number
  enemyDueAt?: number
  enemyIntro?: boolean
  enemyMoved?: boolean
  enemyIntent?: 'sight' | 'noise'
}

export type AttackZone = {
  cell: string; count: number; range: number; defenseDice: number
  weapons: { id: 'left' | 'right' | 'skill'; name: string; mode: 'melee' | 'ranged'; min: number; max: number; dice: number; hit: number; damage: number; friendlyFire: boolean }[]
}

export type GameCommand = { player: number; revision: number } & (
  { type: 'move' | 'confirm-move' | 'cross-barricade' | 'open-door' | 'attack' | 'equip-left' | 'equip-right' | 'discard' | 'mount-left' | 'mount-right' | 'choose-skill' | 'use-skill' | 'craft' | 'throw-item' | 'resolve-loot' | 'give-item'; destination: string }
  | { type: 'start-game' | 'unmount-left' | 'unmount-right' | 'end-turn' | 'search' | 'unequip-left' | 'unequip-right' }
)

export type DoorRoll = { value: number; opened: boolean }
export type MovementRoll = { value: number; spawned: boolean }
export type GameResult = { error?: string; state?: GameState; roll?: DoorRoll; loot?: string; objective?: string; movementRoll?: MovementRoll; ability?: string }



















