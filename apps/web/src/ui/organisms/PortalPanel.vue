<script setup lang="ts">
import type { AppearanceCard, GameState, NetworkState, PortalState, ThreatState } from '../../../../../packages/protocol/game'
import AppearanceCounts from '../molecules/AppearanceCounts.vue'

defineProps<{ portals: PortalState[]; latest: AppearanceCard[]; threat: ThreatState; noises: GameState['noises']; fires: GameState['fires']; network: NetworkState; relays: GameState['options']['relays'] }>()
const modes = { ranged: 'les tirs', melee: 'les coups de mêlée' }
</script>

<template>
  <div class="portal-panel">
    <slot name="mission" />
    <section v-if="network.active || network.next || relays.length" class="network" aria-label="Réseau des robots" aria-live="polite">
      <h3>Réseau des robots</h3>
      <ul class="noise-list">
        <li v-if="network.active" class="network-active"><strong>Parade active</strong><small>Contre {{ modes[network.active] }} : 1 de plus à faire au dé.</small></li>
        <li v-if="network.next"><strong>Parade annoncée</strong><small>À la prochaine manche, contre {{ modes[network.next] }} : 1 de plus à faire au dé.</small></li>
        <li v-for="relay in relays" :key="relay.relay"><strong>Relais en {{ relay.cell }}</strong><small>Ce Rôdeur voit la case {{ relay.target }}. Détruis-le avant leur tour pour couper le signal.</small></li>
      </ul>
    </section>
    <section v-if="fires.length" aria-label="Cases en feu">
      <h3>Cases en feu</h3>
      <ul class="noise-list">
        <li v-for="fire in fires" :key="fire.cell">
          <strong>{{ fire.cell }}</strong>
          <small>2 dégâts aux robots en fin de tour</small>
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
    <section aria-label="Portails des robots">
    <h2>Portails des robots</h2>
    <small class="portal-threat">{{ threat.milestone ? 'Palier ' + threat.milestone : 'Palier de départ' }} · Renforts ×{{ threat.multiplier.toLocaleString('fr-FR') }}</small>
    <ul class="portal-list">
      <li v-for="portal in portals" :key="portal.cell" class="portal-card" :class="{ 'is-closed': portal.closed }">
        <strong>{{ portal.name }} <small>{{ portal.cell }}</small></strong>
        <span>{{ portal.closed ? 'Saboté · plus aucun renfort' : portal.reserve.some(count => count) ? portal.reserve.reduce((sum, count) => sum + count, 0) + ' en réserve · ils sortent si tu entres' : 'Aucun en réserve' }}</span>
        <AppearanceCounts v-if="!portal.closed" :counts="portal.reserve" />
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





<style scoped>
.network{margin-bottom:18px}
.network .noise-list{display:grid;gap:6px}
.network li{display:block;border-color:#b8543f;background:#33211e}
.network .network-active{background:#4a2620}
</style>
