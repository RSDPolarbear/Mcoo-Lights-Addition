# HiOre 2.0 Vue AOT UI 契约（客户端，26.12.32 起；27.1.1 侧栏重塑；27.1.2 俯仰步进器；27.1.3 淡黄主题；27.1.4 新 logo；27.1.5 实时刷新）

本文是 MLA 客户端 UI 的当前事实源。旧版 `PanelTheme` / `PanelIcons` 与低层
`SceneModel` + `OreBox` 面板已在 26.12.32 删除；不要再恢复。

## 1. 外部依赖

- **运行时 UI 前置（可选）**：HiOre 2.0，最低 `26.74.100`（实测 `26.74.100+26.2`）。
  `fabric.mod.json` 用 `suggests.hiore = ">=26.74.100"` 声明；不写 `depends`。
- **编译期 API**：`client/libs/hiore2.0-26.74.100+26.2.jar`（`compileOnly`，可用
  `-Phiore_jar=<path>` 覆盖）。
- **构建期 AOT 插件**：`dev.hiore.vue` `26.74.100+26.2`，从
  `client/libs/hiore-maven` 本地 Maven 仓库解析。需要 Node.js 24+；Vue 工具缓存在
  `client/.gradle/hiore-vue/node_modules`，缺失时运行 `gradle hioreInstallVueTools`。
- `client/libs/` 和 `.gradle/` 都被 `.gitignore` 排除；HiOre、插件、Vue 工具与生成 Java
  均不得进入发布 jar（发布 jar 也不得含 `.vue` / `.cjs` / `node_modules`）。

```gradle
plugins {
    id 'net.fabricmc.fabric-loom' version '1.19.4'
    id 'dev.hiore.vue' version '26.74.100+26.2'
}

hioreVue {
    sourceDir = file('src/main/vue')
    basePackage = 'dev.mcoo.lights.ui.vue'
    sourceSet = 'main'
}
```

`build` 自动运行 `hioreCompileVue` 和 `hioreValidateVue`。

## 2. 分层

```text
src/main/vue/ClientRenderPanel.vue    L 键全局面板
src/main/vue/SearchlightPanel.vue     单盏光束灯/激光灯面板
        │  dev.hiore.vue AOT
        ▼
build/generated/sources/hioreVue/java/dev/mcoo/lights/ui/vue/
        ClientRenderPanelAotScene.java
        SearchlightPanelAotScene.java
        │  公开 Host 接口 + page.scene() + page.sync(tree)
        ▼
src/main/java/dev/mcoo/lights/ui/
        ClientRenderPanelScreen.java   extends HiOreScreen
        SearchlightPanelScreen.java    extends HiOreScreen
        LightsPanelTheme.java          深海军蓝底板 / 淡黄色强调 SOFT 派生主题
        ClientRenderPanelUi.java       (反射入口)
        SearchlightUi.java             (反射入口 + 版本门控)
        HiOreModSwitcher.java          (跨模组切换 + 模组中心注册)
```

Java 只负责：

- 读取客户端状态、发送 `/trigger`、维护 10 tick 防抖和共享总线；
- 实现生成类的 `Host` 接口；
- 在 `init()` 后和每个 `tick()` 调用 `page.sync(host().scene().tree())`；
- 反射实例化屏幕类（HiOre 2.0 是 class 69，本模组编译到 21）。

显示文本、点击逻辑、页签和卡片全部由 `.vue` 渲染。不要在 Java 里重新堆低层控件。

## 3. 固定场景

- 根节点为 `<hub theme="soft">`（`hub` 产出 `SizeToken.HUB_WIDTH × HUB_HEIGHT`
  = 512×288）；模板只能有一个根节点。Java 侧同时传入 `LightsPanelTheme.THEME`：
  它从 `OreTokens.SOFT` 派生，使用深海军蓝表面（`#11151D` / `#171C26` / `#1C222E`）、
  淡黄色强调色（`#FFE08A`）、暖暗金选中态（`#3B321B`）和浅色文字；27.1.3 起底板 / 卡片色保持
  深海军蓝不变，只替换强调色、开关、滑条、焦点与选中态。俯仰数值改由 Java slot 的 `OreLabel`
  （`TextAlign.CENTER`）显示，详见 §4.2 与 §7。
