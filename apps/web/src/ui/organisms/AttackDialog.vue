<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type { Aim, AttackZone, CombatRoll, GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'
import { survivorAccent } from '../../board/survivors'
import { aims, robotStates } from '../progression'

const props = defineProps<{ game: GameState; cell: string; zone?: AttackZone; busy: boolean; message: string; result?: CombatRoll }>()
const emit = defineEmits<{ attack: [destination: string]; close: []; retarget: [] }>()
const dialog = ref<HTMLDialogElement>()
const selected = ref('')
const weapon = computed(() => {
  const weapons = props.zone?.weapons ?? []
  return weapons.length === 1 ? weapons[0] : weapons.find(entry => entry.id === selected.value)
})
const aim = ref<Aim | ''>('')
const aimed = computed(() => props.zone?.canAim && weapon.value?.mode === 'ranged' ? aim.value : '')
const survivor = computed(() => props.game.players[props.game.active - 1])
const enemies = computed(() => props.game.enemies.filter(enemy => enemy.hp > 0 && enemy.cell === props.cell))
const hands = { left: 'Main gauche', right: 'Main droite', skill: 'Aptitude' }

function confirmAttack() {
  if (weapon.value && !props.busy) emit('attack', weapon.value.id + ':' + props.cell + (aimed.value && ':' + aimed.value))
}
onMounted(() => dialog.value?.showModal())
</script>

<template>
  <dialog ref="dialog" class="door-dialog attack-dialog" aria-labelledby="attack-title" @cancel.prevent="!busy && $emit('close')" @close="$emit('close')">
    <h2 id="attack-title">Attaquer la zone {{ cell }}</h2>
    <p v-if="zone">Distance {{ zone.range }} · {{ zone.count }} robot{{ zone.count > 1 ? 's' : '' }}</p>
    <div class="attack-budget" aria-live="polite">
      <span>{{ game.actions }}/{{ game.actionLimit }} actions restantes</span>
      <div class="action-pips" aria-hidden="true">
        <i v-for="point in game.actionLimit" :key="point" :class="{ filled: point <= game.actions }"></i>
      </div>
    </div>
    <div class="attack-layout">
      <section>
        <div class="attack-survivor" :style="survivorAccent(game.active)">
          <CardArt kind="classes" :id="survivor.classId" />
          <div>
            <strong>Joueur {{ game.active }} · {{ game.classes[survivor.classId].name }}</strong>
            <small>{{ survivor.hp }}/4 PV</small>
            <small v-if="zone">Défense {{ zone.defenseDice }}D6 à 5+</small>
          </div>
        </div>
        <fieldset v-if="zone" class="attack-weapons" :disabled="busy">
          <legend>Arme ou aptitude</legend>
          <label v-for="entry in zone.weapons" :key="entry.id" class="attack-option">
            <input type="radio" name="attack-weapon" :checked="weapon?.id === entry.id" @change="selected = entry.id">
            <CardArt v-if="entry.id !== 'skill'" kind="items" :id="survivor[entry.id]" />
            <span>
              <strong>{{ entry.name }}</strong>
              <small>{{ entry.id === 'left' && survivor.left && game.catalog[survivor.left].hands === 2 ? 'Deux mains' : hands[entry.id] }} · Portée {{ entry.min }}–{{ entry.max }}</small>
              <small>{{ entry.dice }}D6 à {{ entry.hit }}+ · {{ entry.damage }} dégât{{ entry.damage > 1 ? 's' : '' }} par touche</small>
            </span>
          </label>
        </fieldset>
        <fieldset v-if="zone?.canAim && weapon?.mode === 'ranged'" class="attack-aims" :disabled="busy">
          <legend>Où viser</legend>
          <label class="attack-aim"><input v-model="aim" type="radio" name="attack-aim" value="">Tir normal</label>
          <label v-for="entry in aims" :key="entry.id" class="attack-aim"><input v-model="aim" type="radio" name="attack-aim" :value="entry.id">{{ entry.name }}</label>
          <small v-if="aimed">Touche à {{ Math.min(6, weapon.hit + 1) }}+. Si tu touches, {{ aims.find(entry => entry.id === aimed)?.effect }} jusqu’à la fin de la manche.</small>
          <small v-else-if="!survivor.moved">Position stable : bonus de 1 déjà compté, tant que tu ne bouges pas.</small>
        </fieldset>
      </section>
      <section aria-label="Robots dans la zone">
        <h3>Robots dans la zone</h3>
        <ul class="bag-items">
          <li v-for="(enemy, index) in enemies" :key="index" class="attack-enemy">
            <CardArt kind="robots" :id="enemy.kind" />
            <div><strong>{{ enemy.name }}</strong><small>{{ enemy.hp }}/{{ enemy.maxHp }} PV · Dégâts {{ enemy.biteDamage }}</small><small v-for="label in robotStates(enemy)" :key="label" class="robot-state">{{ label }}</small></div>
          </li>
        </ul>
        <p v-if="zone?.armoured" class="armour-warning">Titan de face : son blindage retire 1 dégât par touche. {{ zone.canAim ? 'Marque-le, passe derrière ou entre sur sa case.' : 'Passe derrière, entre sur sa case ou demande à la Tireuse de le marquer.' }}</p>
        <small v-if="enemies.length">Les touches visent le robot marqué, puis les plus faibles.</small>
        <small v-else>La zone est dégagée.</small>
      </section>
    </div>
    <p v-if="weapon?.friendlyFire" class="board-action-risk">Risque allié sur cette zone · 1 sur 6</p>
    <p v-if="result" class="attack-result" aria-live="polite">
      Dernière attaque · {{ result.damage }} dégât{{ result.damage > 1 ? 's' : '' }} · {{ result.eliminated ?? 0 }} éliminé{{ (result.eliminated ?? 0) > 1 ? 's' : '' }}
      <template v-if="result.armour"> · blindage touché {{ result.armour }} fois</template>
      <template v-if="result.aim"> · {{ aims.find(entry => entry.id === result?.aim)?.name }} : touché</template>
      <template v-if="result.friendlyFire"> · Joueur {{ result.friendlyFire.player }} −{{ result.friendlyFire.damage }} PV</template>
    </p>
    <p v-if="!game.actions">Aucune action restante.</p>
    <p v-else-if="!zone && enemies.length">Aucune arme à portée pour continuer sur cette zone.</p>
    <p v-if="message" role="status">{{ message }}</p>
    <div class="attack-confirm">
      <BoardButton :disabled="busy || !weapon" @click="confirmAttack">{{ result ? 'Continuer l’attaque' : 'Attaquer' }} · 1 action</BoardButton>
      <BoardButton v-if="game.options.targets.some(target => target.cell !== cell)" :disabled="busy" @click="$emit('retarget')">Changer de zone</BoardButton>
      <BoardButton :disabled="busy" autofocus @click="$emit('close')">{{ result ? 'Arrêter l’attaque' : 'Annuler' }}</BoardButton>
    </div>
  </dialog>
</template>

<style scoped>
.attack-dialog{width:min(700px,calc(100% - 32px))}
.attack-layout{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:14px}
.attack-layout h3{margin:0 0 8px;font-size:1rem}
.attack-budget{display:flex;align-items:center;gap:10px;margin:10px 0 14px;font-size:.85rem;color:#f4c684}
.attack-result{padding:8px;border-radius:7px;background:#25373c}
.attack-survivor,.attack-enemy,.attack-option{display:flex;align-items:center;gap:8px}
.attack-survivor{border-left:3px solid var(--survivor-color);padding-left:8px}
.attack-survivor .card-art{width:56px;flex:none}
.attack-enemy,.attack-option{padding:7px;border:1px solid #506362;border-radius:7px}
.attack-option:has(input:checked){border-color:#f1ad57;background:#342e26}
.attack-option .card-art,.attack-enemy .card-art{width:38px;flex:none}
.attack-weapons{margin:12px 0 0;padding:0;border:0;display:grid;gap:6px}
.attack-weapons legend{margin-bottom:6px}
.attack-aims{margin:12px 0 0;padding:0;border:0;display:flex;flex-wrap:wrap;gap:6px}
.attack-aims legend{margin-bottom:6px}
.attack-aims small{flex-basis:100%;margin:2px 0 0}
.attack-aim{display:flex;align-items:center;gap:5px;padding:6px 10px;border:1px solid #506362;border-radius:7px;font-size:.84rem}
.attack-aim:has(input:checked){border-color:#f1ad57;background:#342e26}
.robot-state{display:inline-block;margin-right:6px;color:#ffb59c}
.armour-warning{margin:8px 0;padding:8px 10px;border-radius:7px;background:#3a2a22;color:#ffd0b5;font-size:.82rem;line-height:1.4}
.attack-confirm{margin-top:14px;display:flex;flex-wrap:wrap;gap:8px}
@media(max-width:520px){.attack-layout{grid-template-columns:1fr}}
</style>
