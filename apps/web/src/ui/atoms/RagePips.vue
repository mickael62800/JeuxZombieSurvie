<script setup lang="ts">
import { maxRage } from '../progression'

defineProps<{ rage: number }>()
</script>

<template>
  <span class="rage" role="img" :aria-label="'Rage : ' + rage + ' sur ' + maxRage">
    Rage<i v-for="point in maxRage" :key="point" :class="{ filled: point <= rage }"></i>
  </span>
</template>

<style scoped>
.rage{display:inline-flex;align-items:center;gap:4px;padding:0 4px;font-size:.78rem;font-weight:650;color:#ffb59c}
.rage i{width:7px;height:14px;border-radius:2px;background:#0f191d;border:1px solid #a8604c;transform:skewX(-12deg)}
.rage i:first-of-type{margin-left:3px}
.rage .filled{background:#ff6b45;border-color:#ff8d6e}
</style>
