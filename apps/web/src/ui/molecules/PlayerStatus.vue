<script setup lang="ts">
import { survivorAccent } from '../../board/survivors'

defineProps<{ player: number; status: 'active' | 'waiting' | 'finished'; actions?: number; limit: number }>()
</script>

<template>
  <div class="player-status" :class="{ 'is-active': status === 'active' }" :style="survivorAccent(player)">
    <strong>Joueur {{ player }}</strong>
    <small v-if="status === 'active'" class="player-active">À toi de jouer</small>
    <small v-else>{{ status === 'finished' ? 'Tour terminé' : 'En attente' }}</small>
    <div v-if="actions !== undefined" class="actions">
      <span class="action-pips" aria-hidden="true">
        <i v-for="point in limit" :key="point" :class="{ filled: point <= actions }"></i>
      </span>
      <span>{{ actions }}/{{ limit }} actions</span>
    </div>
  </div>
</template>

