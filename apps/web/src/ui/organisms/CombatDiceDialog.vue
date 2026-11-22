<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { CombatRoll } from '../../../../../packages/protocol/game'
import DiceRoll from '../molecules/DiceRoll.vue'

defineProps<{ roll: CombatRoll }>()
const dialog = ref<HTMLDialogElement>()
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog combat-dice-dialog" aria-labelledby="combat-dice-title" @cancel.prevent>
    <h2 id="combat-dice-title">Jet de combat</h2>
    <p>{{ roll.attacker }} contre {{ roll.target }}</p>
    <div class="dice-zone">
      <strong>Attaque</strong>
      <DiceRoll :values="roll.dice" label="Dés d’attaque" />
      <template v-if="roll.defense">
        <strong>Défense</strong>
        <DiceRoll :values="roll.defense" label="Dés de défense" />
      </template>
      <strong class="dice-outcome">{{ roll.damage }} dégât{{ roll.damage === 1 ? '' : 's' }}<template v-if="roll.eliminated"> · {{ roll.eliminated }} éliminé{{ roll.eliminated === 1 ? '' : 's' }}</template></strong>
      <strong v-if="roll.friendlyFire" class="dice-outcome">Tir allié · Joueur {{ roll.friendlyFire.player }} −{{ roll.friendlyFire.damage }} PV</strong>
    </div>
  </dialog>
</template>


