<template>
  <main class="board-layout">
    <div class="board-stage">
      <slot name="scene" />
      <slot name="heading" />
      <slot name="legend" />
      <div v-if="$slots.actions" class="stage-actions">
        <slot name="actions" />
      </div>
    </div>
    <slot name="controls" />
    <slot name="portals" />
    <slot name="inventory" />
  </main>
</template>

<style scoped>
.stage-actions {
  position: absolute;
  inset: auto auto 10px 14px;
  max-width: calc(100% - 28px);
  z-index: 2;
}
</style>


