<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import type { CombatRoll } from '../../../../../packages/protocol/game'
import type { DiceGroup } from '../../scene/dice'
import DiceRoll from '../molecules/DiceRoll.vue'

const props = defineProps<{ roll: CombatRoll }>()
const emit = defineEmits<{ done: [] }>()
/** Temps de lecture du résultat, une fois les dés posés. */
const readingMs = 650
const dialog = ref<HTMLDialogElement>()
const settled = ref(false)
let timer = 0
const groups = computed<DiceGroup[]>(() => {
  const { dice, threshold, defense, defenseThreshold } = props.roll
  const attack: DiceGroup = { label: 'Attaque', values: dice, threshold, tone: defense ? 'robot' : 'survivor' }
  return defense ? [attack, { label: 'Défense', values: defense, threshold: defenseThreshold, tone: 'defense' }] : [attack]
})
function settle() {
  settled.value = true
  timer = window.setTimeout(() => emit('done'), readingMs)
}
onMounted(() => dialog.value?.showModal())
onBeforeUnmount(() => window.clearTimeout(timer))
</script>

<template>
  <dialog ref="dialog" class="door-dialog combat-dice-dialog" aria-labelledby="combat-dice-title" @cancel.prevent>
    <h2 id="combat-dice-title">{{ roll.attacker }} <span>contre {{ roll.target }}</span></h2>
    <DiceRoll :groups="groups" @settled="settle" />
    <p class="combat-verdict" :class="{ settled, hurt: roll.defense && roll.damage, clear: !roll.damage }" aria-live="polite">
      <template v-if="settled">
        <strong>{{ roll.damage ? roll.damage + ' dégât' + (roll.damage > 1 ? 's' : '') : roll.defense ? 'Coup paré' : 'Aucun dégât' }}<template v-if="roll.eliminated"> · {{ roll.eliminated }} éliminé{{ roll.eliminated === 1 ? '' : 's' }}</template></strong>
        <strong v-if="roll.friendlyFire" class="hurt">Tir allié · Joueur {{ roll.friendlyFire.player }} −{{ roll.friendlyFire.damage }} PV</strong>
      </template>
    </p>
  </dialog>
</template>

<style scoped>
.combat-dice-dialog{width:min(520px,calc(100% - 24px))}
h2{margin-bottom:12px}
h2 span{font-size:.95rem;font-weight:500;color:#b9cac8}
.combat-verdict{min-height:2em;margin:6px 0 0;text-align:center;font-size:1.25rem;color:#ffd58a}
.combat-verdict strong{display:block}
.combat-verdict.hurt,.combat-verdict .hurt{color:#ff9a86}
.combat-verdict.clear{color:#c5d6d4}
@media(prefers-reduced-motion:no-preference){
  .settled strong{animation:verdict .2s ease-out}
  @keyframes verdict{from{opacity:0;transform:scale(.86)}to{opacity:1;transform:none}}
}
</style>