- Java 侧统一：

```java
super(title, parent, page.scene().withFit(FitPolicy.NONE, Space.NONE),
        LightsPanelTheme.THEME);
```

  与 MFS 简单面板一致，固定设计画布，不随窗口放大、不重排。窗口逻辑尺寸不足 512×288
  时会显示不全；这是固定设计画布的已知边界。
- 面板显示期间使用 `OreFonts` 保存/启用 HarmonyOS Sans（HD），在 `removed()` / `onClose()`
  恢复快照；字体只影响面板，不改变游戏其它界面的字体设置。
- **Iris 光影下不请求菜单背景模糊（27.1.6）**：`ClientRenderPanelScreen` / `SearchlightPanelScreen`
  重写 `blurBackground()` 为 `!IrisCompat.shadersActive()`。HiOre 的 `HiOreScreen.extractBackground`
  默认每帧调用 `extractMenuBackground` 前的 `blurBeforeThisStratum`；开光影时这条 GUI 模糊 pass 偶尔把
  面板背后的整片背景渲染成黑色一帧（面板内容仍正常）。没开光影仍保留原模糊；开光影时背景保持清晰
  （仍由 `extractMenuBackground` 压暗），不改变面板内容、协议或数据包。
- **其它模组界面兜底（27.1.7）**：`GameRendererBlurMixin` 在 Iris shaderpack 激活且当前 Screen 类名不以
  `net.minecraft.` 开头时取消 `GameRenderer.processBlurEffect()`。这样 HiOre 自带 `HiOreModHubScreen`
  （直接调用 `blurBeforeThisStratum`）、其它 HiOreScreen 子类（26.88 的 `SceneCompositor` 模糊路径）
  以及 Clair de Mcoo 的 `IrisAddonPanelScreen` 等模组界面在光影下都不再走会偶发黑屏的原版模糊 pass。
  原版界面与没开光影时行为不变。
- 整体是「左侧栏 + 右主区」：侧栏 `surface variant="card"`、宽 `var(--size-md)`=128，
  内层内容宽 `var(--size-sm)`=96；主区 `flex-grow:1`，页头右侧放「完成」，
  侧栏底部放「模组中心」。卡片用 `variant="toolbar"`、`padding="xs"`；行控件保留右侧
  `var(--space-sm)` 内边距。
- 所有界面文字用中文（品牌/型号英文除外）。「模组中心」保留在侧栏，「完成」保留在页头。

## 4. 当前页面

### 4.1 L 键全局面板（`ClientRenderPanel.vue`）

- 侧栏：`Mcoo` / `LIGHTS CLIENT` / 版本号品牌区，「设置」分组下是 **渲染** / **关于** 两个导航按钮；
  当前页用 `secondary`（深绿），未选中用 `ghost`。底部「模组中心」打开
  `HiOreModHubScreen.open(currentScreen)`；主区页头右侧「完成」关闭。
- 主区页头：`渲染` / `关于` 标题（`role="title"`）与单行副标题；不再使用旧顶部页签行。
- 渲染页：
  - 卡片「客户端渲染」：`PAPI 灯头`、`光束灯 / 激光灯` 两个开关，直接写
    `RenderSettings`（即时保存、仅本机生效）；
  - 卡片「光束精度」：`dropdown`，六档 16/24/32/48/64/128，写入 `RenderSettings.segments`；
  - 卡片说明拆成两行短标签，底部提示条「设置即时保存 · 仅影响本机 · 按 L 可再次打开本面板」。
- 关于页：版本（`FabricLoader` 的 mcoo_lights 版本）、中文简介、GPL-3.0、
  HiOre 2.0 / Vue 3 AOT、作者/版权。

### 4.2 单灯面板（`SearchlightPanel.vue`）

- 页标题固定为 `灯具控制`（`role="title"` 的 60 设计像素 AOT 默认测量宽度只够 4 个汉字），
  副标题以 `SearchlightUi.panelTitle(boxEntityId)` 开头，显示「光束灯控制」「小光束灯控制」
  「大光束灯控制」「激光灯控制」+ `· 调整姿态、光束与共享参数。`。
  侧栏底部「模组中心」，主区页头右侧「完成」，与 L 面板相同。
