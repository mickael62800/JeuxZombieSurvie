<script setup lang="ts">
import { computed, defineAsyncComponent, onMounted, ref, watch } from 'vue'
import { type Door, plans, usePlan } from '../board/maps'
import type { Cell } from '../board/types'
import BoardButton from './atoms/BoardButton.vue'
import CombatDiceDialog from './organisms/CombatDiceDialog.vue'
import MoveDialog from './organisms/MoveDialog.vue'
import AppearanceDialog from './organisms/AppearanceDialog.vue'
import MissionPanel from './organisms/MissionPanel.vue'
import PortalPanel from './organisms/PortalPanel.vue'
import InventoryPanel from './organisms/InventoryPanel.vue'
import BoardLegend from './organisms/BoardLegend.vue'
import BoardActions from './organisms/BoardActions.vue'
import AttackDialog from './organisms/AttackDialog.vue'
import CraftDialog from './organisms/CraftDialog.vue'
import SkillDialog from './organisms/SkillDialog.vue'
import LootDialog from './organisms/LootDialog.vue'
import { getGame, sendAction } from '../game-client/session'
import type { CombatRoll, DoorRoll, GameCommand, GameState, MovementRoll, MoveOption, Special, SpecialId } from '../../../../packages/protocol/game'
import EnemyStatus from './molecules/EnemyStatus.vue'
import DoorDialog from './organisms/DoorDialog.vue'
import TurnFooter from './organisms/TurnFooter.vue'
import SquadSetup from './organisms/SquadSetup.vue'
import EndDialog from './organisms/EndDialog.vue'
import { powerLevels } from './progression'
import { survivorAccent } from '../board/survivors'
import BoardLayout from './templates/BoardLayout.vue'

// La scène 3D arrive à part : le choix de la mission s’affiche sans l’attendre, puis elle se charge en arrière-plan.
const loadBoard = () => import('./organisms/BoardViewport.vue')
const BoardViewport = defineAsyncComponent(loadBoard)
async function preload() {
  await loadBoard()
  const [{ preloadModels }, { prepareSurfaces }] = await Promise.all([import('../scene/models/survivor'), import('../scene/scenery/surfaces')])
  watch(map, id => { if (!ready.value) prepareSurfaces(id) }, { immediate: true })
  preloadModels(['tireuse', 'medecin', 'combattant', 'rodeur', 'rapide', 'titan'])
  const { diceTable } = await import('../scene/dice')
  diceTable().warm()
}
const viewport = ref<InstanceType<Awaited<ReturnType<typeof loadBoard>>['default']>>()
const ready = ref(false)
const followCamera = ref(true)
// Le plateau est démonté pendant la préparation : il faut lui renvoyer l’état à chaque nouveau montage.
watch(viewport, current => { if (!current) ready.value = false })
function boardReady() {
  ready.value = true
  viewport.value?.setFollow(followCamera.value)
}

