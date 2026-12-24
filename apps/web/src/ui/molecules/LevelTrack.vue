<script setup lang="ts">
import { computed } from 'vue'
import { maxLevel, nextMilestone, powerLevels } from '../progression'

const props = defineProps<{ level: number }>()
const next = computed(() => nextMilestone(props.level))
const position = (level: number) => (level - 1) / (maxLevel - 1) * 100 + '%'
</script>

<template>
  <div class="level-track">
    <div class="level-heading">
      <strong>Niveau {{ level }}</strong>
      <small v-if="next">Encore {{ next - level }} avant le palier {{ next }}</small>
      <small v-else>{{ level < maxLevel ? 'Tous les paliers atteints' : 'Niveau maximal' }}</small>
    </div>
    <div class="level-bar" role="progressbar" :aria-valuenow="level" aria-valuemin="1" :aria-valuemax="maxLevel" aria-label="Niveau du survivant">
      <span class="level-fill" :style="{ width: position(level) }"></span>
      <i v-for="step in powerLevels" :key="step" :class="{ reached: level >= step }" :style="{ left: position(step) }"></i>
    </div>
    <small v-if="next" class="level-reward">Palier {{ next }} : 1 pouvoir au choix et 1 action de plus par tour</small>
  </div>
</template>

<style scoped>
.level-track{margin:10px 0 4px}
.level-heading{display:flex;justify-content:space-between;align-items:baseline;gap:8px}
.level-heading small{margin:0;text-align:right}
.level-bar{position:relative;height:8px;margin:9px 6px 8px;border-radius:4px;background:#0f191d;box-shadow:inset 0 0 0 1px #ffffff1c}
.level-fill{position:absolute;inset:0 auto 0 0;border-radius:4px;background:var(--survivor-color);transition:width .6s cubic-bezier(.2,.7,.3,1)}
.level-bar i{position:absolute;top:50%;width:14px;height:14px;transform:translate(-50%,-50%) rotate(45deg);border-radius:3px;background:#1b292d;border:2px solid #61767a}
.level-bar i.reached{background:var(--survivor-color);border-color:#fff}
.level-reward{color:#c5d6d4}
</style>
