import { district } from '../../board/arcades'
import type { Footprint } from './groundPaint'
import { createAssembly, type Assembly, type Place } from './shapes'
import { createGlowAssembly, type GlowAssembly } from './glows'

export const cell = district.cellScale

export type LightSource = { x: number; y: number; z: number; color: number; power: number; phase: number; reach?: number }
export type SignPlan = { text: string; x: number; y: number; z: number; width: number; height: number; tint: number; phase: number }

/** Tout ce que les fonctions de dessin remplissent avant la création des maillages. */
export function createStage() {
  return {
    /** Objets peints, métalliques ou vitrés. */
    props: createAssembly(),
    walls: createAssembly(),
    /** Feuillages qui projettent une ombre. */
    leaves: createAssembly(),
    /** Herbes basses, sans ombre portée. */
    grass: createAssembly(),
    glows: createGlowAssembly(),
    footprints: [] as Footprint[],
    scorches: [] as { x: number; z: number; size: number }[],
    lights: [] as LightSource[],
    signs: [] as SignPlan[],
    flames: [] as { x: number; y: number; z: number; size: number }[],
  }
}

export type Stage = {
  props: Assembly
  walls: Assembly
  leaves: Assembly
  grass: Assembly
  glows: GlowAssembly
  footprints: Footprint[]
  scorches: { x: number; z: number; size: number }[]
  lights: LightSource[]
  signs: SignPlan[]
  flames: { x: number; y: number; z: number; size: number }[]
}

/** Place un objet en coordonnées de cases, avec son ombre de contact. */
export function setDown(stage: Stage, x: number, z: number, turn: number, size: [number, number], draw: () => void, place: Place = {}, strength = .72) {
  stage.footprints.push({ x, z, width: size[0] / cell, depth: size[1] / cell, turn, strength })
  const pose = { x: x * cell, y: .065, z: z * cell, ry: turn, ...place }
  stage.props.at(pose, () => stage.leaves.at(pose, () => stage.walls.at(pose, draw)))
}