function toggleCamera() {
  followCamera.value = !followCamera.value
  viewport.value?.setFollow(followCamera.value)
}
const state = ref<GameState>()
const map = computed(() => state.value?.map ?? 'arcades')
const plan = computed(() => plans[map.value])
// La scène lit le plan courant à sa construction : il change avant elle.
watch(map, usePlan, { immediate: true, flush: 'sync' })
const targeting = ref(false)
/** Action de classe en attente d’une case. */
const aiming = ref<SpecialId>()
const attackCell = ref<string>()
const lastAttack = ref<CombatRoll>()
const attackZone = computed(() => state.value?.options.targets.find(zone => zone.cell === attackCell.value))
watch([() => state.value?.phase, () => state.value?.active, () => state.value?.round], () => {
  targeting.value = false
  aiming.value = undefined
  attackCell.value = undefined
  lastAttack.value = undefined
})
const crafting = ref(false)
watch([() => state.value?.phase, () => state.value?.active], () => { crafting.value = false })
const clock = ref(Date.now())
const appearanceLocked = computed(() => {
  const appearance = state.value?.appearance
  return !!appearance && clock.value < appearance.endsAt
})
const reveal = computed(() => {
  const appearance = state.value?.appearance
  return appearanceLocked.value && appearance && clock.value >= appearance.startsAt ? appearance : undefined
})
const displayedEnemies = computed(() => {
  const game = state.value
  if (!game) return []
  return appearanceLocked.value ? game.enemies.slice(0, (game.appearance?.firstEnemy ?? 1) - 1) : game.enemies
})
const displayedActiveEnemy = computed(() => {
  const active = state.value?.activeEnemy
  return active && active <= displayedEnemies.value.length ? active : undefined
})
const arrivalPreviewMs = 2000
const arrivalFocus = computed(() => {
  const game = state.value
  const appearance = game?.appearance
  if (!game || !appearance || clock.value < appearance.startsAt || clock.value >= appearance.endsAt + arrivalPreviewMs) return
  const index = Math.min(appearance.cards.length - 1, Math.floor((clock.value - appearance.startsAt) / appearance.cardDuration))
  const offset = appearance.cards.slice(0, index).reduce((sum, card) => sum + card.counts.reduce((total, count) => total + count, 0), 0)
  return game.enemies[appearance.firstEnemy - 1 + offset]?.cell
})
watch(() => state.value?.appearance?.endsAt, (end, _, onCleanup) => {
  clock.value = Date.now()
  if (!end || end + arrivalPreviewMs <= clock.value) return
  const timer = window.setInterval(() => {
    clock.value = Date.now()
    if (clock.value >= end + arrivalPreviewMs) window.clearInterval(timer)
  }, 60)
  onCleanup(() => window.clearInterval(timer))
})
const busy = ref(false)
const combatDice = ref<CombatRoll>()
watch(state, (current, previous) => {
  const combat = current?.combat
  if (!previous || !combat || combat.sequence === previous.combat?.sequence) return
  combatDice.value = combat
})
watch(combatDice, (roll, _, onCleanup) => {
  if (!roll) return
  // Filet : la fenêtre se ferme d’elle-même, sauf si l’onglet a été mis en veille.
  const timer = window.setTimeout(() => { combatDice.value = undefined }, 4000)
  onCleanup(() => window.clearTimeout(timer))
})
const crossing = ref<MoveOption>()
const movementRoll = ref<MovementRoll>()
function closeCrossing() {
  crossing.value = undefined
  movementRoll.value = undefined
}
const viewed = ref(1)
const deferredSkill = ref('')
const activeSurvivor = computed(() => state.value?.players[(state.value?.active ?? 1) - 1])
const pendingSkill = computed(() => {
  const game = state.value
  const player = activeSurvivor.value
  if (game?.phase !== 'players' || !player) return
  const tier = powerLevels.findIndex((level, index) => player.level >= level && !player.skills[index])
  if (tier < 0) return
  return {
    key: [game.round, game.active, tier].join(':'),
    level: powerLevels[tier],
    cost: tier === 0 ? 0 : 1,
    choices: game.classes[player.classId].skills.slice(tier * 2, tier * 2 + 2)
      .map((skill, index) => ({ ...skill, slot: String(tier * 2 + index + 1) })),
  }
})
const learnedSkills = computed(() => {
  const player = activeSurvivor.value
  if (!player || !state.value) return []
  const skills = state.value.classes[player.classId].skills
  return player.skills.flatMap((slot, tier) => slot ? [{
    ...skills[slot - 1], tier: String(tier + 1), cost: tier === 0 ? 0 : 1, used: player.usedSkills[tier],
  }] : [])
})
watch(() => state.value?.active, player => { if (player) viewed.value = player })
const message = ref('')
const door = ref<Door>()
watch(reveal, current => {
  if (current) {
    door.value = undefined
    closeCrossing()
  }
})
const roll = ref<DoorRoll>()
const doorPlayer = ref<number>()
const doorRound = ref<number>()
const canRoll = computed(() => {
  const current = state.value
  const target = door.value
  if (!current || !target || current.phase !== 'players' || current.active !== doorPlayer.value
    || current.round !== doorRound.value || current.doors[target.id]) return false
  const cell = current.players[current.active - 1].cell
  return cell === target.inside || cell === target.outside
})

