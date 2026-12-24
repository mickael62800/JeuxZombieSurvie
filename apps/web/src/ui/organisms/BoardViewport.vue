<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import type { GameState } from '../../../../../packages/protocol/game'
import { createBoard } from '../../scene/board'
import { loadSurfaces } from '../../scene/scenery/surfaces'
import { type Door, type MapId, plan } from '../../board/maps'
import type { Cell } from '../../board/types'

defineProps<{ label: string; targeting?: boolean }>()
const emit = defineEmits<{ select: [cell: Cell]; door: [door: Door]; ready: [] }>()
const host = ref<HTMLDivElement>()
const error = ref(false)
const loading = ref(true)
let disposed = false
let board: ReturnType<typeof createBoard> | undefined

onMounted(async () => {
  // Le message d’attente s’affiche avant la construction du plateau, qui occupe la page un instant.
  await new Promise(resolve => requestAnimationFrame(() => setTimeout(resolve)))
  try {
    const sheet = await loadSurfaces(plan.id as MapId)
    if (!host.value || disposed) return
    board = createBoard(host.value, sheet, cell => emit('select', cell), door => emit('door', door))
    emit('ready')
    void board.prepared.then(() => { loading.value = false })
  } catch (cause) {
    console.error(cause)
    error.value = true
  }
})

onBeforeUnmount(() => {
  disposed = true
  board?.dispose()
})
defineExpose({
  setFollow: (follow: boolean) => board?.setFollow(follow),
  setState: (state: GameState, focusCell?: string) => board?.setState(state, focusCell),
  setCovered: (covered: boolean) => board?.setCovered(covered),
  setAttackZones: (cells: string[], enabled: boolean) => board?.setAttackZones(cells, enabled),
})
</script>

<template>
  <div ref="host" class="viewport" :class="{ 'is-targeting': targeting }" :aria-label="label"></div>
  <div v-if="loading && !error" class="board-loading" role="status">Installation du quartier…</div>
  <div v-if="error" class="error" role="alert">
    Impossible d’afficher le plateau. Vérifie que WebGL est activé dans ton navigateur.
  </div>
</template>





<style scoped>
.board-loading{position:absolute;inset:0;display:grid;place-items:center;background:#111b20;color:#c5d6d4;font-size:1.05rem;letter-spacing:.02em}
</style>