- 左卡「灯体控制」：电源开关、俯仰步进器（`−` / 当前角度 / `+`；旧/小 7 档、大灯/激光灯 13 档）、
  左转/右转 22.5°。俯仰按 `SearchlightModel` 的档位表夹取，Host 提供 `nudgePitch` / `pitchText`；
  俯仰命令 10 tick 防抖，关闭时 flush；数值显示由模板 `slot name="pitch-value"` 的 Java 居中
  `OreLabel` 提供，`nudgePitch` 刷新。电源/转向仍立即发 `airport.ui` 动作 1/2/3。
- 右卡「光束参数」：
  - 光束灯有张角下拉（15/30/45/60°）；
  - 激光灯没有张角下拉，显示「固定细平行光束，无张角。」；
  - 射程滑条 10..200 格、亮度滑条 10..150%；显示文本由 Java `Host` 返回
    （`rangeText` / `brightnessText`），不在模板里做 `Math` 换算；
  - 射程/张角/亮度走乐观更新 + 10 tick 防抖，之后发
    `/trigger airport.fov` → `/trigger airport.range` 与 `/trigger airport.beamlight`；
  - 底部提示按是否有张角显示（激光灯不显示「张角」）。
- 三型号共用同一页面，尺寸固定 512×288；不再是旧的 320×180 / 480×156 布局。
- 页面关闭时 `onClose()` / `removed()` 会 flush 尚未发送的防抖命令。
- 面板显示期间每 10 tick 回读灯罩亮度/俯仰与共享总线；Vue 的电源、张角、射程、亮度、俯仰文本都从
  Host getter 读取，`page.sync()` 会把新值写进控件。正在编辑、防抖待发或刚发出等待回声的字段有 10 tick
  settle 宽限，不用旧值抢回本地控件。

## 5. 模组中心（聚合页）

- 发现规则：`fabric.mod.json` 的 `suggests.hiore` 声明即可出现在 HiOre 模组中心。
- 模组 logo：`fabric.mod.json` 的 `"icon": "assets/mcoo_lights/icon.png"` 指向 128×128 PNG
  （由用户提供的 `assets/mcoo_lights/icon.svg` 光栅化，源 SVG 保留），供 PCL / Fabric 模组元数据使用。
  HiOre 跨模组切换抽屉的 `HiOreScreenRegistry.Entry` 使用 `icon = null` +
  `textureIconId = "mcoo_lights:textures/gui/icon.png"`，菜单行因此显示新 logo 而非 `OreIcons.MENU` 三条杠；
  对应 PNG 同时放在 `assets/mcoo_lights/textures/gui/icon.png`。
- HiOre 26.74.100 的模组中心卡片仍按上游 `ToolHubScene` 的默认字形显示（其传入 icon 为 `null`），
  不读取 `fabric.mod.json` 的 icon 作为卡片大图标；模组 logo 在 PCL / Fabric 元数据入口和切换抽屉生效。
- 必须调用：

```java
HiOreModCatalog.registerLauncher(McooLightsClient.MOD_ID,
        () -> ClientRenderPanelUi.open());
```

  否则卡片可见但点击打不开面板（跨模组切换器仍使用
  `HiOreScreenRegistry.register(...)`，两者都注册在 `HiOreModSwitcher`）。
- 卡片名称/简介读取 `fabric.mod.json` 顶层 `name` / `description`；设置 Fabric `icon`
  不会替换 HiOre 内置卡片图标。简介最多两行，超长会省略。
- 当前简介（实测 `26.74.100+26.2` 两行完整显示）：

```json
"description": "纯客户端灯光增强：PAPI 灯头逐玩家着色，光束灯与激光灯的光束、遮挡、玻璃染色，以及现代控制面板和参数复制器。"
```

  改简介后必须重新打开模组中心确认没有第二个截断行（卡片显示 2 行，目标不出现省略号）。
