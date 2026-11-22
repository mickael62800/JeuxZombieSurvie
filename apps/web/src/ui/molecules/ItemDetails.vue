<script setup lang="ts">
import type { ItemCard } from '../../../../../packages/protocol/game'
import CardArt from '../atoms/CardArt.vue'

defineProps<{ card: ItemCard; itemId: string; mounted?: ItemCard }>()
const rarities: Record<ItemCard['rarity'], string> = {
  common: 'Commun',
  uncommon: 'Inhabituel',
  rare: 'Rare',
  epic: 'Épique',
  legendary: 'Légendaire',
}
</script>

<template>
  <article class="equipment-card" :data-rarity="card.rarity">
    <CardArt kind="items" :id="itemId" />
    <div class="equipment-content">
      <span class="item-rarity" :data-rarity="card.rarity">{{ rarities[card.rarity] }}</span>
      <strong>{{ card.name }}</strong>
      <dl v-if="card.mode" class="equipment-stats">
        <div><dt>Mode</dt><dd>{{ card.mode === 'melee' ? 'Mêlée' : 'Distance' }}</dd></div>
        <div><dt>Prise</dt><dd>{{ card.hands === 2 ? 'Deux mains' : 'Une main' }}</dd></div>
        <div><dt>Portée</dt><dd>{{ card.min }}–{{ card.max }}</dd></div>
        <div><dt>Dégâts / touche</dt><dd>{{ Math.min(3, (card.damage ?? 0) + (mounted?.bonusDamage ?? 0)) }}</dd></div>
        <div><dt>Dés</dt><dd>{{ (card.dice ?? 0) + (mounted?.bonusDice ?? 0) }}D6</dd></div>
        <div><dt>Réussite</dt><dd>{{ Math.max(2, (card.hit ?? 0) - (mounted?.hitReduction ?? 0)) }}+</dd></div>
      </dl>
      <small v-if="card.component">Composant de fabrication</small>
      <small v-else-if="card.throwable">Usage unique · Portée 0–2 · 1 action</small>
      <small v-else-if="card.hands === 0 && !card.accessory">Objet inutilisable</small>
      <small v-if="card.description">{{ card.description }}</small>
      <small v-if="card.accessory">{{ card.accessory === 'ranged' ? 'Accessoire pour arme à distance' : 'Accessoire pour arme' }}</small>
      <small v-if="card.bonusActions">+{{ card.bonusActions }} action au début du tour</small>
      <small v-if="card.bonusDice">+{{ card.bonusDice }} dé par attaque</small>
      <small v-if="card.bonusDamage">+{{ card.bonusDamage }} dégât{{ card.bonusDamage === 1 ? '' : 's' }} par touche · Maximum 3</small>
      <small v-if="card.hitReduction">Seuil de réussite −{{ card.hitReduction }}</small>
      <small v-if="card.defenseDice">+{{ card.defenseDice }} dé de défense</small>
    </div>
  </article>
</template>