function selectDoor(target: Door) {
  if (appearanceLocked.value || targeting.value || aiming.value) return
  door.value = target
  roll.value = undefined
  doorPlayer.value = state.value?.active
  doorRound.value = state.value?.round
  message.value = canRoll.value ? '' : 'Approche le survivant actif de la porte.'
}
const errors: Record<string, string> = {
  appearance_in_progress: 'Attends la fin de la révélation des cartes.',
  confirm_crossing: 'Confirme le franchissement.',
  not_enough_actions: 'Actions insuffisantes.',
  door_closed: 'Cette porte est fermée. Clique sur la porte pour tenter de l’ouvrir.',
  door_out_of_reach: 'Le survivant actif doit être devant la porte.',
  special_unavailable: 'Cette action de classe n’est pas possible maintenant.',
  invalid_target: 'Choisis une case entourée.',
  door_already_open: 'Cette porte est déjà ouverte.',
  search_inside: 'Entre dans un bâtiment pour fouiller.',
  search_exhausted: 'Ce joueur a épuisé ses fouilles dans cette case.',
  bag_full: 'Le sac à dos est plein.',
  loot_pending: 'Choisis quoi faire de la carte trouvée.',
  no_pending_loot: 'La carte trouvée a déjà été traitée.',
  not_equippable: 'Cet objet ne peut pas être équipé.',
  hands_full: 'Libère la main requise pour équiper cette carte.',
  incompatible_accessory: 'Cet accessoire exige une arme compatible.',
  missing_accessory: 'Cette arme n’a pas d’accessoire.',
  skill_unavailable: 'Cette aptitude est verrouillée, déjà choisie ou déjà utilisée ce tour.',
  no_skill_target: 'Aucun survivant proche ne peut recevoir cette aptitude.',
  skill_already_prepared: 'Un effet de ce type est déjà prêt.',
  no_line_of_sight: 'Un mur, une porte, une haie, une dune ou la tempête bloque la ligne de vue.',
  out_of_range: 'Cette cible est hors de portée.',
  missing_components: 'Il manque un composant dans le sac.',
  invalid_recipient: 'Choisis un autre survivant en vie sur la même case.',
  recipient_bag_full: 'Le sac du destinataire est plein.',
  invalid_throw: 'Choisis une case visible à deux cases maximum.',
  fire_exists: 'Cette case est déjà en feu.',
  no_objective: 'Aucun objectif à accomplir sur cette case.',
  unknown_card: 'Cette carte n’est plus dans le sac.',
  invalid_move: 'Choisis une case voisine accessible par la rue ou une porte.',
  enemy_occupied: 'Cette case est occupée par un robot.',
  wrong_turn: 'Ce joueur ne peut pas agir pendant ce tour.',
  stale_state: 'La partie a avancé. Choisis de nouveau ton action.',
}

const errorMessage = computed(() => Object.values(errors).includes(message.value) ? message.value : '')

async function connect() {
  busy.value = true
  try {
    state.value = await getGame()
    message.value = state.value.phase === 'setup' ? '' : 'Clique sur une case voisine pour te déplacer.'
  } catch {
    message.value = 'Serveur de jeu indisponible.'
  } finally {
    busy.value = false
  }
}

function allowed(type: GameCommand['type'], phase: GameState['phase']) {
  if (type === 'choose-mission') return phase === 'setup'
  if (type === 'new-game') return phase === 'won' || phase === 'lost'
  return phase === (type === 'start-game' ? 'setup' : 'players')
}

async function act(type: GameCommand['type'], destination = '') {
  if (!state.value || !allowed(type, state.value.phase) || busy.value || appearanceLocked.value || combatDice.value) return
  busy.value = true
  if (type === 'open-door') roll.value = undefined
  const { active: player, revision } = state.value
  const command = { type, player, revision, ...(destination && { destination }) } as GameCommand
  try {
    const result = await sendAction(command)
    if (result.roll && door.value?.id === destination) roll.value = result.roll
    if (type === 'confirm-move') {
      if (result.movementRoll) movementRoll.value = result.movementRoll
      else closeCrossing()
    }
    if (!result.error && type === 'attack') lastAttack.value = result.state?.combat
    if (!result.error && type === 'new-game') {
      deferredSkill.value = ''
      viewed.value = 1
    }
    if (result.state) state.value = result.state
    if (result.error === 'unknown_game') state.value = undefined
    message.value = result.error
      ? errors[result.error] ?? 'Action indisponible. Réessaie.'
      : type === 'start-game' ? 'Clique sur une case voisine pour te déplacer.'
      : result.ability ? 'Action jouée · ' + result.ability
      : result.objective ? 'Objectif rempli · ' + result.objective + ' · 3 niveaux gagnés'
      : result.loot ? (type === 'craft' ? 'Objet fabriqué · ' : 'Carte trouvée · ') + result.state?.catalog[result.loot].name
      : type === 'give-item' ? 'Objet donné au joueur ' + destination.split(':')[1]
      : type === 'throw-item' ? 'Objet lancé sur ' + destination.split(':')[1] : ''
  } catch {
    if (type === 'confirm-move') closeCrossing()
    message.value = 'Connexion interrompue. Réessaie.'
  } finally {
    busy.value = false
  }
}

