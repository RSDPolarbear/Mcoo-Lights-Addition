<script setup lang="ts">
import { ref } from 'vue'

interface Host {
  setPapi(value: boolean): void
  setSearchlight(value: boolean): void
  setSegment(index: number): void
  openModHub(): void
  close(): void
}

const props = defineProps<{
  initialPapi: boolean
  initialSearchlight: boolean
  initialSegment: number
  segmentItems: string[]
  modVersion: string
  host: Host
}>()

const tab = ref<number>(0)
const papi = ref<boolean>(props.initialPapi)
const searchlight = ref<boolean>(props.initialSearchlight)
const segment = ref<number>(props.initialSegment)
const segmentOptions = ref<string[]>(props.segmentItems)
const version = ref<string>(props.modVersion)

function selectRender() {
  tab.value = 0
}

function selectAbout() {
  tab.value = 1
}

function onPapi(value: boolean) {
  papi.value = value
  props.host.setPapi(value)
}

function onSearchlight(value: boolean) {
  searchlight.value = value
  props.host.setSearchlight(value)
}

function onSegment(value: number) {
  segment.value = value
  props.host.setSegment(value)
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
      <div direction="column" class="title-block" gap="xxs">
        <label role="heading">Mcoo Lights Client</label>
        <label role="label">现代灯光控制 · 客户端渲染设置</label>
      </div>
      <div direction="row" class="actions" gap="xs">
        <button id="mod-hub" variant="ghost" @click="openModHub">模组中心</button>
        <button id="done" variant="primary" @click="onClose">完成</button>
      </div>
    </div>

    <div direction="row" class="tabbar" gap="xs">
      <button v-if="tab === 0" id="tab-render-active" variant="primary" class="tab" @click="selectRender">渲染</button>
      <button v-if="tab !== 0" id="tab-render" variant="ghost" class="tab" @click="selectRender">渲染</button>
      <button v-if="tab === 1" id="tab-about-active" variant="primary" class="tab" @click="selectAbout">关于</button>
      <button v-if="tab !== 1" id="tab-about" variant="ghost" class="tab" @click="selectAbout">关于</button>
    </div>

    <div v-if="tab === 0" direction="column" class="page" gap="xs">
      <div direction="row" class="cards" gap="sm">
        <surface id="render-card" variant="card" direction="column" class="card" gap="xs" padding="sm">
          <label role="heading">客户端渲染</label>
          <div direction="column" class="rows" gap="xs">
            <div direction="row" class="row">
              <label class="grow">PAPI 灯头</label>
              <toggle id="papi" :value="papi" @change="onPapi" />
            </div>
            <div direction="row" class="row">
              <label class="grow">光束灯 / 激光灯</label>
              <toggle id="searchlight" :value="searchlight" @change="onSearchlight" />
            </div>
          </div>
          <label role="label">关闭后回到未安装模组的效果，</label>
          <label role="label">仅影响本机画面。</label>
        </surface>

        <surface id="quality-card" variant="card" direction="column" class="card" gap="xs" padding="sm">
          <label role="heading">光束精度</label>
          <label role="label">遮挡射线与锥面分段</label>
          <dropdown id="segments" class="control" :items="segmentOptions" :selected="segment" @select="onSegment" />
          <label role="label">数值越高，光柱边缘与方块遮挡</label>
          <label role="label">越细腻，也越吃 CPU。</label>
        </surface>
      </div>
      <surface id="render-note" variant="well" direction="row" class="note" padding="xs">
        <label class="grow">设置即时保存 · 仅影响本机 · 按 L 可再次打开本面板</label>
      </surface>
    </div>

    <div v-if="tab === 1" direction="column" class="page" gap="sm">
      <surface id="about-card" variant="card" direction="column" class="page-card" gap="xs" padding="sm">
        <label role="heading">MCOO LIGHTS CLIENT</label>
        <div direction="column" class="about" gap="xs">
          <label>版本：v{{ version }}</label>
          <label>Mcoo-Lights-Addition 的纯客户端灯光增强。</label>
          <label>PAPI 灯头逐玩家着色，光束灯与激光灯的光束、遮挡、玻璃染色。</label>
          <label>附带灯体控制面板、参数复制器，以及 HiOre 模组中心入口。</label>
          <label>界面由 HiOre 2.0 的 Vue 3 AOT 与 Modern 主题驱动。</label>
          <label>本模组按 GPL-3.0-only 许可发布，服务端无需安装。</label>
          <label>感谢 HiOre、Mcoo 社区以及每一位测试灯光的朋友。</label>
          <label>作者：RSDPolarbear / McooServers · Copyright © McooServers</label>
        </div>
      </surface>
    </div>
  </hub>
</template>

<style scoped>
.header {
  flex-direction: row;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-sm);
}
.title-block {
  flex-grow: 1;
  justify-content: center;
  gap: var(--space-xxs);
}
.actions {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
}
.tabbar {
  flex-direction: row;
  align-items: center;
  gap: var(--space-xs);
  height: var(--size-tab);
}
.tab {
  flex-grow: 1;
  height: var(--size-tab);
}
.page {
  flex-grow: 1;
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
.control {
  width: var(--size-dropdown);
  flex-shrink: 0;
}
.note {
  flex-shrink: 0;
}
.page-card {
  flex-grow: 1;
}
.about {
  flex-grow: 1;
  justify-content: center;
  padding: var(--space-xs);
  gap: var(--space-xs);
}
</style>
