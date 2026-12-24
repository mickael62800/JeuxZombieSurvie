<script setup lang="ts">
import { computed } from 'vue'
import type { MissionState } from '../../../../../packages/protocol/game'

const props = defineProps<{ mission: MissionState; round: number; won: boolean }>()

const steps = computed(() => {
  const { mission } = props
  const list = mission.objects.map(item => ({
    key: item.cell, title: item.action === 'search' ? item.name : item.verb + ' : ' + item.name,
    detail: item.found ? 'Terminé' : item.building + ' · case ' + item.cell + (item.steps > 1 ? ' · ' + item.progress + '/' + item.steps : ''),
    done: item.found, locked: !!item.requires && !mission.objects[item.requires - 1].found,
  }))
  if (mission.requiredKills) list.push({
    key: 'kills', title: 'Détruire ' + mission.requiredKills + ' robots', locked: false,
    detail: Math.min(mission.kills, mission.requiredKills) + '/' + mission.requiredKills, done: mission.kills >= mission.requiredKills,
  })
  const { hold } = mission
  if (hold) list.push({
    key: 'hold', title: 'Tenir : ' + hold.name, locked: !hold.active, done: hold.progress >= hold.rounds,
    detail: hold.progress + '/' + hold.rounds + ' manches · un survivant doit finir la manche en ' + hold.cell,
  })
  return list
})
const done = computed(() => steps.value.filter(step => step.done).length)
</script>

<template>
  <section class="mission-panel" aria-labelledby="mission-title" aria-live="polite">
    <small class="mission-round">Manche {{ round }} · étoile de rapidité jusqu’à la {{ mission.par }}</small>
    <h2 id="mission-title">{{ mission.name }}</h2>
    <div class="mission-progress" role="progressbar" :aria-valuenow="done" aria-valuemin="0" :aria-valuemax="steps.length" aria-label="Objectifs remplis">
      <i v-for="step in steps" :key="step.key" :class="{ filled: step.done }"></i>
    </div>
    <ul class="mission-objectives">
      <li v-for="step in steps" :key="step.key" :class="{ 'is-done': step.done, 'is-locked': step.locked }">
        <strong>{{ step.title }}</strong>
        <small>{{ step.locked ? 'Après l’étape précédente' : step.detail }}</small>
      </li>
      <li v-if="mission.exit" class="mission-exit" :class="{ 'exit-ready': mission.ready, 'is-locked': !mission.ready }">
        <strong>Rejoindre la sortie · {{ mission.exit }}</strong>
        <small v-if="won">Évacuation réussie</small>
        <small v-else-if="!mission.ready">Après les objectifs</small>
        <small v-else-if="mission.exitBlocked">Un robot bloque la sortie</small>
        <small v-else>{{ mission.atExit }}/{{ mission.survivors }} survivants sur place</small>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.mission-round{margin:0 0 3px;font-size:.72rem}
.mission-progress{display:flex;gap:4px;margin:0 0 10px}
.mission-progress i{flex:1;width:auto;height:5px;border-radius:3px;background:#0f191d;box-shadow:inset 0 0 0 1px #ffffff1c}
.mission-progress .filled{background:#8adea5}
.mission-objectives li{position:relative;padding-left:27px}
.mission-objectives li::before{content:'';position:absolute;left:9px;top:11px;width:9px;height:9px;border-radius:50%;border:2px solid #f1ad57}
.mission-objectives .is-done::before{background:#8adea5;border-color:#8adea5}
.mission-objectives .is-done strong{color:#a9d9b7}
.mission-objectives .is-locked{background:#1a272b;color:#91a3a5}.mission-objectives .is-locked::before{border-color:#61767a}
.mission-objectives .is-locked small{color:#91a3a5}
.mission-objectives .exit-ready::before{border-color:#8adea5}
</style>
