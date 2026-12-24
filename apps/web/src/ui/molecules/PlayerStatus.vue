<script setup lang="ts">
import { survivorAccent } from '../../board/survivors'
import HealthPips from '../atoms/HealthPips.vue'
import { powerLevels } from '../progression'

defineProps<{
  player: number; name: string; hp: number; level: number; powers: (number | false)[]
  status: 'active' | 'waiting' | 'finished' | 'down'; actions?: number; limit: number
}>()
defineEmits<{ view: [] }>()
</script>

<template>
  <button type="button" class="player-status" :class="['is-' + status]" :style="survivorAccent(player)" :aria-label="'Voir la fiche : ' + name" @click="$emit('view')">
    <strong class="player-name">{{ name }}</strong>
    <span class="player-line"><HealthPips :hp="hp" /><b>Niv. {{ level }}</b></span>
    <span class="player-line">
      <span v-if="actions !== undefined" class="actions">
        <span class="action-pips" aria-hidden="true">
          <i v-for="point in limit" :key="point" :class="{ filled: point <= actions }"></i>
        </span>
        <span>{{ actions }}/{{ limit }}</span>
      </span>
      <small v-else>{{ status === 'down' ? 'Hors combat' : status === 'finished' ? 'Tour terminé' : status === 'active' ? 'À toi de jouer' : 'En attente' }}</small>
      <span class="player-powers" aria-hidden="true">
        <i v-for="(step, tier) in powerLevels" :key="step" :class="{ filled: powers[tier], open: !powers[tier] && level >= step }"></i>
      </span>
    </span>
  </button>
</template>

<style scoped>
.player-status{display:block;width:100%;text-align:left;font-weight:400;color:#eef2ee;white-space:normal}
.player-line{display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:3px}
.player-name{display:block;margin-bottom:4px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.player-line small,.player-line .actions{margin:0}
.player-line b{flex:none;font-size:.76rem;color:var(--survivor-color)}
.player-powers{display:flex;gap:5px;padding-inline:2px}
.player-powers i{width:8px;height:8px;border-radius:2px;transform:rotate(45deg);background:#0f191d;border:1px solid #61767a}
.player-powers .filled{background:var(--survivor-color);border-color:var(--survivor-color)}
.player-powers .open{border-color:#f1ad57;background:#f1ad5766}
.is-down{opacity:.55}
</style>
