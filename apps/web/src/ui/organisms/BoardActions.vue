<script setup lang="ts">
import type { GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'

defineProps<{
  options: GameState['options']; busy: boolean; actions: number; pendingSkill: boolean; targeting: boolean
  skills: { tier: string; name: string; description: string; used: boolean; cost: number }[]
}>()
defineEmits<{ search: []; attack: []; craft: []; chooseSkill: []; useSkill: [tier: string] }>()

const searchHints = {
  search_inside: 'Entre dans un bâtiment pour fouiller.',
  search_exhausted: 'Ce survivant a épuisé ses fouilles dans cette case.',
  enemy_occupied: 'Un zombie occupe la case.',
}
</script>

<template>
  <div class="board-actions" role="group" aria-label="Actions du survivant actif">
    <BoardButton :disabled="busy || !options.canSearch"
      :title="options.searchError ? searchHints[options.searchError] : '1 action'"
      @click="$emit('search')">Fouiller</BoardButton>
    <BoardButton :disabled="busy || !options.targets.length" :aria-pressed="targeting"
      :title="options.targets.length ? 'Choisir une zone sur le plateau' : 'Aucune cible visible à portée.'"
      @click="$emit('attack')">{{ targeting ? 'Annuler la visée' : 'Attaquer' }}</BoardButton>
    <BoardButton :disabled="busy" aria-haspopup="dialog" @click="$emit('craft')">Fabrication</BoardButton>
    <BoardButton v-if="pendingSkill" :disabled="busy" aria-haspopup="dialog" @click="$emit('chooseSkill')">Choisir une aptitude</BoardButton>
    <BoardButton v-for="skill in skills" :key="skill.tier" :disabled="busy || skill.used || actions < skill.cost"
      :title="skill.description" @click="$emit('useSkill', skill.tier)">
      {{ skill.name }} · {{ skill.used ? 'Utilisée' : skill.cost ? '1 action' : 'Gratuit' }}
    </BoardButton>
  </div>
</template>
