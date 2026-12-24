<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { GameState } from '../../../../../packages/protocol/game'
import { survivorAccent } from '../../board/survivors'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'

const props = defineProps<{ game: GameState; busy: boolean }>()
defineEmits<{ restart: []; close: [] }>()

const won = computed(() => props.game.phase === 'won')
const medals = computed(() => [
  { label: 'Mission accomplie', earned: won.value },
  { label: 'Aucun survivant perdu', earned: won.value && props.game.players.every(player => player.hp > 0) },
  { label: 'En ' + props.game.mission.par + ' manches ou moins', earned: won.value && props.game.round <= props.game.mission.par },
])
const dialog = ref<HTMLDialogElement>()
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="end-dialog" :class="won ? 'is-won' : 'is-lost'" aria-labelledby="end-title" @cancel.prevent="$emit('close')">
    <h2 id="end-title">{{ won ? 'Mission réussie' : 'Équipe perdue' }}</h2>
    <p>{{ game.mission.name }} · {{ game.round }} manche{{ game.round > 1 ? 's' : '' }} · {{ game.mission.kills }} robot{{ game.mission.kills > 1 ? 's' : '' }} détruit{{ game.mission.kills > 1 ? 's' : '' }}</p>
    <ul class="medals">
      <li v-for="medal in medals" :key="medal.label" :class="{ earned: medal.earned }">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.500l2.900 6.100 6.600.900-4.800 4.600 1.200 6.600-5.900-3.200-5.900 3.200 1.200-6.600L2.500 9.500l6.600-.900z" /></svg>
        <span>{{ medal.label }}</span>
        <span class="visually-hidden">{{ medal.earned ? 'obtenue' : 'manquée' }}</span>
      </li>
    </ul>
    <ul class="end-roster">
      <li v-for="(player, index) in game.players" :key="player.classId" :style="survivorAccent(index + 1)" :class="{ down: player.hp === 0 }">
        <CardArt kind="classes" :id="player.classId" />
        <strong>{{ game.classes[player.classId].name }}</strong>
        <small>Niveau {{ player.level }} · {{ player.kills }} robot{{ player.kills > 1 ? 's' : '' }}</small>
        <small>{{ player.hp ? player.hp + ' PV restants' : 'Hors combat' }}</small>
      </li>
    </ul>
    <div class="door-buttons">
      <BoardButton class="door-back" @click="$emit('close')">Voir le plateau</BoardButton>
      <BoardButton :disabled="busy" autofocus @click="$emit('restart')">Choisir une mission</BoardButton>
    </div>
  </dialog>
</template>

<style scoped>
.end-dialog{width:min(620px,calc(100% - 32px));padding:26px;border-radius:16px;border:1px solid;background:#152126;color:#eef2ee;text-align:center}
.end-dialog::backdrop{background:#081018c4}
.is-won{border-color:#8adea5}.is-lost{border-color:#e87a68}
h2{margin:0;font-size:2.1rem;letter-spacing:-.03em}.is-won h2{color:#a9f0bf}.is-lost h2{color:#ff9d8d}
.medals,.end-roster{list-style:none;margin:18px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.medals svg{width:46px;fill:#223136;stroke:#4e6266;stroke-width:1.2;stroke-linejoin:round}
.medals li{display:grid;justify-items:center;gap:4px;font-size:.8rem;color:#91a3a5}
.medals .earned{color:#ffe0a3}.medals .earned svg{fill:#f1ad57;stroke:#ffe0a3}
.end-roster li{display:grid;justify-items:center;padding:10px;border-radius:10px;background:#1e2e33;border-top:3px solid var(--survivor-color)}
.end-roster .card-art{width:72px;margin-bottom:6px}.end-roster .down .card-art{filter:grayscale(1) brightness(.6)}
.door-buttons{margin-top:22px}
.visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
@media(prefers-reduced-motion:no-preference){
  .medals .earned svg{animation:medal .5s cubic-bezier(.2,1.6,.4,1) both}
  .medals li:nth-child(2) svg{animation-delay:.15s}.medals li:nth-child(3) svg{animation-delay:.3s}
  @keyframes medal{from{transform:scale(0) rotate(-40deg)}}
}
</style>
