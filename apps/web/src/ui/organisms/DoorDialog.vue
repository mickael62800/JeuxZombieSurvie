<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import DiceRoll from '../molecules/DiceRoll.vue'
import BoardButton from '../atoms/BoardButton.vue'
import type { Door } from '../../board/arcades'
import type { DoorRoll } from '../../../../../packages/protocol/game'

const props = defineProps<{ door: Door; canRoll: boolean; busy: boolean; roll?: DoorRoll; message: string; forced: boolean }>()
defineEmits<{ close: []; launch: [] }>()

const dialog = ref<HTMLDialogElement>()
const settled = ref(false)
const rolls = ref(0)
watch(() => props.roll, () => {
  settled.value = false
  rolls.value++
})
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog" aria-labelledby="door-title" @cancel.prevent="$emit('close')">
    <h2 id="door-title">Ouvrir la porte</h2>
    <p>{{ door.name }} · 1 action · {{ forced ? 'le Combattant l’enfonce sans jet, bruit fort' : door.threshold + ' ou plus sur un D6' }}</p>
    <div class="dice-zone" aria-live="polite">
      <DiceRoll v-if="roll && !roll.forced" :key="rolls" :groups="[{ label: 'Dé de la porte', values: [roll.value], threshold: door.threshold, tone: 'survivor' }]" @settled="settled = true" />
      <strong v-if="roll && (settled || roll.forced)" class="dice-outcome">{{ roll.forced ? 'Porte enfoncée' : roll.value + ' sur 6 · ' + (roll.opened ? 'Porte ouverte' : 'Porte toujours fermée') }}</strong>
      <small v-if="message">{{ message }}</small>
    </div>
    <div class="door-buttons">
      <BoardButton class="door-back" @click="$emit('close')">Fermer</BoardButton>
      <BoardButton :disabled="busy || !canRoll" @click="$emit('launch')">
        {{ forced ? 'Enfoncer la porte' : busy ? 'Lancer en cours…' : roll && !roll.opened ? 'Relancer le dé' : 'Lancer le dé' }}
      </BoardButton>
    </div>
  </dialog>
</template>

