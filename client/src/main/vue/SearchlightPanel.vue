<script setup lang="ts">
import { computed, ref } from 'vue'

interface Host {
  setPower(value: boolean): void
  rotateCcw(): void
  rotateCw(): void
  setPitch(index: number): void
  stepPitch(index: number, delta: number): number
  pitchLabel(index: number): string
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
  modVersion: string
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
const version = ref<string>(props.modVersion)
const pitchText = computed(() => props.host.pitchLabel(pitch.value))
const rangeText = computed(() => props.host.rangeLabel(range.value))
const brightnessText = computed(() => props.host.brightnessLabel(brightness.value))
const refreshPulse = ref<boolean>(false)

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

function pitchDown() {
  pitch.value = props.host.stepPitch(pitch.value, 0)
  props.host.setPitch(pitch.value)
}

function pitchUp() {
  pitch.value = props.host.stepPitch(pitch.value, 1)
  props.host.setPitch(pitch.value)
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

function keepPanel() {
  refreshPulse.value = !refreshPulse.value
}
</script>

<template>
  <hub theme="soft">
    <div direction="row" class="shell">
      <surface id="lamp-nav-rail" variant="card" direction="column" class="sidebar" gap="sm" padding="sm">
        <div direction="column" class="rail-block" gap="xxs">
        <label role="heading">Mcoo</label>
        <label role="label">LIGHTS CLIENT</label>
        <label role="label">v{{ version }}</label>
        <label v-if="refreshPulse" role="label"> </label>
        </div>
        <label class="rail-block">控制</label>
        <div direction="column" class="nav rail-block" gap="xs">
          <button id="lamp-nav-active" variant="secondary" class="nav-item" @click="keepPanel">灯具控制</button>
        </div>
        <div direction="column" class="rail-block bottom-block" gap="xs">
          <button id="lamp-mod-hub" variant="ghost" class="nav-item" @click="openModHub">模组中心</button>
        </div>
      </surface>

      <div direction="column" class="main">
        <div direction="row" class="page-head">
          <div direction="column" class="page-titles">
            <label role="title">灯具控制</label>
            <label>{{ title }} · 调整姿态、光束与共享参数。</label>
          </div>
          <button id="lamp-done" variant="primary" class="done" @click="onClose">完成</button>
        </div>

        <div direction="row" class="cards" gap="sm">
          <surface id="lamp-pose-card" variant="toolbar" direction="column" class="card" gap="xs" padding="xs">
            <label role="heading">灯体控制</label>
            <div direction="column" class="rows" gap="sm">
              <div direction="row" class="row">
                <label class="grow">电源</label>
                <toggle id="lamp-power" :value="power" @change="onPower" />
              </div>
              <div direction="row" class="row">
                <label class="grow">俯仰</label>
                <button id="lamp-pitch-down" variant="secondary" class="step" @click="pitchDown">−</button>
                <div direction="row" class="pitch-value-slot" align="center">
                  <slot name="pitch-value">
                    <label class="pitch-value">{{ pitchText }}</label>
                  </slot>
                </div>
                <button id="lamp-pitch-up" variant="secondary" class="step" @click="pitchUp">+</button>
              </div>
              <div direction="column" class="rotate-block" gap="xs">
                <label role="label">水平转向</label>
                <div direction="row" class="button-row" gap="xs">
                  <button id="lamp-rotate-ccw" class="grow turn" variant="secondary" @click="rotateCcw">左转 22.5°</button>
                  <button id="lamp-rotate-cw" class="grow turn" variant="secondary" @click="rotateCw">右转 22.5°</button>
                </div>
              </div>
            </div>
          </surface>

          <surface id="lamp-beam-card" variant="toolbar" direction="column" class="card" gap="xs" padding="xs">
            <label role="heading">光束参数</label>
            <div direction="column" class="rows" gap="sm">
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
      </div>
    </div>
  </hub>
</template>

<style scoped>
.shell {
  flex-grow: 1;
  align-items: stretch;
  gap: var(--space-sm);
}
.sidebar {
  width: var(--size-md);
  flex-shrink: 0;
  align-items: center;
}
.rail-block {
  width: var(--size-sm);
  flex-shrink: 0;
  align-items: flex-start;
}
.nav {
  flex-grow: 1;
}
.bottom-block {
  justify-content: flex-end;
}
.nav-item {
  width: var(--size-sm);
  height: var(--size-control-lg);
  flex-shrink: 0;
}
.main {
  flex-grow: 1;
  min-width: 0;
  gap: var(--space-sm);
}
.page-head {
  align-items: center;
  justify-content: space-between;
  gap: var(--space-sm);
}
.page-titles {
  flex-grow: 1;
  min-width: 0;
  gap: var(--space-xxs);
}
.done {
  width: var(--size-sm);
  height: var(--size-control-lg);
  flex-shrink: 0;
}
.cards {
  flex-direction: row;
  align-items: flex-start;
  flex-grow: 1;
  min-height: 0;
  gap: var(--space-sm);
}
.card {
  flex-grow: 1;
  flex-shrink: 0;
  width: var(--size-md);
  min-width: 0;
}
.rows {
  flex-grow: 1;
  justify-content: center;
  gap: var(--space-sm);
}
.row {
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  height: var(--size-control-lg);
  gap: var(--space-xxs);
  padding-right: var(--space-sm);
}
.grow {
  flex-grow: 1;
}
.control {
  width: var(--size-sm);
  flex-shrink: 0;
}
.step {
  width: var(--size-control-lg);
  height: var(--size-control-md);
  flex-shrink: 0;
}
.pitch-value-slot {
  width: var(--size-ok);
  flex-shrink: 0;
  justify-content: center;
}
.pitch-value {
  width: var(--size-ok);
}
.rotate-block {
  gap: var(--space-xs);
}
.button-row {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
}
.turn {
  height: var(--size-control-md);
}
.slider-block {
  gap: var(--space-xxs);
  padding-right: var(--space-sm);
}
.slider-head {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
}
.slider {
  width: var(--size-md);
  flex-shrink: 0;
}
.note {
  flex-shrink: 0;
}
</style>
