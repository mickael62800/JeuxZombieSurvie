export const enemyAppearance = {
  1: { name: 'Rôdeur', color: 0x86cb54 },
  2: { name: 'Rapide', color: 0xf4a340 },
  3: { name: 'Titan', color: 0xed5464 },
} as const

export type EnemyKind = keyof typeof enemyAppearance

export function enemyColor(kind: EnemyKind) {
  return '#' + enemyAppearance[kind].color.toString(16)
}
