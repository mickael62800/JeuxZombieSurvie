<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { GameCommand, GameState } from '../../../../../packages/protocol/game'
import BoardButton from '../atoms/BoardButton.vue'
import CardArt from '../atoms/CardArt.vue'
import HealthPips from '../atoms/HealthPips.vue'
import LevelTrack from '../molecules/LevelTrack.vue'
import PowerPanel from './PowerPanel.vue'
import { survivorAccent } from '../../board/survivors'
import ItemDetails from '../molecules/ItemDetails.vue'

const props = defineProps<{ game: GameState; viewed: number; busy: boolean }>()
defineEmits<{ view: [player: number]; action: [type: GameCommand['type'], destination?: string]; chooseSkill: [] }>()

const player = computed(() => props.game.players[props.viewed - 1])
const activeCombinations = computed(() => {
  const { left, right } = player.value
  if (!left || !right) return []
  return (props.game.combinations ?? []).filter(({ items: [first, second] }) =>
    (left === first && right === second) || (left === second && right === first))
})
const recipients = computed(() => props.game.players.flatMap((entry, index) =>
  index + 1 !== props.viewed && entry.hp > 0 && entry.cell === player.value.cell
    ? [{ number: index + 1, full: entry.bag.length >= 6 }] : [],
))
const canAct = computed(() => props.game.phase === 'players' && props.viewed === props.game.active && !props.busy)
const twoHanded = computed(() => !!player.value.left && props.game.catalog[player.value.left].hands === 2)
const hands = ['left', 'right'] as const
const throwCell = ref('')
watch(() => [props.game.revision, props.viewed], () => { throwCell.value = '' })

function canMount(item: string, hand: typeof hands[number]) {
  const equipped = player.value[hand]
  if (!equipped) return false
  const mode = props.game.catalog[equipped].mode
  const accessory = props.game.catalog[item].accessory
  return !!mode && (accessory === 'weapon' || accessory === mode)
}
</script>

