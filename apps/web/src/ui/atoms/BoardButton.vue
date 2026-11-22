<script setup lang="ts">
defineProps<{ disabled?: boolean }>()
</script>

<template>
  <button type="button" :disabled="disabled"><slot /></button>
</template>
