<script setup lang="ts">
import { enemyColor } from '../../board/enemies'
import { computed } from 'vue'
import type { EnemyState } from '../../../../../packages/protocol/game'
import CardArt from '../atoms/CardArt.vue'

const props = defineProps<{ enemies: EnemyState[]; running: boolean; active?: number; seconds: number; intro?: boolean; lastMoved?: boolean; intent?: 'sight' | 'noise' }>()
const current = computed(() => props.active ? props.enemies[props.active - 1] : undefined)
const groups = computed(() => [1, 2, 3].flatMap(kind => {
  const entries = props.enemies.filter(enemy => enemy.kind === kind && enemy.hp > 0)
  return entries.length ? [{ example: entries[0], count: entries.length }] : []
}))
</script>

<template>
  <section class="enemy-status" :class="{ 'enemy-phase': running }" aria-label="Zombies en jeu">
    <div class="enemy-heading">
      <strong>{{ intro ? 'Les zombies se préparent' : running ? 'Tour des zombies' : 'Zombies en jeu' }}</strong>
      <small v-if="running">{{ intro ? 'Début dans' : current && current.remaining > 0 ? 'Prochaine action dans' : 'Suite dans' }} {{ seconds }} s</small>
    </div>
    <div v-if="running && current" class="enemy-active enemy-current" aria-live="polite">
      <strong class="zombie-label"><CardArt kind="zombies" :id="current.kind" :style="{ borderColor: enemyColor(current.kind) }" />{{ current.name }}</strong>
      <small>{{ current.remaining }}/{{ current.budget }} · {{ current.hp }}/{{ current.maxHp }} PV · Morsure {{ current.biteDamage }}</small>
      <small v-if="intent === 'sight'">Survivant en vue</small>
      <small v-else-if="intent === 'noise'">Suit le bruit</small>
      <small v-else-if="lastMoved === false">Reste sur place.</small>
    </div>
    <ul v-else-if="groups.length" class="enemy-list">
      <li v-for="{ example, count } in groups" :key="example.kind">
        <strong class="zombie-label"><CardArt kind="zombies" :id="example.kind" :style="{ borderColor: enemyColor(example.kind) }" />{{ example.name }} × {{ count }}</strong>
        <small>{{ example.budget }} action{{ example.budget > 1 ? 's' : '' }} · {{ example.maxHp }} PV · Morsure {{ example.biteDamage }}</small>
      </li>
    </ul>
    <small v-else>Aucun zombie sur le plateau.</small>
  </section>
</template>


