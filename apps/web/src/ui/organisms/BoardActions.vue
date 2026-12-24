<script setup lang="ts">
import type { GameState, SkillEffect, Special } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import PowerIcon from '../atoms/PowerIcon.vue'
import RagePips from '../atoms/RagePips.vue'

defineProps<{
  options: GameState['options']; busy: boolean; actions: number; pendingSkill: boolean; targeting: boolean; aiming?: string; rage?: number
  skills: { tier: string; name: string; description: string; effect: SkillEffect; used: boolean; cost: number }[]
}>()
defineEmits<{ search: []; interact: []; attack: []; craft: []; chooseSkill: []; useSkill: [tier: string]; special: [special: Special] }>()

const searchHints = {
  search_inside: 'Entre dans un bâtiment pour fouiller.',
  search_exhausted: 'Ce survivant a épuisé ses fouilles dans cette case.',
  enemy_occupied: 'Un robot occupe la case.',
}
</script>

<template>
  <div class="board-actions" role="group" aria-label="Actions du survivant actif">
    <BoardButton v-if="options.objective" class="action-objective" :disabled="busy || options.objective.blocked"
      :title="options.objective.blocked ? 'Détruis d’abord les robots de la case.' : '1 action'"
      @click="$emit('interact')">{{ options.objective.verb }} · {{ options.objective.name }}{{ options.objective.steps > 1 ? ' · ' + options.objective.progress + '/' + options.objective.steps : '' }}</BoardButton>
    <BoardButton :disabled="busy || !options.canSearch"
      :title="options.searchError ? searchHints[options.searchError] : '1 action'"
      @click="$emit('search')">Fouiller</BoardButton>
    <BoardButton :disabled="busy || (!targeting && !options.targets.length)" :aria-pressed="targeting"
      :title="options.targets.length ? 'Choisir une zone sur le plateau' : 'Aucune cible visible à portée.'"
      @click="$emit('attack')">{{ targeting ? 'Annuler la visée' : 'Attaquer' }}</BoardButton>
    <BoardButton :disabled="busy" aria-haspopup="dialog" @click="$emit('craft')">Fabrication</BoardButton>
    <BoardButton v-if="pendingSkill" class="action-new-power" :disabled="busy" aria-haspopup="dialog" @click="$emit('chooseSkill')">Choisir un pouvoir</BoardButton>
    <BoardButton v-for="skill in skills" :key="skill.tier" class="action-power" :disabled="busy || skill.used || actions < skill.cost"
      :title="skill.description" @click="$emit('useSkill', skill.tier)">
      <PowerIcon :effect="skill.effect" />{{ skill.name }}<small>{{ skill.used ? 'Utilisé' : skill.cost ? '1 action' : 'Gratuit' }}</small>
    </BoardButton>
    <RagePips v-if="rage !== undefined" :rage="rage" />
    <BoardButton v-for="special in options.specials" :key="special.id + special.destination" class="action-special" :disabled="busy || (!special.available && aiming !== special.id)"
      :aria-pressed="aiming === special.id" :title="special.hint ? special.hint + ' ' + special.description : special.description" @click="$emit('special', special)">
      <PowerIcon :effect="special.id" />{{ aiming === special.id ? 'Annuler' : special.name }}<small>{{ special.cost ? special.cost + ' action' + (special.cost > 1 ? 's' : '') : 'Gratuit' }}</small>
    </BoardButton>
  </div>
</template>

<style scoped>
.action-power{display:flex;align-items:center;gap:6px;background:#26363b;color:#eef2ee;border:1px solid var(--survivor-color)}
.action-power :deep(.power-icon){width:17px;height:17px;color:var(--survivor-color)}
.action-power small{margin:0;font-size:.68rem;font-weight:400}

.action-special{display:flex;align-items:center;gap:6px;color:#eef2ee;background:color-mix(in srgb,var(--survivor-color) 26%,#1a272b);border:1px solid color-mix(in srgb,var(--survivor-color) 60%,transparent)}
.action-special[aria-pressed=true]{background:#ff7a61;color:#1b1210}
.action-special :deep(.power-icon){width:17px;height:17px}
.action-special small{margin:0;font-size:.68rem;font-weight:400}
.action-objective{background:#8adea5}
@media(prefers-reduced-motion:no-preference){
  .action-objective,.action-new-power{animation:invite 1.8s ease-in-out infinite}
  @keyframes invite{50%{box-shadow:0 0 0 4px #ffffff30}}
}
</style>
