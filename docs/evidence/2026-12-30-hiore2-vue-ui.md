# 2026-12-30 — HiOre 2.0 Vue AOT UI 重塑（客户端 26.12.32，本地构建）

## 1. 需求与范围

- 用户 2026-12-30：HiOre 更新了，希望基于 HiOre 2.0 的新能力优化 UI；聚合页（模组中心）需要
  mod 自己接入；简介可以多写一些、写中文；可以展示两行；使用网页标准开发 GUI，不再受旧版本限制。
- 只改 `client/`；数据包 **26.46.0**、协议、渲染、复制器、存档不变。
- 目标：
  - L 键全局面板和单灯光束灯面板改成 HiOre 2.0 的 **Vue 3 SFC AOT + Modern 主题**，512×288 卡片布局；
  - 接入 HiOre 内置模组中心：`fabric.mod.json` 中文简介、`HiOreModCatalog.registerLauncher`；
  - 保持 HiOre 可选（`suggests`）；无 HiOre 时仍可渲染，面板跳过；旧 HiOre 启动硬失败。

## 2. 环境与产物

- 客户端：`mcoo_lights 26.12.32+mc26.2`（`client/VERSION` 26.12.31 → 26.12.32）。
- 数据包：`26.46.0`，测试服 `E:\Minecraft\PCL\airport-test-server` 已加载。
- 测试 profile：`E:\Harness\_test_lights`，Minecraft 26.2、Fabric Loader 0.19.3、
  HiOre 2.0 `26.74.100+26.2`、Fabric API `0.160.0+26.2`、Java 25。
