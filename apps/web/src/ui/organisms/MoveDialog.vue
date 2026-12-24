<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { MoveOption, MovementRoll } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import DiceRoll from '../molecules/DiceRoll.vue'

const props = defineProps<{ move: MoveOption; actions: number; busy: boolean; roll?: MovementRoll; desert?: boolean }>()
defineEmits<{ cancel: []; confirm: [] }>()
const dialog = ref<HTMLDialogElement>()
const settled = ref(false)
const title = computed(() => {
  if (props.move.obstacle === 'hedge') return 'Traverser la haie'
  if (props.move.obstacle === 'crest') return 'Franchir la dune'
  if (props.move.obstacle === 'rampart') return 'Escalader le rempart'
  if (props.move.water) return props.desert ? 'Traverser les sables mouvants' : 'Traverser la chaussée inondée'
  if (props.move.obstacle === 'barricade') return 'Franchir la barricade en feu'
  return 'Se dégager des robots'
})
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog" aria-labelledby="move-title" @cancel.prevent="!busy && $emit('cancel')" @close="$emit('cancel')">
    <h2 id="move-title">{{ title }}</h2>
    <template v-if="roll">
      <div class="dice-zone" aria-live="polite">
        <DiceRoll :groups="[{ label: 'Dé d’embuscade', values: [roll.value], threshold: 2, tone: 'survivor' }]" @settled="settled = true" />
        <strong v-if="settled" class="dice-outcome">{{ roll.spawned ? 'Un Rôdeur surgit sur ta case' : 'Aucun robot ne surgit' }}</strong>
      </div>
      <div class="door-buttons"><BoardButton @click="$emit('cancel')">Fermer</BoardButton></div>
    </template>
    <template v-else>
      <p>Ce passage coûte <strong>{{ move.cost }} actions</strong>.</p>
      <p v-if="move.enemies">Se dégager de {{ move.enemies }} robot{{ move.enemies > 1 ? 's' : '' }} augmente le coût.</p>
      <p v-if="move.ambush">Personne ne voit derrière la {{ move.obstacle === 'crest' ? 'dune' : 'haie' }}. Sur un 1 au dé, un Rôdeur surgit sur ta case.</p>
      <p v-if="actions < move.cost">Actions restantes : {{ actions }}.</p>
      <div class="door-buttons">
        <BoardButton class="door-back" :disabled="busy" @click="$emit('cancel')">Annuler</BoardButton>
        <BoardButton :disabled="busy || actions < move.cost" @click="$emit('confirm')">Franchir · {{ move.cost }} actions</BoardButton>
      </div>
    </template>
  </dialog>
</template>
