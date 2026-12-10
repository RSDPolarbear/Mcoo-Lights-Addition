# 2026-12-10 HiOre 跨模组切换 + 设置/关于页（客户端 26.12.17，D59）

## 1. 需求

用户原文（第一条）：

> 现在最新的UI前置支持在UI面板内切换不同模组的控制界面，你看一下，可以的话就改一个新版本直接接入UI内切换模组，
> 你去看一下作者官网的介绍，看全嗷，别看一半开始做，汉堡按钮图标放在UI左上角，灯光交互UI逻辑不变，只适配MLA主模组界面。

用户追加（第二条，附 MFS 关于页截图）：

> 能不能像这张图一样，在上面的选择栏和正式的设置选项中间加两个选择页面，一个是现在的设置页面正常使用，
> 另一个是一个关于页，关于页面内容参考图1换成本模组的内容

范围：

- HiOre 的**跨模组切换**接入 MLA 的**主界面**（L 键客户端渲染面板），不改右键探照灯的单灯交互面板；
- 面板**左上角**放汉堡按钮图标，点开 HiOre 的切换抽屉；
- 主界面顶部加 **「设置 / 关于」两个页签**：设置页保持原有开关/光束精度/完成，关于页放本模组的版本、简介、致谢、作者、Copyright；
- 只改客户端，数据包 `26.27.0` 与 `dist/` 不动；客户端版本 `26.12.16 → 26.12.17`。

## 2. 官方文档核对（先看全，再做）

按作者仓库/ Wiki 逐页读完，再动代码：

