<script setup lang="ts">
import { ref } from 'vue'

interface Host {
  setPapi(value: boolean): void
  setSearchlight(value: boolean): void
  setSegment(index: number): void
  setTab(index: number): void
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
  props.host.setTab(0)
}

function selectAbout() {
  tab.value = 1
  props.host.setTab(1)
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
  <hub theme="soft">
    <div direction="row" class="shell">
      <surface id="nav-rail" variant="card" direction="column" class="sidebar" gap="sm" padding="sm">
        <div direction="column" class="rail-block" gap="xxs">
          <label role="heading">Mcoo</label>
          <label role="label">LIGHTS CLIENT</label>
          <label role="label">v{{ version }}</label>
        </div>
        <label class="rail-block">设置</label>
        <div direction="column" class="nav rail-block" gap="xs">
          <button v-if="tab === 0" id="tab-render-active" variant="secondary" class="nav-item" @click="selectRender">渲染</button>
          <button v-if="tab !== 0" id="tab-render" variant="ghost" class="nav-item" @click="selectRender">渲染</button>
          <button v-if="tab === 1" id="tab-about-active" variant="secondary" class="nav-item" @click="selectAbout">关于</button>
          <button v-if="tab !== 1" id="tab-about" variant="ghost" class="nav-item" @click="selectAbout">关于</button>
        </div>
        <div direction="column" class="rail-block bottom-block" gap="xs">
          <button id="mod-hub" variant="ghost" class="nav-item" @click="openModHub">模组中心</button>
        </div>
      </surface>

      <div direction="column" class="main">
        <div direction="row" class="page-head">
          <div v-if="tab === 0" direction="column" class="page-titles">
            <label v-if="tab === 99"> </label>
            <label role="title">渲染</label>
            <label>管理客户端灯光显示与光束精度。</label>
          </div>
          <div v-if="tab === 1" direction="column" class="page-titles">
            <label v-if="tab === 99"> </label>
            <label role="title">关于</label>
            <label>版本、许可与致谢。</label>
          </div>
          <button id="done" variant="primary" class="done" @click="onClose">完成</button>
        </div>

        <div v-if="tab === 0" direction="column" class="page" gap="xs">
          <label v-if="tab === 99"> </label>
          <div direction="row" class="cards" gap="sm">
            <surface id="render-card" variant="toolbar" direction="column" class="card" gap="xs" padding="xs">
              <label role="heading">客户端渲染</label>
              <div direction="column" class="rows" gap="sm">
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

            <surface id="quality-card" variant="toolbar" direction="column" class="card" gap="xs" padding="xs">
              <label role="heading">光束精度</label>
              <div direction="column" class="rows" gap="sm">
                <div direction="row" class="row">
                  <label class="grow">遮挡与分段</label>
                  <dropdown id="segments" class="control" :items="segmentOptions" :selected="segment" @select="onSegment" />
                </div>
              </div>
              <label role="label">数值越高，边缘与遮挡越细腻。</label>
              <label role="label">画面更精致，也更吃 CPU。</label>
            </surface>
          </div>

          <surface id="render-note" variant="well" direction="row" class="note" padding="xs">
            <label class="grow">设置即时保存 · 仅影响本机 · 按 L 可再次打开本面板</label>
          </surface>
        </div>

        <div v-if="tab === 1" direction="column" class="page" gap="sm">
          <label v-if="tab === 99"> </label>
          <surface id="about-card" variant="toolbar" direction="column" class="page-card" gap="xs" padding="sm">
            <label role="heading">MCOO LIGHTS CLIENT</label>
            <div direction="column" class="about" gap="xs">
              <label>版本：v{{ version }}</label>
              <label>Mcoo-Lights-Addition 的纯客户端灯光增强。</label>
              <label>PAPI 灯头逐玩家着色，光束灯与激光灯的光束、遮挡、玻璃染色。</label>
              <label>附带灯体控制面板、参数复制器，以及 HiOre 模组中心入口。</label>
              <label>界面由 HiOre 2.0 的 Vue 3 AOT 与定制 Soft 主题驱动。</label>
              <label>本模组按 GPL-3.0-only 许可发布，服务端无需安装。</label>
              <label>感谢 HiOre、Mcoo 社区以及每一位测试灯光的朋友。</label>
              <label>作者：RSDPolarbear / McooServers · Copyright © McooServers</label>
            </div>
          </surface>
        </div>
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
.page {
  flex-grow: 1;
  min-height: 0;
  gap: var(--space-xs);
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
.note {
  flex-shrink: 0;
}
.page-card {
  flex-grow: 0;
}
.about {
  flex-grow: 1;
  justify-content: flex-start;
  padding: var(--space-xs);
  gap: var(--space-xs);
}
</style>
