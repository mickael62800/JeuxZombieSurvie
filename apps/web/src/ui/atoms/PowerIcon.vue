<script setup lang="ts">
import type { BuffEffect, SpecialId } from '../../../../../packages/protocol/game'

type Icon = BuffEffect | SpecialId | 'locked'
defineProps<{ effect: Icon }>()

const shapes: Record<Icon, string> = {
  heal: 'M12 5v14M5 12h14',
  guard: 'M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6z',
  parry: 'M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6zM8.5 12l2.5 2.5 4.5-5',
  strike: 'M6 10h12v6a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3zM6 10V7.5a1.5 1.5 0 0 1 3 0V10M9 10V6.5a1.5 1.5 0 0 1 3 0V10M12 10V6.5a1.5 1.5 0 0 1 3 0V10M15 10V7.5a1.5 1.5 0 0 1 3 0V10',
  sweep: 'M4 15a8 8 0 0 1 16 0M16 12l4 3 1-5M7 18h10',
  escape: 'M4 12h12M11 6l6 6-6 6M20 5v14',
  accuracy: 'M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 2v5M12 17v5M2 12h5M17 12h5',
  dice: 'M4 7h9M4 12h13M4 17h9M16 5l3 2-3 2M20 10l2 2-2 2M16 15l3 2-3 2',
  range: 'M3 12h18M7 8l-4 4 4 4M17 8l4 4-4 4',
  damage: 'M13 3L6 13h5l-1 8 8-11h-5z',
  mark: 'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5M12 9v6M9 12h6',
  revive: 'M12 20V8M7 13l5-5 5 5M5 4h14',
  adrenaline: 'M4 20l4-4M7 13l4 4M8.500 11.500l6-6 4 4-6 6zM15 4l5 5',
  rush: 'M13 3L6 13h5l-1 8 8-11h-5z',
  shove: 'M3 6v12M7 12h13M15 7l5 5-5 5',
  fury: 'M12 3c1 4 5 5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 1-3-1-5 1-9z',
  taunt: 'M4 10v4h3l5 4V6l-5 4zM16 9a4 4 0 0 1 0 6M18.500 6.500a8 8 0 0 1 0 11',
  'close-door': 'M6 21V4h12v17M3 21h18M14 12v1',
  locked: 'M7 11V8a5 5 0 0 1 10 0v3M5 11h14v9H5z',
}
</script>

<template>
  <svg class="power-icon" viewBox="0 0 24 24" aria-hidden="true"><path :d="shapes[effect]" /></svg>
</template>

<style scoped>
.power-icon{width:22px;height:22px;flex:none;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
</style>
