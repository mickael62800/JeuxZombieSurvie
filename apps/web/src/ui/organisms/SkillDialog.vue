<script setup lang="ts">
import { onMounted, ref } from 'vue'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'

defineProps<{
  player: number; level: number; cost: number; busy: boolean; message: string
  classId: string | false; className?: string
  choices: { slot: string; name: string; description: string }[]
}>()
defineEmits<{ choose: [slot: string]; defer: [] }>()

const dialog = ref<HTMLDialogElement>()
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog skill-dialog" aria-labelledby="skill-title" @cancel.prevent="$emit('defer')">
    <h2 id="skill-title">Choisir une aptitude</h2>
    <p>Joueur {{ player }} · Palier {{ level }}</p>
    <div class="skill-dialog-layout">
      <div class="skill-portrait">
        <CardArt kind="classes" :id="classId" />
        <strong>{{ className }}</strong>
      </div>
      <ul class="bag-items">
      <li v-for="skill in choices" :key="skill.slot" class="item-slot">
        <strong>{{ skill.name }}</strong>
        <p>{{ skill.description }}</p>
        <small>{{ cost ? '1 action par utilisation' : 'Gratuite' }} · Une fois par tour</small>
        <BoardButton :disabled="busy" @click="$emit('choose', skill.slot)">Choisir {{ skill.name }}</BoardButton>
      </li>
      </ul>
    </div>
    <p v-if="message" role="status">{{ message }}</p>
    <div class="skill-dialog-footer"><BoardButton :disabled="busy" autofocus @click="$emit('defer')">Plus tard</BoardButton></div>
  </dialog>
</template>

<style scoped>
.skill-dialog-footer{margin-top:12px}
.skill-dialog li p{margin:5px 0}
.skill-dialog li button{margin-top:5px}
.skill-dialog{width:min(580px,calc(100% - 32px))}
.skill-dialog-layout{display:grid;grid-template-columns:minmax(64px,1fr) minmax(0,2.6fr);gap:12px;align-items:start}
.skill-portrait .card-art{width:100%;margin-bottom:5px}
</style>
