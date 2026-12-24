<script setup lang="ts">
import { computed } from 'vue'
import type { BuffEffect, GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import PowerIcon from '../atoms/PowerIcon.vue'
import RagePips from '../atoms/RagePips.vue'
import { effectLabels, powerLevels } from '../progression'

const props = defineProps<{ game: GameState; viewed: number; canAct: boolean }>()
defineEmits<{ use: [tier: string]; choose: [] }>()

const player = computed(() => props.game.players[props.viewed - 1])
const powers = computed(() => powerLevels.map((level, tier) => {
  const { skills } = props.game.classes[player.value.classId]
  const slot = player.value.skills[tier]
  const learned = slot ? skills[slot - 1] : undefined
  return {
    level, tier: String(tier + 1), learned, options: skills.slice(tier * 2, tier * 2 + 2),
    cost: tier === 0 ? 0 : 1, used: player.value.usedSkills[tier],
    state: learned ? 'learned' : player.value.level >= level ? 'open' : 'locked',
  }
}))
const ready = computed(() => (Object.entries(player.value.buffs) as [BuffEffect, number][]).filter(([, value]) => value))
</script>

<template>
  <section class="power-panel" aria-label="Pouvoirs du survivant">
    <h3>Spécialité</h3>
    <p class="speciality">{{ game.classes[player.classId].description }}</p>
    <RagePips v-if="player.rage !== undefined" class="speciality-rage" :rage="player.rage" />
    <h3>Pouvoirs</h3>
    <ul v-if="ready.length" class="power-ready" aria-label="Effets prêts">
      <li v-for="[effect, value] in ready" :key="effect"><PowerIcon :effect="effect" />{{ effectLabels[effect] }}{{ effect === 'taunt' ? '' : ' · ' + value }}</li>
    </ul>
    <ul class="power-list">
      <li v-for="power in powers" :key="power.level" class="power" :class="['is-' + power.state, { 'is-used': power.learned && power.used }]">
        <template v-if="power.learned">
          <PowerIcon :effect="power.learned.effect" />
          <div>
            <strong>{{ power.learned.name }}</strong>
            <small>{{ power.learned.description }}</small>
            <BoardButton v-if="canAct" :disabled="power.used || game.actions < power.cost" @click="$emit('use', power.tier)">
              {{ power.used ? 'Utilisé ce tour' : power.cost ? 'Utiliser · 1 action' : 'Utiliser · gratuit' }}
            </BoardButton>
          </div>
        </template>
        <template v-else-if="power.state === 'open'">
          <PowerIcon :effect="power.options[0].effect" />
          <div>
            <strong>Nouveau pouvoir</strong>
            <small>{{ power.options.map(option => option.name).join(' ou ') }}</small>
            <BoardButton v-if="canAct" @click="$emit('choose')">Choisir</BoardButton>
            <small v-else>À choisir pendant son tour</small>
          </div>
        </template>
        <template v-else>
          <PowerIcon effect="locked" />
          <div>
            <strong>Niveau {{ power.level }}</strong>
            <small>{{ power.options.map(option => option.name).join(' ou ') }}</small>
          </div>
        </template>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.power-list,.power-ready{list-style:none;margin:0;padding:0}

.speciality{margin:0 0 10px;font-size:.82rem;line-height:1.45;color:#c5d6d4}
.speciality-rage{margin-bottom:12px;padding:0}
.power-list{display:grid;gap:6px}
.power{display:grid;grid-template-columns:auto minmax(0,1fr);gap:10px;align-items:start;padding:9px 10px;border:1px solid #ffffff1f;border-radius:9px;background:#1b292d}
.power small{margin-top:2px;font-size:.74rem}
.power button{margin-top:7px;padding:6px 10px;font-size:.76rem}
.is-learned{border-color:color-mix(in srgb,var(--survivor-color) 55%,transparent);background:color-mix(in srgb,var(--survivor-color) 11%,#1b292d)}
.is-learned :deep(.power-icon){color:var(--survivor-color)}
.is-used{background:#1b292d}.is-used :deep(.power-icon),.is-used strong{color:#91a3a5}
.is-open{border:1px dashed #f1ad57;background:#33291c}.is-open :deep(.power-icon){color:#f1ad57}
.is-locked{padding-block:7px;color:#91a3a5}.is-locked small{color:#91a3a5}
.power-ready{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:7px}
.power-ready li{display:flex;align-items:center;gap:5px;padding:3px 9px 3px 6px;border-radius:20px;font-size:.75rem;font-weight:650;color:#bff3cd;background:#234034}
.power-ready :deep(.power-icon){width:16px;height:16px}
</style>
