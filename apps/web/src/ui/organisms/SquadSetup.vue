<script setup lang="ts">
import type { GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'
import HealthPips from '../atoms/HealthPips.vue'
import PowerIcon from '../atoms/PowerIcon.vue'
import { survivorAccent } from '../../board/survivors'
import { difficultyLabels } from '../progression'

defineProps<{ game: GameState; busy: boolean; message: string }>()
defineEmits<{ start: []; mission: [id: string] }>()
</script>

<template>
  <main class="squad-setup">
    <h1>Choisis ta mission</h1>
    <ul class="mission-choices">
      <li v-for="entry in game.missions" :key="entry.id">
        <button type="button" class="mission-choice" :disabled="busy" :aria-pressed="entry.id === game.mission.id" @click="$emit('mission', entry.id)">
          <span class="difficulty" :aria-label="'Difficulté : ' + difficultyLabels[entry.difficulty]">
            <i v-for="point in 3" :key="point" :class="{ filled: point <= entry.difficulty }"></i>{{ difficultyLabels[entry.difficulty] }}
          </span>
          <strong>{{ entry.name }}</strong>
          <span>{{ entry.summary }}</span>
        </button>
      </li>
    </ul>
    <section class="briefing" aria-live="polite">
      <p>{{ game.mission.briefing }}</p>
      <BoardButton :disabled="busy" @click="$emit('start')">Lancer la partie</BoardButton>
    </section>
    <p v-if="message" role="status">{{ message }}</p>
    <h2>L’équipe</h2>
    <ul class="squad-roster">
      <li v-for="(player, index) in game.players" :key="player.classId" :style="survivorAccent(index + 1)">
        <CardArt kind="classes" :id="player.classId" />
        <small>Joueur {{ index + 1 }}</small>
        <h3>{{ game.classes[player.classId].name }}</h3>
        <HealthPips :hp="player.hp" />
        <p>{{ game.classes[player.classId].description }}</p>
        <div class="roster-powers">
          <span v-for="skill in game.classes[player.classId].skills.slice(0, 2)" :key="skill.name"><PowerIcon :effect="skill.effect" />{{ skill.name }}</span>
        </div>
        <small v-if="player.left">Équipé : {{ game.catalog[player.left].name }}</small>
      </li>
    </ul>
    <h2>En face</h2>
    <ul class="robot-sheets">
      <li v-for="(sheet, index) in game.robots" :key="sheet.name">
        <CardArt kind="robots" :id="index + 1" />
        <div>
          <h3>{{ sheet.name }} <span>{{ sheet.trait }}</span></h3>
          <small>{{ sheet.hp }} PV · {{ sheet.actions }} action{{ sheet.actions > 1 ? 's' : '' }} · touche à {{ sheet.hit }}+ · {{ sheet.biteDamage }} dégât{{ sheet.biteDamage > 1 ? 's' : '' }}</small>
          <p>{{ sheet.description }}</p>
        </div>
      </li>
    </ul>
  </main>
</template>

<style scoped>
.squad-setup{max-width:1080px}
h1{letter-spacing:-.035em}
.mission-choices{list-style:none;margin:20px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:10px}
.mission-choice{width:100%;height:100%;display:grid;align-content:start;justify-items:start;gap:6px;padding:15px;text-align:left;font-weight:400;color:#c5d6d4;background:#1b292d;border:2px solid #ffffff1c;border-radius:12px}
.mission-choice strong{font-size:1.15rem;color:#eef2ee}
.mission-choice:hover{border-color:#f1ad5788}
.mission-choice[aria-pressed=true]{border-color:#f1ad57;background:#352b1e}
.difficulty{display:flex;align-items:center;gap:4px;font-size:.74rem;font-weight:650;color:#dbbf94}
.difficulty i{width:8px;height:8px;border:1px solid #d9b784}.difficulty .filled{background:#f1ad57}
.difficulty i:last-of-type{margin-right:4px}
.briefing{display:flex;align-items:center;justify-content:space-between;gap:24px;margin:14px 0 30px;padding:18px 20px;border-radius:12px;background:#0f191d}
.briefing p{margin:0;max-width:62ch;line-height:1.55;color:#dfe8e4}
.briefing button{flex:none;padding:14px 22px;font-size:1rem}
.squad-roster p{margin-bottom:0}
.roster-powers{display:grid;gap:4px;margin:4px 0 auto;font-size:.8rem;color:var(--survivor-color)}
.roster-powers span{display:flex;align-items:center;gap:6px}
.roster-powers :deep(.power-icon){width:18px;height:18px}
.robot-sheets{list-style:none;margin:12px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px}
.robot-sheets li{display:flex;gap:12px;padding:12px;border-radius:12px;background:#1b292d;border:1px solid #ffffff1c}
.robot-sheets .card-art{width:84px;height:84px;flex:none;border-radius:9px}
.robot-sheets h3{margin:0 0 2px}.robot-sheets h3 span{font-size:.78rem;color:#f4c684}
.robot-sheets p{margin:6px 0 0;font-size:.82rem;line-height:1.45;color:#c5d6d4}
@media(max-width:640px){.briefing{flex-direction:column;align-items:stretch}}
</style>
