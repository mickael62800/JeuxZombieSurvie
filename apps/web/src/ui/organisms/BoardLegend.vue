<script setup lang="ts">
defineProps<{ items: { label: string; kind: 'survivor' | 'robot' | 'exit'; count?: number }[] }>()
</script>

<template>
  <aside aria-label="Légende du plateau">
    <div v-for="item in items" :key="item.kind" class="key">
      <i :class="item.kind" aria-hidden="true"></i>
      {{ item.label }}
      <b v-if="item.count !== undefined">{{ item.count }}</b>
    </div>
    <slot />
  </aside>
</template>
