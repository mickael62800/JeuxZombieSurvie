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

export type SkillEffect = 'heal' | 'guard' | 'parry' | 'strike' | 'sweep' | 'escape' | 'accuracy' | 'dice' | 'range' | 'damage'
/** Effets en attente d’un survivant : ceux de ses pouvoirs et ceux des actions de classe. */
export type BuffEffect = SkillEffect | 'rush' | 'fury' | 'taunt'
export type SpecialId = 'mark' | 'revive' | 'adrenaline' | 'shove' | 'fury' | 'taunt' | 'close-door'
/** Action propre à une classe. `targets` : cases au choix ; `destination` : cible déjà fixée. */
export type Special = { id: SpecialId; name: string; description: string; cost: number; available: boolean; hint?: string; destination?: string; targets?: string[] }
export type Aim = 'legs' | 'weapon' | 'sensor'
export type Skill = { name: string; description: string; effect: SkillEffect; value: number; ally: boolean }
export type CharacterClass = { name: string; description: string; skills: Skill[] }

export type PlayerState = { classId: string; skills: (number | false)[]; usedSkills: boolean[]; buffs: Partial<Record<BuffEffect, number>>; moved: boolean; rage?: number; care?: number; cell: string; hp: number; level: number; kills: number; bag: string[]; left: string | false; right: string | false; attachments: Record<'left' | 'right', string | false> }
export type EnemyState = { kind: 1 | 2 | 3; name: string; cell: string; budget: number; remaining: number; hp: number; maxHp: number; hit: number; biteDamage: number
  marked?: boolean; overheat?: boolean; stunned?: boolean; lame?: boolean; disarmed?: boolean; blind?: boolean }
export type RobotSheet = { name: string; hp: number; actions: number; hit: number; biteDamage: number; trait: string; description: string }
/** Attaques comptées cette manche, parade en cours et parade annoncée pour la suivante. */
export type NetworkState = { ranged: number; melee: number; active?: 'ranged' | 'melee'; next?: 'ranged' | 'melee' }
export type CombatRoll = { sequence?: number; attacker: string; target: string; dice: number[]; threshold: number; defense?: number[]; defenseThreshold?: number; damage: number; ranged?: boolean; eliminated?: number; hits?: number; armour?: number; aim?: Aim; victims?: { player: number; damage: number }[]; friendlyFire?: { player: number; damage: number } }

export type ThreatState = { milestone: 0 | 5 | 10 | 15; multiplier: 0.5 | 1 | 2 | 3 }

export type PortalState = { name: string; cell: string; reserve: number[]; closed?: boolean }
export type AppearanceCard = { mode: 'immediate' | 'horde' | 'building' | 'ambush'; name: string; counts: number[] }
export type Appearance = {
  firstEnemy: number
  cards: AppearanceCard[]
  startsAt: number
  endsAt: number
  cardDuration: number
}

export type MapId = 'arcades' | 'sables'
export type MissionSummary = { id: string; map: MapId; name: string; difficulty: 1 | 2 | 3; summary: string; briefing: string }
export type MissionObject = {
  name: string; building: string; cell: string; found: boolean
  action: 'search' | 'interact'; verb: string; steps: number; progress: number; requires?: number
}

export type MissionState = {
  id: string
  map: MapId
  name: string
  briefing: string
  difficulty: 1 | 2 | 3
  par: number
  objects: MissionObject[]
  hold?: { cell: string; name: string; rounds: number; progress: number; active: boolean }
  requiredKills: number
  kills: number
  remaining: number
  exit?: string
  exitBlocked: boolean
  ready: boolean
  survivors: number
  atExit: number
}

export type MoveOption = {
  cell: string
  cost: number
  enemies: number
  obstacle?: 'hedge' | 'crest' | 'rampart' | 'barricade'
  water: boolean
  ambush: boolean
}

export type GameState = {
  map: MapId
  /** Tempête de sable : en cours, ou dans combien de manches. Absente des cartes sans désert. */
  storm?: { active: boolean; rounds: number }
  mission: MissionState
  missions: MissionSummary[]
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
  robots: RobotSheet[]
  network: NetworkState
  blasts: { cell: string; sequence: number; victims: { player: number; damage: number }[] }[]
  /** Barricades enfoncées, clés « case:case » dans l’ordre alphabétique. */
  broken: Record<string, boolean>
  recipes: { item: string; components: string[] }[]
  portals: PortalState[]
  appearance?: Appearance
  pendingLoot?: string
  doors: Record<string, boolean>
  catalog: Record<string, ItemCard>
  combinations: { items: [string, string]; name: string; defenseDice: number }[]
  classes: Record<string, CharacterClass>
  options: { moves: MoveOption[]; canSearch: boolean; searchError?: 'search_inside' | 'search_exhausted' | 'enemy_occupied'; targets: AttackZone[]; throwTargets: string[]; specials: Special[]; relays: { cell: string; target: string; relay: number }[]; threat: ThreatState; objective?: { name: string; verb: string; steps: number; progress: number; blocked: boolean } }
  combat?: CombatRoll
  activeEnemy?: number
  enemyDueAt?: number
  enemyIntro?: boolean
  enemyMoved?: boolean
  /** Robots qui viennent d’avancer ensemble. */
  enemyMovers?: number
  enemyIntent?: 'sight' | 'noise' | 'signal' | 'patrol' | 'retreat' | 'break' | 'blind' | 'lame' | 'disarmed'
}

export type AttackZone = {
  cell: string; count: number; range: number; defenseDice: number; canAim: boolean; armoured?: boolean
  weapons: { id: 'left' | 'right' | 'skill'; name: string; mode: 'melee' | 'ranged'; min: number; max: number; dice: number; hit: number; damage: number; friendlyFire: boolean }[]
}

export type GameCommand = { player: number; revision: number } & (
  { type: 'choose-mission' | 'move' | 'confirm-move' | 'cross-barricade' | 'open-door' | 'attack' | 'equip-left' | 'equip-right' | 'discard' | 'mount-left' | 'mount-right' | 'choose-skill' | 'use-skill' | 'craft' | 'throw-item' | 'resolve-loot' | 'give-item' | 'mark' | 'shove' | 'revive' | 'adrenaline' | 'close-door'; destination: string }
  | { type: 'start-game' | 'fury' | 'taunt' | 'interact' | 'new-game' | 'unmount-left' | 'unmount-right' | 'end-turn' | 'search' | 'unequip-left' | 'unequip-right' }
)

export type DoorRoll = { value: number; opened: boolean; forced?: boolean }
export type MovementRoll = { value: number; spawned: boolean }
export type GameResult = { error?: string; state?: GameState; roll?: DoorRoll; loot?: string; objective?: string; movementRoll?: MovementRoll; ability?: string }



















