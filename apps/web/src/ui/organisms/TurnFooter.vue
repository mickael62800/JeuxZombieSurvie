<script setup lang="ts">
import type { PlayerState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import PlayerStatus from '../molecules/PlayerStatus.vue'

defineProps<{
  turn?: { round: number; active: number; actions: number; actionLimit: number; players: (PlayerState & { name: string })[]; enemyPhase: boolean; ended: boolean }
  busy: boolean
  message: string
}>()
defineEmits<{ end: []; reconnect: []; restart: []; view: [player: number] }>()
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
          v-for="(entry, index) in turn.players"
          :key="index"
          :player="index + 1" :name="entry.name" :hp="entry.hp" :level="entry.level" :powers="entry.skills"
          @view="$emit('view', index + 1)"
          :limit="turn.actionLimit"
          :status="entry.hp <= 0 ? 'down' : (turn.enemyPhase || turn.ended) ? 'finished' : index + 1 === turn.active ? 'active' : index + 1 < turn.active ? 'finished' : 'waiting'"
          :actions="!turn.enemyPhase && !turn.ended && index + 1 === turn.active ? turn.actions : undefined"
        />
      </div>
      <BoardButton v-if="turn?.ended" :disabled="busy" @click="$emit('restart')">Nouvelle partie</BoardButton>
      <BoardButton v-else-if="turn" :disabled="busy || turn.enemyPhase" @click="$emit('end')">Fin du tour</BoardButton>
      <BoardButton v-else :disabled="busy" @click="$emit('reconnect')">Reconnecter</BoardButton>
    </div>
    <slot name="enemies" />
  </footer>
</template>



