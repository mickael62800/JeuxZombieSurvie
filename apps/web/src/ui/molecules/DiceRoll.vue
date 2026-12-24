<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import type { DiceGroup } from '../../scene/dice'

const props = defineProps<{ groups: DiceGroup[] }>()
const emit = defineEmits<{ settled: [] }>()
const host = ref<HTMLElement>()
const settled = ref(false)
/** Sans carte graphique disponible, les valeurs s’affichent en chiffres. */
const plain = ref(false)
let timer = 0
let skipRoll = () => {}

const won = (group: DiceGroup, value: number) => group.threshold !== undefined && value >= group.threshold
const wins = (group: DiceGroup) => group.values.filter(value => won(group, value)).length

function settle() {
  if (settled.value) return
  window.clearTimeout(timer)
  settled.value = true
  emit('settled')
}
function skip() {
  skipRoll()
  settle()
}

onMounted(async () => {
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches
  try {
    const { diceTable, settleMs } = await import('../../scene/dice')
    if (!host.value) return
    const table = diceTable()
    table.roll(host.value, props.groups, still)
    skipRoll = table.skip
    timer = window.setTimeout(settle, still ? 0 : settleMs(props.groups))
  } catch {
    plain.value = true
    settle()
  }
})
onBeforeUnmount(() => window.clearTimeout(timer))
defineExpose({ skip })
</script>

<template>
  <div class="dice-table" :class="{ settled }" @click="skip">
    <div class="dice-labels">
      <span v-for="group in groups" :key="group.label" :data-tone="group.tone">
        <strong>{{ group.label }}</strong>
        <small v-if="group.threshold">{{ group.threshold }} ou plus</small>
      </span>
    </div>
    <div ref="host" class="dice-felt" role="img" :aria-label="groups.map(group => group.label + ' · ' + group.values.join(', ')).join(' ; ')">
      <p v-if="plain" class="dice-plain">
        <span v-for="group in groups" :key="group.label">
          <b v-for="(value, index) in group.values" :key="index" :class="{ won: won(group, value) }">{{ value }}</b>
        </span>
      </p>
    </div>
    <div class="dice-labels dice-count">
      <span v-for="group in groups" :key="group.label">
        <template v-if="group.threshold && group.values.length > 1">{{ wins(group) }} réussite{{ wins(group) > 1 ? 's' : '' }} sur {{ group.values.length }}</template>
        <template v-else-if="group.threshold">{{ wins(group) ? 'Réussi' : 'Raté' }}</template>
      </span>
    </div>
  </div>
</template>

<style scoped>
.dice-table{width:100%;cursor:pointer}
.dice-labels{display:flex;gap:10px}
.dice-labels>span{flex:1;min-width:0;display:flex;justify-content:center;align-items:baseline;gap:7px;font-size:.9rem}
.dice-labels small{font-size:.74rem;color:#b9cac8}
.dice-felt{height:clamp(150px,44vw,196px);margin:6px 0;border-radius:12px;overflow:hidden;position:relative;background:radial-gradient(ellipse at 50% 40%,#2b4a48,#152a2d 78%);box-shadow:inset 0 0 0 1px #ffffff1a,inset 0 6px 26px #0009}
.dice-felt :deep(canvas){display:block;position:absolute;inset:0}
.dice-count{min-height:1.25em}
.dice-count>span{font-size:.82rem;font-weight:700;color:#ffd58a;opacity:0}
.settled .dice-count>span{opacity:1}
.dice-plain{display:flex;height:100%;margin:0;align-items:center}
.dice-plain span{flex:1;display:flex;flex-wrap:wrap;justify-content:center;gap:8px}
.dice-plain b{width:38px;height:38px;display:grid;place-items:center;border-radius:8px;background:#5c6664;color:#e8eceb;font-size:1.2rem}
.dice-plain .won{background:#f2dcb0;color:#2b2320;box-shadow:0 0 0 3px #ffc65c}
@media(prefers-reduced-motion:no-preference){.dice-count>span{transition:opacity .16s}}
</style>