function select(cell: Cell) {
  const game = state.value
  if (!game || game.phase !== 'players' || busy.value || appearanceLocked.value || combatDice.value) return
  if (aiming.value) {
    const special = game.options.specials.find(entry => entry.id === aiming.value)
    if (!special?.targets?.includes(cell.id)) message.value = 'Choisis une case entourée en rouge.'
    else {
      aiming.value = undefined
      void act(special.id, cell.id)
    }
    return
  }
  if (targeting.value) {
    if (game.options.targets.some(zone => zone.cell === cell.id)) {
      attackCell.value = cell.id
      lastAttack.value = undefined
      message.value = ''
    } else message.value = 'Choisis une zone entourée en rouge.'
    return
  }
  const from = game.players[game.active - 1].cell
  if (from === cell.id) return
  const option = game.options.moves?.find(move => move.cell === cell.id)
  if (option && option.cost > 1) crossing.value = option
  else void act('move', cell.id)
}

function confirmCrossing() {
  if (crossing.value) void act('confirm-move', crossing.value.cell)
}

// Les gestes attendent que les fenêtres qui cachent le plateau soient fermées.
const boardCovered = computed(() => !!(attackCell.value || combatDice.value || reveal.value))
watch([boardCovered, ready], ([covered, sceneReady]) => {
  if (sceneReady) viewport.value?.setCovered(covered)
})

watch([state, ready, displayedEnemies, displayedActiveEnemy, arrivalFocus], ([snapshot, sceneReady, enemies, activeEnemy, focusCell]) => {
  if (snapshot && sceneReady) viewport.value?.setState({ ...snapshot, enemies, activeEnemy }, focusCell)
})
watch([state, ready, targeting, aiming], ([snapshot, sceneReady, attacking, special]) => {
  if (!sceneReady) return
  const cells = special ? snapshot?.options.specials.find(entry => entry.id === special)?.targets
    : attacking ? snapshot?.options.targets.map(zone => zone.cell) : undefined
  viewport.value?.setAttackZones(cells ?? [], attacking || !!special)
})

function useSpecial(special: Special) {
  targeting.value = false
  if (!special.targets) return void act(special.id, special.destination)
  aiming.value = aiming.value === special.id ? undefined : special.id
  message.value = aiming.value ? special.name + ' : clique sur une case entourée en rouge.' : ''
}

function toggleAttack() {
  aiming.value = undefined
  targeting.value = !targeting.value
  message.value = targeting.value ? 'Clique sur une zone entourée en rouge pour préparer l’attaque.' : ''
}

function closeAttack(chooseAnother = false) {
  attackCell.value = undefined
  lastAttack.value = undefined
  targeting.value = chooseAnother && !!state.value?.options.targets.length
  message.value = targeting.value ? 'Clique sur une zone entourée en rouge pour préparer l’attaque.' : ''
}
onMounted(async () => {
  await connect()
  if (state.value) setTimeout(() => void preload().catch(() => undefined), 150)
})

const enemyPhase = computed(() => state.value?.phase === 'enemies')
const seconds = computed(() => Math.max(0, Math.ceil(((state.value?.enemyDueAt ?? 0) - clock.value) / 1000)))

watch(enemyPhase, (active, _, onCleanup) => {
  if (!active) return
  let disposed = false
  let pending = false
  async function refresh() {
    clock.value = Date.now()
    if (pending) return
    pending = true
    try {
      const next = await getGame()
      if (disposed) return
      if (next.revision !== state.value?.revision || next.phase !== state.value?.phase) {
        const blast = next.blasts.find(entry => entry.sequence > (state.value?.revision ?? 0))
        if (blast) message.value = 'Le réacteur d’un Titan a explosé en ' + blast.cell + '.' + blast.victims.map(({ player, damage }) => ' Joueur ' + player + ' : −' + damage + ' PV.').join('')
        else if (next.phase === 'players') message.value = next.storm?.active ? 'La tempête se lève : dehors, plus personne ne voit au-delà de deux cases.' : 'Les robots ont joué. Nouvelle manche.'
        else message.value = ''
        state.value = next
      }
    } catch {
      if (!disposed) message.value = 'Connexion interrompue. Reconnexion en cours…'
    } finally {
      pending = false
    }
  }
  const interval = window.setInterval(refresh, 250)
  void refresh()
  onCleanup(() => {
    disposed = true
    window.clearInterval(interval)
  })
})

