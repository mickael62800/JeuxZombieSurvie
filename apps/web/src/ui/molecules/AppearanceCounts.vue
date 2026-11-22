<script setup lang="ts">
import { enemyAppearance, enemyColor } from '../../board/enemies'
import CardArt from '../atoms/CardArt.vue'

defineProps<{ counts: number[] }>()
const kinds = [1, 2, 3] as const
</script>

<template>
  <ul class="appearance-counts">
    <template v-for="kind in kinds" :key="kind">
      <li v-if="counts[kind - 1]" class="zombie-label">
        <CardArt kind="zombies" :id="kind" :style="{ borderColor: enemyColor(kind) }" />
        {{ counts[kind - 1] }} {{ enemyAppearance[kind].name }}{{ counts[kind - 1] > 1 ? 's' : '' }}
      </li>
    </template>
  </ul>
</template>