| 来源 | 页面 |
| :--- | :--- |
| 仓库 README | <https://github.com/GeminiAlpha-1/HiOre> |
| Wiki | [Home](https://github.com/GeminiAlpha-1/HiOre/wiki)、[Installation](https://github.com/GeminiAlpha-1/HiOre/wiki/Installation)、[Getting-Started](https://github.com/GeminiAlpha-1/HiOre/wiki/Getting-Started)、[Architecture](https://github.com/GeminiAlpha-1/HiOre/wiki/Architecture)、[Theming-Fonts](https://github.com/GeminiAlpha-1/HiOre/wiki/Theming-Fonts)、[Components](https://github.com/GeminiAlpha-1/HiOre/wiki/Components)、[Components-Basic](https://github.com/GeminiAlpha-1/HiOre/wiki/Components-Basic)、[Components-Navigation](https://github.com/GeminiAlpha-1/HiOre/wiki/Components-Navigation)、[Components-Scrolling-Layout](https://github.com/GeminiAlpha-1/HiOre/wiki/Components-Scrolling-Layout)、[Components-Overlays](https://github.com/GeminiAlpha-1/HiOre/wiki/Components-Overlays)、[Components-Game-Objects](https://github.com/GeminiAlpha-1/HiOre/wiki/Components-Game-Objects)、[Custom-Rendering](https://github.com/GeminiAlpha-1/HiOre/wiki/Custom-Rendering)、[Showcase](https://github.com/GeminiAlpha-1/HiOre/wiki/Showcase)、[Versioning](https://github.com/GeminiAlpha-1/HiOre/wiki/Versioning)、[FAQ](https://github.com/GeminiAlpha-1/HiOre/wiki/FAQ) |

关键结论（对应 HiOre `26.52.57+26.2` 的 E6 扩展，当前实例 `26.52.60+26.2`）：

- `HiOreScreenRegistry.register(new Entry(id, title, icon, textureIconId, priority, available, opener))`：
  注册“可被切换的界面”，抽屉按 `priority` 升序、再按 id 排序；`available` 为 `BooleanSupplier`，返回 false 的条目不出现在抽屉。
- `HiOreHost#openModSwitcher(currentId)`：打开**左侧 160px 抽屉**（`OverlayManager.Layer.MODAL`），
  条目 = 图标 + 名称，**当前项带 `ACCENT` 左侧强调条**；点条目关闭抽屉并执行该条目的 `opener`；
  点右侧遮罩 / `Esc` / 右上 × 关闭；再次调用为开关切换、不会叠层（26.52.60 的 E6 修复）。
- `OreIcons.MENU` 是 **16×16 汉堡**，正好用于左上角按钮。
- 全局键 `key.hiore.open_menu` 默认未绑定，走 `HiOreScreenRegistry.openLastOrDefault()`；本功能不依赖它。
- MFS `26.6.0` 已用同一套 API 注册 `elytra_flight_simulator:panel`（`HiOreSupport#registerSwitcherEntry`），
  可作为同作者的现成对照实现。

## 3. 实现

| 文件 | 改动 |
| :--- | :--- |
| `client/src/main/java/dev/mcoo/lights/ui/HiOreModSwitcher.java`（新增） | 注册 `mcoo_lights:panel`：标题 `Mcoo Lights`、`OreIcons.MENU`、priority 100、`available = SearchlightUi::available`、`opener = ClientRenderPanelUi.open()`；HiOre 不可用时直接跳过，注册异常只记日志 |
| `client/src/main/java/dev/mcoo/lights/McooLightsClient.java` | 启动时 `SearchlightUi.checkRequirementOrCrash()` 之后、`SearchlightUi.available()` 为 true 时调 `HiOreModSwitcher.register()`（没装 HiOre 不加载集成类；版本不够仍按旧逻辑硬失败） |
| `client/src/main/java/dev/mcoo/lights/ui/ClientRenderPanelScreen.java` | 新增 `HiOreHost host` 字段（`HiOreHost.mount` 的返回值）；**标题行**：左上角 `OreIconButton(OreIcons.MENU, 16)`（`hitPadding = 4`，点击调 `host.openModSwitcher(SCREEN_ID)`）+ 模组名 `Mcoo Lights Client`（HEADING）；**下一行页签**：`OreTabs`「设置 / 关于」（`TabSizing.AUTO`，带自定义齿轮/info 图标，绿色强调条）；设置页/关于页各一个 `OreBox`，页签回调只记 `pendingPage`，下一 tick 在 root 上 `removeChild`/`addChild` 换页（不重建 host）；面板 224→**250**（标题行 20 + 行距 4 + 页签 22 + 行距 4 + 设置页 184 + padding 16），`FitPolicy.CONTAIN` 让小窗口等比缩小；关于页居中显示版本（`FabricLoader` 读 mod metadata）、简介、GPL-3.0、致谢、作者、Copyright，**无完成按钮、无 PAPI 描述行** |
| `client/src/main/java/dev/mcoo/lights/ui/PanelIcons.java`（新增） | HiOre 内置图标没有齿轮/info；用 `IconRegistry.register(IconKey, IconSpec.ofStrings(...))` 注册 8×8 `mcoo_lights:gear` / `mcoo_lights:info`，`OreTabs.Tab.of(label, icon)` 显示 |
| `client/LICENSE` / `client/src/main/resources/fabric.mod.json` | 客户端许可 `MIT` → **`GPL-3.0-only`**（LICENSE 换成 GPL-3.0 全文 + `Copyright (C) 2026 McooServers`；`fabric.mod.json` license 同步；README/NOTICE/AGENTS 同步） |
| `client/VERSION` | `26.12.16` → **`26.12.17`** |
| 未改 | `SearchlightPanelScreen` / `SearchlightPanelMixin` / `/trigger airport.ui` 协议 / 单灯面板行顺序与控件语义——**灯光交互 UI 逻辑不变**；数据包 `VERSION 26.27.0`、`dist/` 均未动 |

设计取舍：

- **只注册主界面**：右键探照灯面板是“点中那盏灯”的交互面板，不进入跨模组抽屉（用户要求“只适配 MLA 主模组界面”）。
- **对齐 MFS 写法**：同样的 `OreIconButton(MENU, 16)` + `setHitPadding(4)` + `host.openModSwitcher("modid:panel")`；
  条目图标与 MFS 一致用 `OreIcons.MENU`（HiOre 内置 16×16 图标里没有灯光/探照灯专用图标）。
- 屏幕类仍由 `ClientRenderPanelUi` 反射实例化（HiOre class 69 / 本模组 class 65 的既有约束不变）。

## 4. 实机验证

环境：测试服 `127.0.0.1:25566`（数据包 `26.27.0` 已同步）；客户端 `26.12.17+mc26.2` + HiOre `26.52.60+26.2`
+ MFS `26.6.0`（已注册 `elytra_flight_simulator:panel`）；F2 截图，窗口内容区 1264×681。

### 4.1 L 面板 + 左上角汉堡

按 `L` 打开「灯光设置」；标题最左出现汉堡按钮（16×16，三横线），标题文字右移，原开关/精度/完成布局不变：

![L 面板左上角汉堡](2026-12-10-hiore-mod-switcher-mla-panel.png)

### 4.2 汉堡 → 跨模组抽屉（当前项 = Mcoo Lights）

鼠标点汉堡（窗口坐标 348,184）→ 左侧抽屉打开，标题 `HiOre` + 关闭 ×，两个条目：
`Mcoo Flight Simulator`、`Mcoo Lights`；**当前项 `Mcoo Lights` 左侧绿色强调条**：

![抽屉：当前 Mcoo Lights](2026-12-10-hiore-mod-switcher-drawer-mla-current.png)

### 4.3 抽屉 → 切到 MFS 主界面

点 `Mcoo Flight Simulator` → 关闭抽屉并打开 MFS 的「Mcoo Flight Simulator · 简单面板」；
MFS 面板左上角同样有它自己的汉堡（该模组既有实现）：

![切换到 MFS 面板](2026-12-10-hiore-mod-switcher-mfs-panel.png)

### 4.4 MFS 汉堡 → 抽屉（当前项 = MFS）→ 切回 MLA

点 MFS 左上角汉堡（窗口坐标 223,78）→ 抽屉打开，**当前项变成 `Mcoo Flight Simulator`**（绿色强调条在 MFS 行）：

![抽屉：当前 Mcoo Flight Simulator](2026-12-10-hiore-mod-switcher-drawer-mfs-current.png)

点 `Mcoo Lights` → 切回「灯光设置」面板，汉堡/开关/光束精度/完成均正常：

![切回 MLA 面板](2026-12-10-hiore-mod-switcher-back-to-mla.png)

### 4.5 日志（`logs/latest.log`）

```text
[21:52:11] [Render thread/INFO]: HiOre 跨模组切换条目已注册：mcoo_lights:panel
[21:52:11] [Render thread/INFO]: Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板
[21:53:17] [Render thread/INFO]: [hiore] screen host attached to ClientRenderPanelScreen
[21:53:17] [Render thread/INFO]: [hiore] scene mounted on ClientRenderPanelScreen
[21:54:04] [Render thread/INFO]: [hiore] scene unmounted from ClientRenderPanelScreen
[21:54:32] [Render thread/INFO]: [hiore] screen host attached to ClientRenderPanelScreen
[21:54:32] [Render thread/INFO]: [hiore] scene mounted on ClientRenderPanelScreen
[21:54:53] [Render thread/INFO]: [hiore] scene unmounted from ClientRenderPanelScreen
[21:55:16] [Render thread/INFO]: [hiore] screen host attached to SearchlightPanelScreen
[21:55:16] [Render thread/INFO]: [hiore] scene mounted on SearchlightPanelScreen
```

无 `mcoo_lights` 相关异常；`SearchlightPanelScreen` 的挂载日志说明右键面板仍走原路径。
日志里的 `GL ERROR 65539: Invalid key -1` 在 21:52:31（早于任何 HiOre 面板、进入世界后资源重载时）就已出现，
属既有环境噪声，与本次 UI 改动无关。

### 4.6 灯光交互 UI 不变（右键吊装灯）

站到 `(581.2,-42.5,275.3)` 看向吊装灯底座箱 `(579.5,-38.25,272.5)`（yaw 149 / pitch -39）后右键：
弹出**原来的单灯面板**（电源 / 转向 / 俯仰 -30° / 张角 45° / 射程 100 / 完成），**没有汉堡按钮**、
行顺序和控件与 26.12.16 一致：

![右键单灯面板未变](2026-12-10-hiore-mod-switcher-searchlight-panel-unchanged.png)

### 4.7 接入切换后的 jar 复测（页签追加前）

给 `McooLightsClient` 加 `if (SearchlightUi.available())` 守卫（没装 HiOre 时不加载集成类）后重新构建
（当时 jar 仍无页签，72689 bytes），重启客户端（854×480）复测：L 面板左上角汉堡正常、点开抽屉仍列出 MFS + MLA
且当前项 MLA 高亮；日志 `[21:59:10] HiOre 跨模组切换条目已注册：mcoo_lights:panel`。

![接入切换后：L 面板汉堡](2026-12-10-hiore-mod-switcher-final-jar-panel.png)

![接入切换后：抽屉当前 Mcoo Lights](2026-12-10-hiore-mod-switcher-final-jar-drawer.png)

### 4.8 追加需求：标题行 + 设置/关于页签（最终 UI）

按用户第二/三/四条消息：**汉堡按钮那行保留，按钮右边放模组名；选择条（页签）放在这一行下面**。
标题行 = `[☰] Mcoo Lights Client`，下一行 = `OreTabs`「⚙ 设置 / ⓘ 关于」（`TabSizing.AUTO`，选中项绿色强调条），
再下面是页面内容。设置页保持原内容，关于页内容参考 MFS 关于页换成本模组：

- **设置页（默认）**：标题行汉堡 + 模组名；页签行 `⚙ 设置`（选中）/ `ⓘ 关于`；下面仍是「客户端渲染」两个并排开关、
  「探照灯」光束精度六档、完成；注释行缩短为「关 = 未启用模组效果（仅本机）」以适配小窗口等比缩放。
- **页签图标**：HiOre 内置只有 CHECK/CLOSE/SEARCH/DOT/PLUS/MENU，没有齿轮/info；新增 `ui/PanelIcons`，
  用 `IconRegistry.register(IconKey, IconSpec.ofStrings(...))` 注册 8×8 `mcoo_lights:gear` / `mcoo_lights:info`，
  页签通过 `OreTabs.Tab.of(label, icon)` 显示。
- **关于页**：`MCOO LIGHTS CLIENT` / `v26.12.17+mc26.2`（从 Fabric mod metadata 动态读，不写死）/
  一句简介 / **GPL-3.0** 开源协议 / 致谢 HiOre 与 Mcoo 社区 / **作者 `RSDPolarbear / McooServers`** /
  **`Copyright © McooServers`**，全部居中；**没有完成按钮**（用 Esc 或切回设置页关闭），也**没有 PAPI 描述行**。
- **页签切换**：点「关于」→ 关于页（绿色强调条移到关于）；点「设置」→ 回设置页，原控件全部正常。
- **设置页回归**：点 `PAPI灯` 开关 → `config/mcoo_lights_render.txt` 写 `papi=false`，再点回 `papi=true`；切页后控件仍工作。
- **标题行汉堡**：打开 HiOre 抽屉，当前项 `Mcoo Lights` 高亮；在关于页点汉堡同样正常。
- **尺寸**：面板 224→**250**（标题行 20 + 行距 4 + 页签 22 + 行距 4 + 设置页 184 + padding 16），
  带 `FitPolicy.CONTAIN`；854×480（GUI scale 2）窗口下等比缩小后完整显示，无裁切。
- **许可**：客户端 `LICENSE` 换 GPL-3.0 全文、`fabric.mod.json` `license = GPL-3.0-only`，
  Copyright (C) 2026 McooServers；PAPI 来源代码仍是 MIT（兼容 GPL-3.0），NOTICE 保留。

![最终设置页：标题行 + 带图标页签 + 原设置内容](2026-12-10-hiore-mod-switcher-tabs-settings.png)

![最终关于页：带图标页签、无完成按钮、GPL/作者/Copyright](2026-12-10-hiore-mod-switcher-tabs-about.png)

## 5. 结论

- MLA 主界面已接入 HiOre 跨模组切换：左上角汉堡打开抽屉、当前项高亮、与 MFS 面板双向切换正常。
- 主界面已加「标题行（汉堡 + 模组名）/ 带图标页签行（⚙ 设置 / ⓘ 关于）」：设置页保持原功能（开关/光束精度/完成），
  关于页为 Mcoo Lights 版本/简介/GPL-3.0/致谢/作者/Copyright（无完成按钮）；面板 320×250，页签切换、设置开关、标题行汉堡均实机验证。
- 客户端许可已改为 **GPL-3.0-only**（Copyright (C) 2026 McooServers），PAPI 来源代码 MIT 兼容保留。
- 单灯交互面板、`/trigger` 协议、光束/渲染逻辑均未改动；数据包与已发布 `v26.27.0` 不受影响。
- 版本：客户端 `client/VERSION` = `26.12.17`，最终 jar = `mcoo-lights-client-26.12.17+mc26.2.jar`
  （`client/build/libs/`，**87406 bytes，SHA-1 `2ce58523d28f05123b997dc18fefaee199b6debc`**，已装测试实例；旧 26.12.16 已移除）。
- 未装 HiOre 的路径无法在本测试实例直接复测（MFS 26.6.0 硬依赖 HiOre，Fabric 会先拦 MFS 缺依赖）；
  代码用 `SearchlightUi.available()` 守卫，未装时不加载 `HiOreModSwitcher`，与既有可选依赖策略一致。
- 未推送、未发 Release（按当前约定，推送/Release 需明确指示）。
