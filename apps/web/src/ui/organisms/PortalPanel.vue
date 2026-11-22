<script setup lang="ts">
import type { AppearanceCard, GameState, PortalState, ThreatState } from '../../../../../packages/protocol/game'
import AppearanceCounts from '../molecules/AppearanceCounts.vue'

defineProps<{ portals: PortalState[]; latest: AppearanceCard[]; threat: ThreatState; noises: GameState['noises']; fires: GameState['fires'] }>()
</script>

<template>
  <div class="portal-panel">
    <slot name="mission" />
    <section v-if="fires.length" aria-label="Cases en feu">
      <h3>Cases en feu</h3>
      <ul class="noise-list">
        <li v-for="fire in fires" :key="fire.cell">
          <strong>{{ fire.cell }}</strong>
          <small>2 dégâts aux zombies en fin de tour</small>
        </li>
      </ul>
    </section>
    <section v-if="noises.length" class="noise-panel" aria-label="Bruits de la manche">
      <h3>Bruits de la manche</h3>
      <ul class="noise-list">
        <li v-for="noise in noises" :key="noise.cell">
          <strong>{{ noise.cell }}</strong>
          <small>{{ ['Faible', 'Moyen', 'Fort'][noise.level - 1] }} · Niv. {{ noise.level }}</small>
        </li>
      </ul>
    </section>
    <section aria-label="Portails zombies">
    <h2>Portails zombies</h2>
    <small class="portal-threat">{{ threat.milestone ? 'Palier ' + threat.milestone : 'Palier de départ' }} · Renforts ×{{ threat.multiplier.toLocaleString('fr-FR') }}</small>
    <ul class="portal-list">
      <li v-for="portal in portals" :key="portal.cell" class="portal-card">
        <strong>{{ portal.name }} <small>{{ portal.cell }}</small></strong>
        <span>{{ portal.reserve.reduce((sum, count) => sum + count, 0) }} en réserve</span>
        <AppearanceCounts :counts="portal.reserve" />
      </li>
    </ul>
    <h3 v-if="latest.length">Dernière vague</h3>
    <ul v-if="latest.length" class="portal-list" aria-live="polite">
      <li v-for="card in latest" :key="card.name" class="portal-event">
        <strong>{{ card.name }}</strong>
        <AppearanceCounts :counts="card.counts" />
      </li>
    </ul>
    </section>
  </div>
</template>




