<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'

const props = defineProps<{ game: GameState; busy: boolean; message: string }>()
defineEmits<{ craft: [item: string]; close: [] }>()
const dialog = ref<HTMLDialogElement>()
const activePlayer = computed(() => props.game.players[props.game.active - 1])
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog craft-dialog" aria-labelledby="craft-title" @close="$emit('close')">
    <h2 id="craft-title">Fabrication</h2>
    <p>Joueur {{ game.active }} · {{ game.actions }} action{{ game.actions === 1 ? '' : 's' }} · Sac {{ activePlayer.bag.length }}/6</p>
    <ul class="bag-items">
      <li v-for="recipe in game.recipes" :key="recipe.item" class="item-slot">
        <strong>{{ game.catalog[recipe.item].name }}</strong>
        <ul class="craft-components">
          <li v-for="id in recipe.components" :key="id">
            {{ game.catalog[id].name }} · {{ activePlayer.bag.includes(id) ? 'En sac' : 'Manquant' }}
          </li>
        </ul>
        <small>{{ game.catalog[recipe.item].description }}</small>
        <BoardButton :disabled="busy || game.actions < 1 || !recipe.components.every(id => activePlayer.bag.includes(id))"
          @click="$emit('craft', recipe.item)">Fabriquer · 1 action</BoardButton>
      </li>
    </ul>
    <p role="status">{{ message }}</p>
    <form method="dialog"><button type="submit" autofocus>Fermer</button></form>
  </dialog>
</template>

<style scoped>
.craft-components{padding-left:18px;margin:5px 0;color:#c5d6d4;font-size:.8rem}
.craft-dialog .item-slot button{margin-top:5px}
.craft-dialog [role=status]:empty{display:none}
.craft-dialog form{margin-top:12px}
</style>