<template>
  <section class="inventory" aria-label="Équipement des survivants">
    <div class="inventory-switch" aria-label="Choisir un survivant">
      <BoardButton
        v-for="(entry, index) in game.players" :key="index" :aria-pressed="viewed === index + 1"
        :style="survivorAccent(index + 1)"
        @click="$emit('view', index + 1)"
      >{{ game.classes[entry.classId].name }}</BoardButton>
    </div>
    <div class="survivor-card" :style="survivorAccent(viewed)">
      <CardArt kind="classes" :id="player.classId" />
      <div>
        <small>Joueur {{ viewed }}</small>
        <h2>{{ game.classes[player.classId].name }}</h2>
        <HealthPips :hp="player.hp" />
        <small>{{ player.kills }} robot{{ player.kills > 1 ? 's' : '' }} détruit{{ player.kills > 1 ? 's' : '' }}</small>
      </div>
    </div>
    <div :style="survivorAccent(viewed)">
      <LevelTrack :level="player.level" />
      <PowerPanel :game="game" :viewed="viewed" :can-act="canAct" @use="$emit('action', 'use-skill', $event)" @choose="$emit('chooseSkill')" />
    </div>

    <section v-if="game.combat" class="combat-result" aria-label="Dernier combat" aria-live="polite">
      <h3>Dernier combat</h3>
      <strong>{{ game.combat.attacker }} contre {{ game.combat.target }}</strong>
      <small>Attaque</small>
      <div class="combat-dice" aria-label="Dés d’attaque">
        <span v-for="(die, index) in game.combat.dice" :key="index" :class="{ hit: die >= game.combat.threshold }">{{ die }}</span>
      </div>
      <template v-if="game.combat.defense">
        <small>Défense</small>
        <div class="combat-dice" aria-label="Dés de défense">
          <span v-for="(die, index) in game.combat.defense" :key="index" :class="{ hit: die >= (game.combat.defenseThreshold ?? 5) }">{{ die }}</span>
        </div>
      </template>
      <small>{{ game.combat.damage }} dégât{{ game.combat.damage === 1 ? '' : 's' }}</small>
    </section>



    <h3>Mains</h3>
    <small v-for="combo in activeCombinations" :key="combo.name" class="equipment-combination">
      {{ combo.name }} · +{{ combo.defenseDice }} dé de défense
    </small>
    <div class="hand-slots">
      <div v-for="hand in hands" :key="hand" class="item-slot">
        <small>{{ hand === 'left' ? 'Main gauche' : 'Main droite' }}</small>
        <template v-if="player[hand]">
          <ItemDetails :card="game.catalog[player[hand]]" :item-id="player[hand]"
            :mounted="player.attachments[hand] ? game.catalog[player.attachments[hand]] : undefined" />
          <template v-if="player.attachments[hand]">
            <div class="mounted-item">
              <CardArt kind="items" :id="player.attachments[hand]" />
              <small>Monté · {{ game.catalog[player.attachments[hand]].name }}</small>
            </div>
            <BoardButton :disabled="!canAct || player.bag.length >= 6" @click="$emit('action', hand === 'left' ? 'unmount-left' : 'unmount-right')">Démonter</BoardButton>
          </template>
          <BoardButton :disabled="!canAct || player.bag.length + (player.attachments[hand] ? 2 : 1) > 6" @click="$emit('action', hand === 'left' ? 'unequip-left' : 'unequip-right')">Ranger</BoardButton>
        </template>
        <strong v-else>{{ twoHanded ? 'Occupée' : 'Libre' }}</strong>
      </div>
    </div>

    <div class="inventory-title">
      <h3>Sac à dos</h3>
      <span>{{ player.bag.length }} / 6</span>
    </div>
    <ul v-if="player.bag.length" class="bag-items">
      <li v-for="(item, index) in player.bag" :key="index" class="item-slot">
        <ItemDetails :card="game.catalog[item]" :item-id="item" />
        <div v-if="canAct" class="item-buttons">
          <template v-if="game.catalog[item].throwable">
            <label class="throw-choice">
              Case cible
              <select v-model="throwCell">
                <option value="">Choisir une case</option>
                <option v-for="cell in game.options.throwTargets" :key="cell" :value="cell">{{ cell }}</option>
              </select>
            </label>
            <BoardButton :disabled="!throwCell || game.actions < 1" @click="$emit('action', 'throw-item', (index + 1) + ':' + throwCell)">Lancer · 1 action</BoardButton>
          </template>
          <template v-else-if="game.catalog[item].accessory">
            <template v-for="hand in hands" :key="hand">
              <BoardButton v-if="canMount(item, hand)" @click="$emit('action', hand === 'left' ? 'mount-left' : 'mount-right', String(index + 1))">
                {{ player.attachments[hand] ? 'Remplacer sur' : 'Monter sur' }} {{ game.catalog[player[hand] || ''].name }}
              </BoardButton>
            </template>
            <small v-if="!hands.some(hand => canMount(item, hand))">Équipe une arme compatible.</small>
          </template>
          <BoardButton
            v-else-if="game.catalog[item].hands === 2"
            :disabled="!!player.left || !!player.right"
            @click="$emit('action', 'equip-left', String(index + 1))"
          >Deux mains</BoardButton>
          <template v-else-if="game.catalog[item].hands === 1">
            <BoardButton :disabled="!!player.left" @click="$emit('action', 'equip-left', String(index + 1))">Gauche</BoardButton>
            <BoardButton :disabled="!!player.right || twoHanded" @click="$emit('action', 'equip-right', String(index + 1))">Droite</BoardButton>
          </template>
          <BoardButton v-for="recipient in recipients" :key="recipient.number"
            :disabled="recipient.full || game.actions < 1"
            :title="recipient.full ? 'Son sac est plein' : 'Donner cet objet · 1 action'"
            @click="$emit('action', 'give-item', (index + 1) + ':' + recipient.number)">
            Donner à J{{ recipient.number }} · 1 action
          </BoardButton>
          <BoardButton class="item-discard" @click="$emit('action', 'discard', String(index + 1))">Jeter</BoardButton>
        </div>
      </li>
    </ul>
    <small v-else>Le sac est vide.</small>


  </section>
</template>









