/** Tirages reproductibles : la même graine donne toujours le même décor. */
export function createRandom(seed: string | number) {
  let state = 2166136261
  for (const letter of String(seed)) state = Math.imul(state ^ letter.charCodeAt(0), 16777619)
  function next() {
    state = state + 0x6d2b79f5 | 0
    let value = Math.imul(state ^ state >>> 15, 1 | state)
    value = value + Math.imul(value ^ value >>> 7, 61 | value) ^ value
    return ((value ^ value >>> 14) >>> 0) / 4294967296
  }
  return Object.assign(next, {
    range: (low: number, high: number) => low + (high - low) * next(),
    pick: <Item>(items: readonly Item[]) => items[Math.floor(next() * items.length)],
    chance: (probability: number) => next() < probability,
  })
}

export type Random = ReturnType<typeof createRandom>
