import { arcades } from './arcades.ts'
import type { Plan } from './plan.ts'
import { sables } from './sables.ts'

export const plans = { arcades, sables } satisfies Record<string, Plan>
export type MapId = keyof typeof plans

/** Carte affichée. Le navigateur n’en montre qu’une à la fois : elle change avant la construction du plateau. */
export let plan: Plan = arcades
export function usePlan(id: MapId) { plan = plans[id] }

export const buildingAt: Plan['buildingAt'] = (x, z) => plan.buildingAt(x, z)
export const isRoad: Plan['isRoad'] = (x, z) => plan.isRoad(x, z)
export const isMainStreet: Plan['isMainStreet'] = (x, z) => plan.isMainStreet(x, z)
export const isAvenue: Plan['isAvenue'] = (x, z) => plan.isAvenue(x, z)

export { boardCenter, grid, type Door, type Plan } from './plan.ts'
