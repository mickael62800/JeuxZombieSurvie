<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import type { GameState } from '../../../../../packages/protocol/game'
import { createBoard } from '../../scene/board'
import type { Door } from '../../board/arcades'
import type { Cell } from '../../board/types'

defineProps<{ label: string; targeting?: boolean }>()
const emit = defineEmits<{ select: [cell: Cell]; door: [door: Door]; ready: [] }>()
const host = ref<HTMLDivElement>()
const error = ref(false)
let board: ReturnType<typeof createBoard> | undefined

onMounted(() => {
  if (!host.value) return
  try {
    board = createBoard(host.value, cell => emit('select', cell), door => emit('door', door))
    emit('ready')
  } catch (cause) {
    console.error(cause)
    error.value = true
  }
})

onBeforeUnmount(() => board?.dispose())
defineExpose({
  setFollow: (follow: boolean) => board?.setFollow(follow),
  setState: (state: GameState, focusCell?: string) => board?.setState(state, focusCell),
  setAttackZones: (cells: string[], enabled: boolean) => board?.setAttackZones(cells, enabled),
})
</script>

<template>
  <div ref="host" class="viewport" :class="{ 'is-targeting': targeting }" :aria-label="label"></div>
  <div v-if="error" class="error" role="alert">
    Impossible d’afficher le plateau. Vérifie que WebGL est activé dans ton navigateur.
  </div>
</template>