- 构建：

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
```

  结果：`hioreValidateVue OK (2 files)`、`hioreCompileVue`、`compileJava`、`jar` 全部通过。
- 产物：`client/build/libs/mcoo-lights-client-26.12.32+mc26.2.jar`
  - 130275 字节
  - SHA-1 `3851df2d1a690fa1cc957e98c72f9c337a5aefae`
  - SHA-256 `bc528be18c44bb4fae5b446892bbf603dd8ee0615214800ca7efe78219c8f76e`
  - jar 检查：`dev/hiore/`、`.vue`、`.cjs`、`node_modules` 均为 0；含 2 个 AOT 场景的 6 个 class 文件。
  - `fabric.mod.json`：`suggests.hiore = ">=26.74.100"`，简介为最终中文文本（见 §4）。
- 数据包回归：`python tools/build.py` 通过；`26.46.0`（158 文件，270196 字节，SHA-1
  `228ccdf48e0fcdfd5a1d33eb0f265ade3900aa55`）未变。

## 3. 实现摘要

- Vue 源：
  - `client/src/main/vue/ClientRenderPanel.vue` → `ClientRenderPanelAotScene`；
  - `client/src/main/vue/SearchlightPanel.vue` → `SearchlightPanelAotScene`。
- Host：
  - `ClientRenderPanelScreen` / `SearchlightPanelScreen` 改为 `extends HiOreScreen`，用生成的
    `Host` 接口；构造传入 `Screen parent`，`init()` 后和每个 `tick()` 调
    `page.sync(host().scene().tree())`；
  - `ClientRenderPanelUi` / `SearchlightUi` 反射入口改为传 parent；`HiOreModSwitcher` 增加
    `HiOreModCatalog.registerLauncher`；
  - 删除旧 `PanelIcons` / `PanelTheme` 与旧低层 UI 实现。
- 固定场景：两份页面都是 `<hub theme="modern">` 512×288，
  Java 侧 `page.scene().withFit(FitPolicy.NONE, Space.NONE)`。
- `fabric.mod.json`：

```json
"description": "纯客户端灯光增强：PAPI 灯头逐玩家着色，光束灯与激光灯的光束、遮挡、玻璃染色，以及现代控制面板和参数复制器。"
```

## 4. 实机验证

### 4.1 全局面板

按 `L` 打开；`渲染` 页默认 PAPI / 光束灯均开、32 段；页头「模组中心 / 完成」，两页：

- 渲染页：![L 面板渲染页](2026-12-30-l-render.png)
- 关于页：![L 面板关于页](2026-12-30-l-about.png)

设置验证：

- 点 PAPI 开关 → `config/mcoo_lights_render.txt` 出现 `papi=false`；
- 打开光束精度下拉选 64 段 → `segments=64`；恢复后最终为 `papi=true`、`segments=32`；
- 说明 Vue 开关/下拉回调、`Host` 写 `RenderSettings`、即时保存均正常。

### 4.2 模组中心

页头「模组中心」打开 HiOre 自带聚合页：

![模组中心中的 Mcoo Lights Client 卡片](2026-12-30-mod-hub.png)

- 卡片标题 `Mcoo Lights Client`；中文简介正好两行、完整显示、无省略号：
  `纯客户端灯光增强：PAPI 灯头逐玩家着色，光束灯与激光灯的光束、遮挡、玻璃染色，以及现代控制面板和参数复制器。`
- 点击卡片 → 日志出现 `scene host attached to ClientRenderPanelScreen`，L 面板打开。
- 说明 `suggests.hiore` 发现、`HiOreModCatalog.registerLauncher`、`fabric.mod.json` 两行简介均生效。

### 4.3 单灯面板（大 / 小 / 激光灯）

用 RCON 在 `1500 200 300` 附近重建大/小/激光测试灯，并 `tp BeamTest` 到灯前右键：

| 型号 | 标题 | 结果 |
| :--- | :--- | :--- |
| 大光束灯 | 大光束灯控制 | 张角 45°、射程 100 格、亮度 100%；![大光束灯](2026-12-30-lamp-large.png) |
| 小光束灯 | 小光束灯控制 | 标题、7 档俯仰、张角控件均正常；![小光束灯](2026-12-30-lamp-small.png) |
| 激光灯 | 激光灯控制 | 无张角下拉，显示「固定细平行光束，无张角。」；底部提示不再提张角；![激光灯](2026-12-30-lamp-laser.png) |

交互验证（激光灯）：

- 点射程滑条 → UI 显示 `146 格`；RCON 查同格交互箱：
  `CustomName = "mcoo_beam 146 45"`（10 tick 防抖后的 `/trigger airport.fov` + `range` 生效）；
- 点亮度滑条 → UI 显示 `110%`；RCON 查总线：
  `CustomName = "mcoo_beam_light 110"`；
- 点「右转 22.5°」→ 同格激光灯 block_display 的 `airport_dir_0` 变成 `airport_dir_1`；
- 大/小灯 → 打开面板无异常；激光灯面板显示替代张角说明。

### 4.4 无 HiOre

把 HiOre 2.0 移出测试 profile 后重新启动：

- 日志：`Loading 49 mods`（只剩 Fabric API 模块与本模组）、`Mcoo Lights Client 已加载…`；
- 无 `NoClassDefFoundError` / `ClassNotFoundException` / HiOre 类加载异常；
- 按 `L` 输出一次
  `客户端渲染面板需要 HiOre >= 26.74.100，本次已跳过（L 键不弹面板）`；
  按键未被拦截，原版「进度」正常打开：![无 HiOre 时按 L](2026-12-30-no-hiore-l-key.png)。

## 5. 构建/渲染期间遇到并绕开的 AOT 坑

| 现象 | 根因 | 修复 | 验证 |
| :--- | :--- | :--- | :--- |
| `未知标识符: segmentItems` / `lampTitle` | 模板不能直接解析 `defineProps` 字段，只识别 ref/computed/局部状态 | 在脚本里把 props 复制成 ref（如 `segmentOptions`、`title`），模板只用 ref | `hioreValidateVue` 通过 |
| `已在类中定义了变量 segmentItems` | 本地 ref 与 prop 同名，AOT 生成两个同名字段 | prop 与本地 ref 用不同名字（`coneVisible` / `pitchOptions` / `coneOptions`） | `compileJava` 通过 |
| `找不到符号 lastVis15 / lastVis17` | AOT 对嵌套 `div`/`surface` 上的 `v-if` 漏生成 `lastVis` 字段 | `v-if` 只放控件（label/dropdown 等）或根级页面节点；激光灯改用张角控件和底部 label 的条件 | 生成 Java 编译通过，激光灯截图正常 |
| 模板数值换算不可靠 | AOT 不支持任意 JS/`Math` | 射程/亮度显示文本由 Java Host 的 `rangeLabel`/`brightnessLabel` 返回，模板插值 computed | 滑条拖动后标签和总线同步 |

这些坑已写入 `client/docs/HIORE-UI-CONTRACT.md` §7。

## 6. 结论

**通过（本地构建）**。UI 已切换到 HiOre 2.0 Vue AOT + Modern；模组中心卡片可发现、可点击；
数据包、协议、渲染与复制器未动；HiOre 仍可选。未推送、未打 tag、未发 Release；
数据包 `v26.46.0` 与客户端 `v26.12.31` 是当前已发布版本。
