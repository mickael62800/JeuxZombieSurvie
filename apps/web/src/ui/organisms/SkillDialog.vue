<script setup lang="ts">
import { onMounted, ref } from 'vue'
import type { Skill } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'
import PowerIcon from '../atoms/PowerIcon.vue'
import { survivorAccent } from '../../board/survivors'
import { effectLabels } from '../progression'

defineProps<{
  player: number; level: number; cost: number; busy: boolean; message: string
  classId: string | false; className?: string
  choices: (Skill & { slot: string })[]
}>()
defineEmits<{ choose: [slot: string]; defer: [] }>()

const dialog = ref<HTMLDialogElement>()
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="skill-dialog" :style="survivorAccent(player)" aria-labelledby="skill-title" @cancel.prevent="$emit('defer')">
    <div class="skill-heading">
      <CardArt kind="classes" :id="classId" />
      <div>
        <small>{{ className }} · niveau {{ level }}</small>
        <h2 id="skill-title">Choisis un pouvoir</h2>
        <small>Le choix est définitif. {{ level > 1 ? 'Ce palier t’a aussi donné 1 action de plus par tour.' : '' }}</small>
      </div>
    </div>
    <ul class="skill-choices">
      <li v-for="skill in choices" :key="skill.slot">
        <button type="button" class="skill-card" :disabled="busy" @click="$emit('choose', skill.slot)">
          <PowerIcon :effect="skill.effect" />
          <span class="skill-effect">{{ effectLabels[skill.effect] }}</span>
          <strong>{{ skill.name }}</strong>
          <span>{{ skill.description }}</span>
          <small>{{ cost ? '1 action' : 'Gratuit' }} · une fois par tour</small>
        </button>
      </li>
    </ul>
    <p v-if="message" role="status">{{ message }}</p>
    <BoardButton class="door-back" :disabled="busy" autofocus @click="$emit('defer')">Plus tard</BoardButton>
  </dialog>
</template>

<style scoped>
.skill-dialog{width:min(620px,calc(100% - 32px));padding:22px;border-radius:16px;border:1px solid var(--survivor-color);background:#152126;color:#eef2ee}
.skill-dialog::backdrop{background:#0c141baf}
.skill-heading{display:flex;align-items:center;gap:14px}
.skill-heading .card-art{width:76px;border:2px solid var(--survivor-color);border-radius:12px}
h2{margin:2px 0;font-size:1.6rem;letter-spacing:-.02em}
.skill-choices{list-style:none;margin:18px 0 16px;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.skill-card{width:100%;height:100%;display:grid;align-content:start;justify-items:start;gap:6px;padding:18px;text-align:left;font-weight:400;line-height:1.4;color:#c5d6d4;background:#1e2e33;border:2px solid #ffffff1c;border-radius:12px;transition:transform .15s,border-color .15s}
.skill-card:hover:not(:disabled){border-color:var(--survivor-color);transform:translateY(-3px)}
.skill-card strong{font-size:1.15rem;color:#eef2ee}
.skill-card :deep(.power-icon){width:40px;height:40px;color:var(--survivor-color)}
.skill-effect{font-size:.76rem;font-weight:650;color:var(--survivor-color)}
@media(prefers-reduced-motion:reduce){.skill-card{transition:none}}
</style>
