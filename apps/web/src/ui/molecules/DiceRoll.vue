<script setup lang="ts">
defineProps<{ values: number[]; label: string }>()
const pips = [[], [5], [1, 9], [1, 5, 9], [1, 3, 7, 9], [1, 3, 5, 7, 9], [1, 3, 4, 6, 7, 9]]
const rotations = ['', 'rotateY(0deg)', 'rotateY(-90deg)', 'rotateX(-90deg)', 'rotateX(90deg)', 'rotateY(90deg)', 'rotateY(180deg)']
</script>

<template>
  <div class="dice-roll" role="img" :aria-label="label + ' · ' + values.join(', ')">
    <div v-for="(value, index) in values" :key="index" class="dice-stage" aria-hidden="true">
      <div class="die-flight" :style="{ '--die-delay': (index % 4) * 45 + 'ms' }">
        <div class="die-settle" :style="{ transform: rotations[value] }">
          <div class="die-cube">
            <div v-for="face in 6" :key="face" class="cube-face" :data-face="face">
              <span v-for="spot in 9" :key="spot" :class="{ pip: pips[face].includes(spot) }"></span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
