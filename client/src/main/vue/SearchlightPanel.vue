<script setup lang="ts">
import { computed, ref } from 'vue'

interface Host {
  setPower(value: boolean): void
  rotateCcw(): void
  rotateCw(): void
  setPitch(index: number): void
  setCone(index: number): void
  setRange(value: Float): void
  setBrightness(value: Float): void
  rangeLabel(value: Float): string
  brightnessLabel(value: Float): string
  openModHub(): void
  close(): void
}

const props = defineProps<{
  lampTitle: string
  initialPower: boolean
  pitchItems: string[]
  initialPitch: number
  coneItems: string[]
  initialCone: number
  hasCone: boolean
  initialRange: Float
  initialBrightness: Float
  host: Host
}>()

const power = ref<boolean>(props.initialPower)
const pitch = ref<number>(props.initialPitch)
const cone = ref<number>(props.initialCone)
const title = ref<string>(props.lampTitle)
const pitchOptions = ref<string[]>(props.pitchItems)
const coneOptions = ref<string[]>(props.coneItems)
const coneVisible = ref<boolean>(props.hasCone)
const range = ref<Float>(props.initialRange)
const brightness = ref<Float>(props.initialBrightness)
const rangeText = computed(() => props.host.rangeLabel(range.value))
const brightnessText = computed(() => props.host.brightnessLabel(brightness.value))

function onPower(value: boolean) {
  power.value = value
  props.host.setPower(value)
}

function rotateCcw() {
  props.host.rotateCcw()
}

function rotateCw() {
  props.host.rotateCw()
}

function onPitch(value: number) {
  pitch.value = value
  props.host.setPitch(value)
}

function onCone(value: number) {
  cone.value = value
  props.host.setCone(value)
}

function onRange(value: Float) {
  range.value = value
  props.host.setRange(value)
}

function onBrightness(value: Float) {
  brightness.value = value
  props.host.setBrightness(value)
}

function openModHub() {
  props.host.openModHub()
}

function onClose() {
  props.host.close()
}
</script>

<template>
  <hub theme="modern">
    <div direction="row" class="header" gap="sm">
      <label role="heading" class="grow">{{ title }}</label>
      <div direction="row" class="actions" gap="xs">
        <button id="lamp-mod-hub" variant="ghost" @click="openModHub">模组中心</button>
        <button id="lamp-done" variant="primary" @click="onClose">完成</button>
      </div>
    </div>

    <div direction="row" class="cards" gap="sm">
      <surface id="lamp-pose-card" variant="card" direction="column" class="card" gap="xs" padding="sm">
        <label role="heading">灯体控制</label>
        <div direction="column" class="rows" gap="xs">
          <div direction="row" class="row">
            <label class="grow">电源</label>
            <toggle id="lamp-power" :value="power" @change="onPower" />
          </div>
          <div direction="row" class="row">
            <label class="grow">俯仰</label>
            <dropdown id="lamp-pitch" class="control" :items="pitchOptions" :selected="pitch" @select="onPitch" />
          </div>
          <div direction="column" class="rotate-block" gap="xs">
            <label role="label">水平转向</label>
            <div direction="row" class="button-row" gap="xs">
              <button id="lamp-rotate-ccw" class="grow" variant="secondary" @click="rotateCcw">左转 22.5°</button>
              <button id="lamp-rotate-cw" class="grow" variant="secondary" @click="rotateCw">右转 22.5°</button>
            </div>
          </div>
        </div>
      </surface>

      <surface id="lamp-beam-card" variant="card" direction="column" class="card" gap="xs" padding="sm">
        <label role="heading">光束参数</label>
        <div direction="column" class="rows" gap="xs">
          <div direction="row" class="row">
            <label v-if="coneVisible" class="grow">张角</label>
            <dropdown v-if="coneVisible" id="lamp-cone" class="control" :items="coneOptions" :selected="cone" @select="onCone" />
            <label v-if="!coneVisible" class="grow">固定细平行光束，无张角。</label>
          </div>
          <div direction="column" class="slider-block" gap="xxs">
            <div direction="row" class="slider-head" gap="xs">
              <label class="grow">射程</label>
              <label>{{ rangeText }}</label>
            </div>
            <slider id="lamp-range" class="slider" :value="range" @change="onRange" />
          </div>
          <div direction="column" class="slider-block" gap="xxs">
            <div direction="row" class="slider-head" gap="xs">
              <label class="grow">亮度</label>
              <label>{{ brightnessText }}</label>
            </div>
            <slider id="lamp-brightness" class="slider" :value="brightness" @change="onBrightness" />
          </div>
        </div>
      </surface>
    </div>

    <surface id="lamp-note" variant="well" direction="row" class="note" padding="xs">
      <label v-if="coneVisible" class="grow">张角、射程、亮度全服共享，电源与姿态由数据包同步。</label>
      <label v-if="!coneVisible" class="grow">射程、亮度全服共享，电源与姿态由数据包同步。</label>
    </surface>
  </hub>
</template>

<style scoped>
.header {
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-sm);
}
.actions {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
}
.cards {
  flex-direction: row;
  align-items: stretch;
  flex-grow: 1;
  gap: var(--space-sm);
}
.card {
  flex-grow: 1;
  flex-shrink: 0;
  width: var(--size-tool);
}
.rows {
  flex-grow: 1;
  justify-content: center;
  gap: var(--space-xs);
}
.row {
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  height: var(--size-control-md);
  gap: var(--space-sm);
}
.grow {
  flex-grow: 1;
}
.rotate-block {
  gap: var(--space-xs);
}
.button-row {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
}
.control {
  width: var(--size-dropdown);
  flex-shrink: 0;
}
.slider-block {
  gap: var(--space-xxs);
}
.slider-head {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
}
.slider {
  width: var(--size-slider);
  flex-shrink: 0;
}
.note {
  flex-shrink: 0;
}
</style>
