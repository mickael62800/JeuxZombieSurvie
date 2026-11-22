<script setup lang="ts">
import BoardButton from '../atoms/BoardButton.vue'
import PlayerStatus from '../molecules/PlayerStatus.vue'

defineProps<{
  turn?: { round: number; active: number; actions: number; actionLimit: number; playerCount: number; enemyPhase: boolean; ended: boolean }
  busy: boolean
  message: string
}>()
defineEmits<{ end: []; reconnect: [] }>()
</script>

<template>
  <footer class="turn-footer" aria-label="État de la partie">
    <div class="turn-footer-inner">
      <div class="turn-summary" aria-live="polite">
        <strong>{{ turn ? 'Manche ' + turn.round : 'Partie locale' }}</strong>
        <small v-if="turn && !turn.enemyPhase && !turn.ended && turn.actions === 0">Clique sur Fin du tour pour passer la main.</small>
        <small v-else-if="message">{{ message }}</small>
      </div>
      <div v-if="turn" class="turn-players" aria-live="polite">
        <PlayerStatus
          v-for="player in turn.playerCount"
          :key="player"
          :player="player"
          :limit="turn.actionLimit"
          :status="(turn.enemyPhase || turn.ended) ? 'finished' : player === turn.active ? 'active' : player < turn.active ? 'finished' : 'waiting'"
          :actions="!turn.enemyPhase && !turn.ended && player === turn.active ? turn.actions : undefined"
        />
      </div>
      <BoardButton v-if="turn" :disabled="busy || turn.enemyPhase || turn.ended" @click="$emit('end')">Fin du tour</BoardButton>
      <BoardButton v-else :disabled="busy" @click="$emit('reconnect')">Reconnecter</BoardButton>
    </div>
    <slot name="enemies" />
  </footer>
</template>