- 本模组不写 `depends.hiore`：没有 HiOre 的客户端仍可渲染灯光；面板入口、模组中心按钮
  和单灯右键面板自动跳过。

## 6. 版本门控与无 HiOre 行为

- `SearchlightUi.MIN_HIORE = {26, 74, 100}`。
- 没装 HiOre：`SearchlightUi.available()` 为 false；`ClientRenderPanelUi.open()` /
  `SearchlightUi.open()` 直接返回；键盘 mixin 不 cancel，L 键继续走原版「进度」；右键走
  数据包原生交互。
- 装了 HiOre 但版本 < 26.74.100：`SearchlightUi.checkRequirementOrCrash()` 在客户端
  `init` 抛出带版本提示的 `IllegalStateException`，不让它静默表现为「右键没反应」。
- HiOre 2.0 本身依赖 Fabric API；本模组自身不直接依赖 Fabric API。
- 反射入口签名：
  - `ClientRenderPanelScreen(Screen parent)`；
  - `SearchlightPanelScreen(Screen parent, int boxEntityId)`；
  - 保留无 parent 的重载仅供内部/旧反射调用，正常入口会传入当前屏幕，关闭时回到 parent。

## 7. Vue AOT 限制与本项目实测坑

官方支持范围以 HiOre Wiki 的 Vue AOT 页为准；以下是本项目已经踩过并必须绕开的点。

1. **模板不能直接引用 prop 名**。例如 `:items="segmentItems"` 中的 `segmentItems`
   会报 `未知标识符`；先在脚本里复制为 `const segmentOptions = ref<string[]>(props.segmentItems)`，
   模板只用 ref 名。
2. **prop 与本地 ref 不能同名**。`const hasCone = ref<boolean>(props.hasCone)` 会让生成 Java
   出现两个同名字段，编译报「已在类中定义了变量」。本地 ref 要用可区分的名字
   （本项目用 `coneVisible` / `pitchOptions` / `coneOptions`）。
3. **嵌套 `div` / `surface` 上的 `v-if` 可能漏生成 `lastVis` 字段**（本版本 AOT 的已知问题）：
   `v-if` 只放在**控件**（label/dropdown/button/toggle 等）或**根级页面节点**上；需要按型号切换
   layout 时，用控件条件或整页根级条件，不要给卡片里的嵌套 `div` / `surface` 加 `v-if`。
   本项目激光灯就用张角 `label`/`dropdown` 的 `v-if` 和底部两条 `label` 的 `v-if`。
4. **模板表达式不支持 `Math` 和复杂 JS**。射程/亮度等数值显示由 `Host` 返回；滑条用
   `Float` 类型，事件函数交给 Java 换算。
5. **不要把 AOT 生成的 Java 当手写源码改**。每次 `gradle build` 会重新生成；
   改 UI 只改 `.vue` 或 Java 宿主。
6. **标签 ID 全局唯一**；隐藏分支与显示分支若都有 ID，要分别起不同名字。
7. **CSS 只用 HiOre token**（`var(--space-*)`、`var(--size-*)`），不要写裸 px/颜色字面量；
   只允许单类选择器和有限布局属性，不支持的规则会让 `hioreValidateVue` 失败。
8. AOT 生成的 `Host` 接口顺序/类型由 `defineProps` 决定，Java 的构造函数参数顺序必须与
   `.vue` 中 `defineProps` 完全一致；末尾为 `Host`。改 props 后同时改 Java 构造调用。
9. `label role="title"` 的 AOT 默认文本测量宽度是 `MODAL_OK_W`=60（构造时已按该宽度省略），
   事后在 CSS 里设置宽度不会重新测量文本。长页面标题应改用 `role="label"`/`role="heading"`
   或拆成固定短标题 + 说明副标题；本模组单灯页即固定「灯具控制」，灯型放副标题。
10. HiOre 26.74.100+26.2 的 AOT 条件组在同一个 `SceneModel` 从模组中心返回重挂载后不会自动填回，
    `syncConditionals(false)` 只在条件值变化时重建。L 面板通过 `Host.setTab` 记录页签，
    重新 `init()` 时对未激活的页签按钮 `keyPressed(ENTER, 0)` 再切回当前页；
    单灯面板无页签，使用侧栏按钮对内部 `refreshPulse` 条件切换两次。两处都必须在重新挂载后
    调用 `syncPage()`，否则只剩静态侧栏。
