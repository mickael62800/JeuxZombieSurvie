<script setup lang="ts">
import type { MissionState } from '../../../../../packages/protocol/game'

defineProps<{ mission: MissionState; won: boolean }>()
</script>

<template>
  <section class="mission-panel" aria-labelledby="mission-title" aria-live="polite">
    <h2 id="mission-title">{{ mission.name }}</h2>
    <ul class="mission-objectives">
      <li v-for="item in mission.objects" :key="item.cell">
        <strong>{{ item.name }}</strong>
        <small>{{ item.found ? 'Récupérée' : item.building + ' · ' + item.cell }}</small>
      </li>
      <li>
        <strong>Éliminer {{ mission.requiredKills }} zombies</strong>
        <small>{{ Math.min(mission.kills, mission.requiredKills) }}/{{ mission.requiredKills }} éliminés</small>
      </li>
      <li>
        <strong>Sécuriser le plateau</strong>
        <small>{{ mission.remaining ? mission.remaining + (mission.remaining === 1 ? ' zombie en jeu' : ' zombies en jeu') : 'Aucun zombie en jeu' }}</small>
      </li>
      <li class="mission-exit" :class="{ 'exit-ready': mission.ready }">
        <strong>Sortie · {{ mission.exit }}</strong>
        <small v-if="won">Évacuation réussie</small>
        <small v-else-if="mission.ready">Ouverte · {{ mission.atExit }}/{{ mission.survivors }} à la sortie</small>
        <small v-else>Verrouillée tant que les objectifs sont incomplets</small>
      </li>
    </ul>
  </section>
</template>
