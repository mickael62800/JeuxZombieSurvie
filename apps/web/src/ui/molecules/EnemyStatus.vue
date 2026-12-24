<script setup lang="ts">
import { enemyColor } from '../../board/enemies'
import { computed } from 'vue'
import type { EnemyState, GameState, RobotSheet } from '../../../../../packages/protocol/game'
import { robotStates } from '../progression'
import CardArt from '../atoms/CardArt.vue'

const props = defineProps<{ enemies: EnemyState[]; sheets: RobotSheet[]; running: boolean; active?: number; seconds: number; intro?: boolean; lastMoved?: boolean; intent?: GameState['enemyIntent'] }>()
const intents: Record<NonNullable<GameState['enemyIntent']>, string> = {
  sight: 'Survivant en vue', noise: 'Suit le bruit', signal: 'Suit le signal d’un Rôdeur', patrol: 'En ronde',
  retreat: 'Se replie', break: 'Enfonce l’obstacle', blind: 'Capteur touché : il ne voit rien', lame: 'Jambes touchées : il reste sur place', disarmed: 'Arme touchée : il ne frappe pas',
}
const current = computed(() => props.active ? props.enemies[props.active - 1] : undefined)
const groups = computed(() => [1, 2, 3].flatMap(kind => {
  const entries = props.enemies.filter(enemy => enemy.kind === kind && enemy.hp > 0)
  return entries.length ? [{ example: entries[0], count: entries.length }] : []
}))
</script>

<template>
  <section class="enemy-status" :class="{ 'enemy-phase': running }" aria-label="Robots en jeu">
    <div class="enemy-heading">
      <strong>{{ intro ? 'Les robots se préparent' : running ? 'Tour des robots' : 'Robots en jeu' }}</strong>
      <small v-if="running">{{ intro ? 'Début dans' : current && current.remaining > 0 ? 'Prochaine action dans' : 'Suite dans' }} {{ seconds }} s</small>
    </div>
    <div v-if="running && current" class="enemy-active enemy-current" aria-live="polite">
      <strong class="zombie-label"><CardArt kind="robots" :id="current.kind" :style="{ borderColor: enemyColor(current.kind) }" />{{ current.name }}</strong>
      <small>{{ current.remaining }}/{{ current.budget }} · {{ current.hp }}/{{ current.maxHp }} PV · Dégâts {{ current.biteDamage }}<template v-for="label in robotStates(current)" :key="label"> · {{ label }}</template></small>
      <small v-if="intent">{{ intents[intent] }}</small>
      <small v-else-if="lastMoved === false">Reste sur place.</small>
    </div>
    <ul v-else-if="groups.length" class="enemy-list">
      <li v-for="{ example, count } in groups" :key="example.kind" :title="sheets[example.kind - 1].description">
        <strong class="zombie-label"><CardArt kind="robots" :id="example.kind" :style="{ borderColor: enemyColor(example.kind) }" />{{ example.name }} × {{ count }}</strong>
        <small>{{ example.budget }} action{{ example.budget > 1 ? 's' : '' }} · {{ example.maxHp }} PV · Dégâts {{ example.biteDamage }}</small>
        <small class="enemy-trait">{{ sheets[example.kind - 1].trait }}</small>
      </li>
    </ul>
    <small v-else>Aucun robot sur le plateau.</small>
  </section>
</template>



<style scoped>
.enemy-trait{color:#f4c684}
</style>