11. `OreLabel` 默认为单行省略，卡片里的长说明要拆成多个短标签；不要依赖浏览器式自动换行。
12. HiOre `OreDropdown` 弹层高度 = `items × 18 + 2` 且无滚动；13 档俯仰下拉在 512×288 画布中会
    被裁掉末尾档位（`+75°` / `+90°`）。单灯俯仰因此用 `− / 当前角度 / +` 步进器，由 Host 按 7/13 档
    夹取，不能把长档位表塞回普通 dropdown。步进器连续点击需 10 tick 防抖，避免短时间发送多条
    `/trigger airport.ui` 被服务器判为刷命令；Vue AOT 脚本不支持嵌套调用、一元负号和动态数组下标，
    步进计算与角度文案放 Java Host。
13. 居中动态数值不要用 `OreButton`：`OreButton.setText` 不调用 `markDirty`，实测服务端已改到 +30°
    而按钮仍停在 0°。使用 `<slot name="pitch-value">` + Java `OreLabel(..., TextAlign.CENTER)`，
    在 `setPitch` 调 `setText` 才会重新排版；槽位宽 `var(--size-ok)`=60 设计像素。
14. 主题只换强调色时保持 `SURFACE_BASE` / `SURFACE_CARD` / `SURFACE_RAISED_*` 不变；改
    `SECONDARY_*` 为对应暖暗金色以保持选中态协调，亮黄主按钮用深色 `TEXT_ON_ACCENT`。
15. **需要宿主周期回显的状态不要用只在初始化时赋值的本地 `ref`**。Vue AOT 的 `page.sync()` 只重新执行
    `syncBindings()`，不会重新读取 `defineProps` 初值；让绑定表达式调用 Host getter（如
    `computed(() => props.host.coneState())`、`props.host.rangeValue()`）才会在每次 sync 时重新取值。
    `OreToggle` 的 value 不生成在 `syncBindings()` 里，外部电源状态需 Host 通过公开的 `OreToggle.setOn`
    写入（`setOn` 不触发 `onChanged`）；`OreDropdown.select` 会触发 `onSelect`，程序性回填时回调必须幂等。

## 8. 验证清单

```text
gradle -p client hioreValidateVue
gradle -p client build
```

- 启动隔离 profile（HiOre 2.0 + Fabric API）：
  - 日志出现 `Mcoo Lights Client 已加载`、`HiOre 跨模组切换与模组中心入口已注册`；
  - L 键打开面板，侧栏「渲染/关于」切换；PAPI 与光束精度写入 `config/mcoo_lights_render.txt`；
  - 模组中心卡片显示中文两行简介，点击卡片打开 L 面板；
  - 大光束灯、小光束灯、激光灯右键面板分别打开对应标题；激光灯无张角控件但保留提示；
  - 调射程/亮度后数据库存更新（`mcoo_beam` / `mcoo_beam_light`），旋转后灯体 `airport_dir_*` 改变；
  - 大灯俯仰 `+` 到 `+90°`、`−` 到 `-90°`，小灯止于 ±45°；快速连点只发最后一条命令，关闭面板 flush；
  - 从模组中心返回后再次触发重挂载：L 的渲染/关于内容仍在、当前页签不丢，单灯两卡仍在；
  - 面板显示期间为 HarmonyOS Sans（HD），关闭后游戏界面字体恢复；
  - Iris 开光影（真实光影包）下反复打开/关闭 L 面板与单灯面板，无整帧背景全黑；关闭光影时仍有原菜单模糊；
  - 去掉 HiOre 仍可启动，L 走原版进度，不出现 `NoClassDefFoundError`。
- 发布 jar 检查：无 `dev/hiore/`、`.vue`、`.cjs`、`node_modules`。

实机证据见 `docs/evidence/2026-12-30-hiore2-vue-ui.md`；视觉重塑与重入修复见
`docs/evidence/2027-01-01-lights-ui-redesign.md`。