const turn = computed(() => state.value && {
  round: state.value.round,
  active: state.value.active,
  enemyPhase: state.value.phase === 'enemies',
  ended: state.value.phase === 'won' || state.value.phase === 'lost',
  actions: state.value.actions,
  actionLimit: state.value.actionLimit,
  players: state.value.players.map(player => ({ ...player, name: state.value!.classes[player.classId].name })),
})

const endSeen = ref(false)
watch(() => state.value?.phase, phase => { if (phase !== 'won' && phase !== 'lost') endSeen.value = false })
/** Temps laissé au survivant pour finir son geste, puis au joueur pour lire un résultat ouvert. */
const lastGestureMs = 1100
const lastResultMs = 1700
const resultOpen = computed(() => !!(door.value && roll.value || crossing.value && movementRoll.value || attackCell.value && lastAttack.value))
/** Le tour se termine seul quand toutes les actions sont dépensées et qu’aucun choix n’attend le joueur. */
const turnSpent = computed(() => {
  const game = state.value
  if (!game || game.phase !== 'players' || game.actions > 0 || game.pendingLoot) return ''
  if (busy.value || combatDice.value || appearanceLocked.value) return ''
  if (pendingSkill.value && pendingSkill.value.key !== deferredSkill.value) return ''
  return game.revision + (resultOpen.value ? ':résultat' : ':geste')
})
watch(turnSpent, (spent, _, onCleanup) => {
  if (!spent) return
  const timer = window.setTimeout(() => {
    door.value = undefined
    closeCrossing()
    closeAttack()
    aiming.value = undefined
    crafting.value = false
    void act('end-turn')
  }, resultOpen.value ? lastResultMs : lastGestureMs)
  onCleanup(() => window.clearTimeout(timer))
})

const ended = computed(() => (state.value?.phase === 'won' || state.value?.phase === 'lost') && !endSeen.value && !combatDice.value && !appearanceLocked.value)

/** La tempête s’annonce une manche à l’avance, pour laisser le temps de se mettre en place. */
const stormNotice = computed(() => {
  const storm = state.value?.storm
  if (storm?.active) return 'Tempête de sable : 2 cases de vue dehors, pour tous.'
  return storm?.rounds === 1 ? 'Tempête de sable à la prochaine manche.' : ''
})

const legend = computed(() => [
  { label: 'Survivants', kind: 'survivor' as const, count: state.value?.players.filter(player => player.hp > 0).length },
  { label: 'Robots', kind: 'robot' as const, count: displayedEnemies.value.filter(enemy => enemy.hp > 0).length },
  ...(state.value?.mission.exit ? [{ label: 'Sortie', kind: 'exit' as const }] : []),
])
</script>

