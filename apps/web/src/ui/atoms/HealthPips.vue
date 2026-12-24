<script setup lang="ts">
import { maxHealth } from '../progression'

defineProps<{ hp: number }>()
</script>

<template>
  <span class="health-pips" :class="{ 'is-low': hp === 1 }" role="img" :aria-label="hp + ' points de vie sur ' + maxHealth">
    <svg v-for="point in maxHealth" :key="point" viewBox="0 0 24 24" :class="{ filled: point <= hp }" aria-hidden="true">
      <path d="M12 20.5C5 15.6 2.5 12.300 2.500 8.600 2.500 5.800 4.700 3.800 7.200 3.800c1.900 0 3.700 1.100 4.800 3 1.100-1.900 2.900-3 4.800-3 2.500 0 4.700 2 4.700 4.800 0 3.700-2.500 7-9.500 11.900z" />
    </svg>
  </span>
</template>

<style scoped>
.health-pips{display:inline-flex;gap:3px}
svg{width:15px;height:15px;fill:#ffffff14;stroke:#a96a63;stroke-width:1.6;transition:fill .3s,transform .3s}
svg.filled{fill:#f0675c;stroke:#ff958a}
.is-low svg.filled{fill:#ff4f3f}
@media(prefers-reduced-motion:no-preference){
  .is-low svg.filled{animation:beat 1s ease-in-out infinite;transform-origin:center}
  @keyframes beat{50%{transform:scale(1.25)}}
}
</style>
