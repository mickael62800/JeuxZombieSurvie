<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { Appearance, PortalState } from '../../../../../packages/protocol/game'
import AppearanceCounts from '../molecules/AppearanceCounts.vue'

const props = defineProps<{ portals: PortalState[]; appearance: Appearance; now: number }>()
const dialog = ref<HTMLDialogElement>()
const revealed = computed(() => Math.floor((props.now - props.appearance.startsAt) / props.appearance.cardDuration))
const slots = computed(() => {
  const locations = props.portals.map(portal => portal.name)
  for (const card of props.appearance.cards) if (!locations.includes(card.name)) locations.push(card.name)
  return locations.map(name => {
    const index = props.appearance.cards.findIndex(card => card.name === name)
    return {
      name,
      card: index >= 0 && index <= revealed.value ? props.appearance.cards[index] : undefined,
    }
  })
})
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="appearance-dialog" aria-labelledby="appearance-title" @cancel.prevent>
    <h2 id="appearance-title">Arrivée des zombies</h2>
    <div class="appearance-slots" aria-live="polite">
      <section v-for="slot in slots" :key="slot.name" class="appearance-slot">
        <h3>{{ slot.name }}</h3>
        <Transition name="spawn-card" appear>
          <div v-if="slot.card" class="appearance-card">
            <AppearanceCounts :counts="slot.card.counts" />
          </div>
        </Transition>
      </section>
    </div>
  </dialog>
</template>

