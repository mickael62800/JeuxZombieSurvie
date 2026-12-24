import type { Aim, BuffEffect, EnemyState } from '../../../../packages/protocol/game'

/** Niveaux qui ouvrent un pouvoir ; à partir du deuxième, ils donnent aussi une action de plus par tour. */
export const powerLevels = [1, 5, 10, 15] as const
export const maxLevel = 20
export const maxHealth = 4

export const effectLabels: Record<BuffEffect, string> = {
  heal: 'Soin', guard: 'Garde', parry: 'Parade', strike: 'Frappe', sweep: 'Balayage',
  escape: 'Percée', accuracy: 'Visée', dice: 'Rafale', range: 'Portée', damage: 'Puissance',
  rush: 'Adrénaline', fury: 'Fureur', taunt: 'Provocation',
}

export function nextMilestone(level: number) {
  return powerLevels.find(step => step > level)
}

export const difficultyLabels = { 1: 'Initiation', 2: 'Confirmé', 3: 'Expert' } as const

export const maxRage = 5

export const aims: { id: Aim; name: string; effect: string }[] = [
  { id: 'legs', name: 'Jambes', effect: 'il ne se déplace plus' },
  { id: 'weapon', name: 'Arme', effect: 'il ne frappe plus' },
  { id: 'sensor', name: 'Capteur', effect: 'il ne voit plus et ne transmet plus rien' },
]

/** États d’un robot, à montrer partout de la même façon. */
export function robotStates(enemy: EnemyState) {
  return [
    enemy.marked && 'Marqué', enemy.overheat && 'Réacteur instable', enemy.lame && 'Jambes touchées',
    enemy.disarmed && 'Arme touchée', enemy.blind && 'Capteur touché', enemy.stunned && 'Sonné',
  ].filter((label): label is string => !!label)
}
