<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{ kind: 'items' | 'classes' | 'zombies'; id: string | number | false }>()
const illustrations = import.meta.glob<string>('../../assets/cards/*/*.webp', {
  eager: true,
  import: 'default',
  query: '?url',
})
const source = computed(() => illustrations[`../../assets/cards/${props.kind}/${props.id}.webp`]
  ?? (props.kind === 'classes' ? illustrations['../../assets/cards/classes/survivor.webp'] : undefined))
</script>

<template>
  <img v-if="source" class="card-art" :src="source" alt="" width="256" height="256" decoding="async">
</template>

