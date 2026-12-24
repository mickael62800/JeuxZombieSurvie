<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'
import ItemDetails from '../molecules/ItemDetails.vue'

const props = defineProps<{ game: GameState; item: string; busy: boolean; message: string }>()
defineEmits<{ resolve: [choice: string] }>()
const dialog = ref<HTMLDialogElement>()
const replacement = ref(0)
const bag = computed(() => props.game.players[props.game.active - 1].bag)
const full = computed(() => bag.value.length >= 6)
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog loot-dialog" aria-labelledby="loot-title" @cancel.prevent @close="dialog?.showModal()">
    <h2 id="loot-title">Carte trouvée</h2>
    <div class="loot-layout">
      <ItemDetails class="loot-reveal" :item-id="item" :card="game.catalog[item]" />
      <section aria-label="Emplacements du sac à dos">
        <h3>Sac à dos · {{ bag.length }}/6</h3>
        <p>{{ full ? 'Sélectionne un objet à jeter pour prendre la carte.' : 'Tu peux ranger la carte dans un emplacement libre.' }}</p>
        <ol class="loot-slots">
          <li v-for="slot in 6" :key="slot">
            <button type="button" :disabled="busy || !full" :aria-pressed="replacement === slot"
              @click="replacement = slot">
              <CardArt v-if="bag[slot - 1]" kind="items" :id="bag[slot - 1]" />
              <span>{{ slot }} · {{ bag[slot - 1] ? game.catalog[bag[slot - 1]].name : 'Libre' }}</span>
            </button>
          </li>
        </ol>
      </section>
    </div>
    <p role="status">{{ message }}</p>
    <div class="loot-buttons">
      <BoardButton v-if="full" :disabled="busy || !replacement" @click="$emit('resolve', String(replacement))">Remplacer l’objet choisi</BoardButton>
      <BoardButton v-else :disabled="busy" @click="$emit('resolve', 'keep')">Mettre dans le sac</BoardButton>
      <BoardButton :disabled="busy" @click="$emit('resolve', 'leave')">Laisser la carte</BoardButton>
    </div>
  </dialog>
</template>

<style scoped>
.loot-dialog{width:min(640px,calc(100% - 32px))}
.loot-layout{display:grid;grid-template-columns:minmax(120px,1fr) minmax(0,2fr);gap:14px;margin-top:12px;align-items:start}
.loot-layout h3{margin:0}
.loot-slots{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px}
.loot-slots button{width:100%;height:100%;background:#26383e;color:#eef2ee;border:1px solid #607477;padding:6px;font-size:.74rem}
.loot-slots button[aria-pressed=true]{border-color:#f1ad57;background:#53402e}
.loot-slots button:disabled{opacity:1}
.loot-slots .card-art{margin:0 auto 4px;width:34px}
.loot-buttons{display:flex;flex-wrap:wrap;gap:8px}
.loot-reveal{animation:loot-reveal .35s ease-out both}
@keyframes loot-reveal{from{opacity:0;transform:translateY(8px) scale(.93)}to{opacity:1;transform:none}}
@media(prefers-reduced-motion:reduce){.loot-reveal{animation:none}}
@media(max-width:480px){.loot-layout{grid-template-columns:1fr}}
</style>
