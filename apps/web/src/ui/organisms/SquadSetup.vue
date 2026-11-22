<script setup lang="ts">
import type { GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'
import ItemDetails from '../molecules/ItemDetails.vue'
import { survivorAccent } from '../../board/survivors'

defineProps<{ game: GameState; busy: boolean; message: string }>()
defineEmits<{ start: [] }>()
</script>

<template>
  <main class="squad-setup">
    <h1>{{ game.mission.name }}</h1>
    <h2>Équipe de départ</h2>
    <ul class="squad-roster">
      <li v-for="(player, index) in game.players" :key="player.classId" :style="survivorAccent(index + 1)">
        <CardArt kind="classes" :id="player.classId" />
        <small>Joueur {{ index + 1 }} · {{ player.hp }} PV</small>
        <h3>{{ game.classes[player.classId].name }}</h3>
        <p>{{ game.classes[player.classId].description }}</p>
        <ItemDetails v-if="player.left" :item-id="player.left" :card="game.catalog[player.left]" />
      </li>
    </ul>
    <BoardButton :disabled="busy" @click="$emit('start')">Lancer la partie</BoardButton>
    <p v-if="message" role="status">{{ message }}</p>
  </main>
</template>