<template>
  <SquadSetup v-if="state?.phase === 'setup'" :game="state" :busy="busy" :message="message"
    @start="act('start-game')" @mission="act('choose-mission', $event)" />
  <BoardLayout v-else>
    <template #scene>
      <BoardViewport
        v-if="state"
        ref="viewport"
        :targeting="targeting || !!aiming"
        :label="'Plateau 3D de la ' + plan.title"
        @select="select"
        @door="selectDoor"
        @ready="boardReady"
      />
    </template>
    <template #heading>
      <header>
        <div class="kicker">PLATEAU 3D</div>
        <h1>{{ plan.title }}<span>.</span></h1>
        <p>{{ plan.name }}</p>
        <p v-if="stormNotice" class="storm" :class="{ 'is-blowing': state?.storm?.active }" role="status">{{ stormNotice }}</p>
      </header>
    </template>
    <template #legend>
      <BoardLegend :items="legend">
        <BoardButton :disabled="!ready" @click="toggleCamera">{{ followCamera ? 'Vue d’ensemble' : 'Suivre le tour' }}</BoardButton>
      </BoardLegend>
    </template>
    <template v-if="state?.phase === 'players'" #actions>
      <BoardActions :key="state.active" :style="survivorAccent(state.active)" :options="state.options" :busy="busy || appearanceLocked || !!combatDice"
        :skills="learnedSkills" :actions="state.actions" :pending-skill="!!pendingSkill" :targeting="targeting" :aiming="aiming" :rage="activeSurvivor?.rage"
        @special="useSpecial" @search="act('search')" @interact="act('interact')" @attack="toggleAttack" @craft="crafting = true"
        @choose-skill="deferredSkill = ''" @use-skill="act('use-skill', $event)" />
    </template>
    <template v-if="state" #portals>
      <PortalPanel :portals="state.portals" :threat="state.options.threat" :noises="state.noises" :fires="state.fires" :network="state.network" :relays="state.options.relays" :latest="appearanceLocked ? [] : state.appearance?.cards ?? []">
        <template #mission>
          <MissionPanel :mission="state.mission" :round="state.round" :won="state.phase === 'won'" />
        </template>
      </PortalPanel>
    </template>
    <template v-if="state" #inventory>
      <InventoryPanel :game="state" :viewed="viewed" :busy="busy || appearanceLocked || !!combatDice" @view="viewed = $event" @action="act" @choose-skill="deferredSkill = ''" />
    </template>
    <template #controls>
      <TurnFooter :turn="turn" :busy="busy || appearanceLocked || !!combatDice" :message="state?.phase === 'won' ? 'Mission réussie.' : state?.phase === 'lost' ? 'L’équipe est hors combat.' : message" @end="act('end-turn')" @reconnect="connect" @restart="act('new-game')" @view="viewed = $event">
        <template v-if="state" #enemies>
          <EnemyStatus
            :enemies="displayedEnemies" :sheets="state.robots" :running="enemyPhase" :active="displayedActiveEnemy"
            :seconds="seconds" :intro="state.enemyIntro" :movers="state.enemyMovers" :intent="state.enemyIntent"
          />
        </template>
      </TurnFooter>
    </template>
  </BoardLayout>
  <AttackDialog v-if="attackCell && state" :key="attackCell" :game="state" :cell="attackCell" :zone="attackZone"
    :busy="busy || !!combatDice" :message="message" :result="lastAttack"
    @close="closeAttack()" @retarget="closeAttack(true)" @attack="act('attack', $event)" />
  <CraftDialog v-if="crafting && state?.phase === 'players'" :game="state" :busy="busy" :message="message"
    @craft="act('craft', $event)" @close="crafting = false" />
  <LootDialog v-if="state?.pendingLoot" :game="state" :item="state.pendingLoot" :busy="busy" :message="message"
    @resolve="act('resolve-loot', $event)" />
  <SkillDialog v-if="pendingSkill && pendingSkill.key !== deferredSkill && !state?.pendingLoot && !crafting && !appearanceLocked && !combatDice && !crossing && !door && !attackCell"
    :key="pendingSkill.key" :level="pendingSkill.level" :cost="pendingSkill.cost" :choices="pendingSkill.choices"
    :player="state?.active ?? 1" :class-id="activeSurvivor?.classId ?? false"
    :class-name="activeSurvivor ? state?.classes[activeSurvivor.classId].name : undefined" :busy="busy" :message="errorMessage"
    @choose="act('choose-skill', $event)" @defer="deferredSkill = pendingSkill.key" />
  <EndDialog v-if="ended && state" :game="state" :busy="busy" @restart="act('new-game')" @close="endSeen = true" />
  <CombatDiceDialog v-if="combatDice && !reveal" :key="combatDice.sequence" :roll="combatDice" @done="combatDice = undefined" />
  <MoveDialog
    v-if="crossing" :move="crossing" :desert="map === 'sables'" :actions="state?.actions ?? 0" :busy="busy" :roll="movementRoll"
    @cancel="closeCrossing" @confirm="confirmCrossing"
  />
  <AppearanceDialog v-if="reveal && state" :portals="state.portals" :appearance="reveal" :now="clock" />
  <DoorDialog
    v-if="door" :door="door" :forced="activeSurvivor?.classId === 'brawler'" :can-roll="canRoll" :busy="busy || appearanceLocked || !!combatDice" :roll="roll" :message="message"
    @close="door = undefined" @launch="canRoll && act('open-door', door.id)"
  />
</template>























