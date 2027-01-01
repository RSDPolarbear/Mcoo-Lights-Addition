# 光束灯控制面板（单灯，Vue AOT / HiOre 2.0）

> 本文是 `client/` 单灯面板的当前契约：入口、UI 结构、动作协议、共享值和复用方式。
> 对外名是**光束灯**（26.31.0 / D64）；代码、标签与文件名里的 `Searchlight` / `search`
> 是内部类型名，不随显示名改。
> 当前 UI 从 **26.12.32** 起是 `src/main/vue/SearchlightPanel.vue` 经 HiOre 2.0 Vue AOT
> 生成的 512×288 卡片面板；**27.1.1** 起改为侧栏 + 双卡布局与 HD 字体，**27.1.3** 起为深海军蓝底板 /
> 淡黄色强调主题，**27.1.2** 起俯仰改为步进器 + 10 tick 防抖，**27.1.5** 起显示值由 Host 实时驱动并每半秒回读。
> **27.1.8** 起切屏改走 `Gui.setScreen`（`ScreenSwitch.show`），不再用会强制 `renderFrame(false)`
> 的 `Minecraft.setScreenAndShow`，消除透明面板首帧黑背景；27.1.6/27.1.7 的模糊屏蔽已撤销。
> 旧 320×180 / 480×156 低层 `OreBox` 面板已删除。通用接入规则见
> `HIORE-UI-CONTRACT.md`。

## 1. 依赖与版本门控

| 项 | 说明 |
| :--- | :--- |
| HiOre | 可选 UI 前置，**2.0 ≥ 26.74.100**；`fabric.mod.json` 的 `suggests.hiore` 声明。面板需要 HiOre 2.0 的 Vue AOT / `HiOreScreen` API |
| 构建 | `compileOnly` 引 `client/libs/hiore2.0-26.74.100+26.2.jar`；`dev.hiore.vue` 插件在构建期把 `.vue` 编成 Java；两者都不进发布 jar |
| 没装 HiOre | 面板入口跳过，右键走数据包原生交互；L 面板同样跳过；渲染/Mixin/复制器照常 |
| 装了旧版 | 客户端启动阶段 `SearchlightUi.checkRequirementOrCrash()` 抛错并提示更新（低于 26.74.100） |
| class 版本 | HiOre 2.0 是 Java 25（class 69），本模组编译到 21（Mixin 上限），屏幕类只能反射实例化 |

## 2. 打开流程

1. `SearchlightPanelMixin` 注入 `MultiPlayerGameMode.interact` 的 HEAD（客户端右键实体）。
2. 放行：**潜行**（数据包回收）、非光束灯交互箱、同格没有可识别的光束灯灯罩、没装 HiOre。
3. 否则 `SearchlightUi.open(boxEntityId)` → 反射 `SearchlightPanelScreen(Screen parent, int id)`
   → `Minecraft.setScreenAndShow`，并 `InteractionResult.SUCCESS` 取消这次交互包。

**交互箱识别**：客户端拿不到实体 Tag，用同步的碰撞盒尺寸 + **同格灯罩**判断——
旧 1.0× 底座 `0.5×0.25`、小 0.5× 底座 `0.25×0.125`、大 1.3× 底座 `0.65×0.325`；
老灯另保留 `0.5×0.5`（灯头转向箱）和 `0.375×0.25`（后盖俯仰箱）。尺寸之外必须同格有
`SearchlightCone.extract` 可识别的灯罩（黄混凝土 / 白染色玻璃 / 白混凝土 / 26 号激光灯石英灯孔），
普通机场灯或 PAPI 的通用 `0.5×0.5` 箱不会弹面板（D72）。

小/大单灯面板标题由底座箱尺寸选择，激光灯由同格灯罩识别；`SearchlightUi.panelTitle` 返回
「光束灯控制」「小光束灯控制」「大光束灯控制」「激光灯控制」。

**状态归属**：面板读的是"点中的箱子**同方块角**的灯罩"（`blockPosition()` 相等，优先最近），
不能只按包围盒半径找——相邻灯只隔 1~2 格，否则状态会串台。

## 3. 页面内容

- 根节点 `<hub theme="soft">`，固定 **512×288**；Java 侧把
  `page.scene().withFit(FitPolicy.NONE, Space.NONE)` 与 `LightsPanelTheme.THEME` 传给 `HiOreScreen`。
- 左侧栏（128 宽）：`Mcoo` / `LIGHTS CLIENT` / 版本号品牌区、「控制」分组下的当前页
  「灯具控制」（`secondary` 深绿）以及底部「模组中心」（ghost）。
- 主区页头：固定页标题「灯具控制」+ 以 `SearchlightUi.panelTitle` 开头的副标题
  （如「大光束灯控制 · 调整姿态、光束与共享参数。」），右侧「完成」（`primary`）。
  「模组中心」打开 `HiOreModHubScreen.open(currentScreen)`；「完成」/ Esc 关闭到 parent，
  关闭前 flush 待发防抖命令。
- 面板显示期间启用 HarmonyOS Sans（HD），关闭/移除时恢复原字体快照。
- 两张 `variant="toolbar"` 卡片：
- **灯体控制**：电源开关、俯仰步进器（`−` / 当前角度 / `+`）、水平转向（左转/右转 22.5°）。
  - **光束参数**：张角下拉、射程滑条、亮度滑条；激光灯没有张角下拉，显示
    「固定细平行光束，无张角。」。底部提示在激光灯下不再提「张角」。
- 控件不使用旧的分段按钮；俯仰是步进器，张角仍是下拉框，射程/亮度是无极滑条。卡片内边距为 `xs`，
  行控件右侧保留 `var(--space-sm)`；射程/亮度各占一组「标题 + 当前值 + 滑条」。
- 页面源码为 `SearchlightPanel.vue`，Java 宿主为 `SearchlightPanelScreen`，
  宿主通过生成的 `SearchlightPanelAotScene.Host` 接收回调：
  `powerState` / `setPower` / `rotateCcw` / `rotateCw` / `nudgePitch` / `pitchText` /
  `coneState` / `setCone` / `rangeValue` / `rangeText` / `setRange` /
  `brightnessValue` / `brightnessText` / `setBrightness` / `openModHub` / `close`。
- 射程/亮度显示文字由宿主返回（`100 格` / `100%`），模板不做 `Math` 换算。
- 页面构造参数 = Vue `defineProps` 字段顺序（含 Host 最后一个）：灯型标题、初始电源、
  俯仰列表/选中项、张角列表/选中项、是否有张角、初始射程/亮度（均为 `Float`）、
  模组版本字符串 `modVersion`（侧栏品牌行使用）。
- 俯仰步进器走 Host 的 `nudgePitch(direction)` / `pitchText()`：按 `SearchlightModel`
  的 7/13 档夹取；两侧按钮 id 为 `lamp-pitch-down` / `lamp-pitch-up`。中间的 `pitch-value` 是
  Java slot：`SearchlightPanelScreen` 放入 `OreLabel(..., TextAlign.CENTER)`，在 `nudgePitch` 改变档位时
  `setText` 刷新（`OreButton.setText` 不标脏，不能用来做动态数值）；Vue fallback label 同样读取 Host。
  `nudgePitch` 同档位直接忽略，连续改动走 10 tick 防抖，关闭时 `flush()` 立即发出最终档位。
- `init()` 后与每个 `tick()` 调用 `page.sync(host().scene().tree())`。
- 从模组中心返回重挂载时，`init()` 通过侧栏按钮切换两次内部 `refreshPulse` 条件并再次
  `syncPage()`，强制 AOT 重建所有 `v-if` 控件（否则张角/固定平行光等条件分支会消失）。
- 打开时读同格灯罩和共享总线：型号按 `SearchlightModel.fromLens`，初始俯仰按当前角度取最近档，
  张角按共享值取最近档，射程/亮度按共享值读取（缺省 100 格 / 45° / 100%）。
- 激光灯按大灯 13 档俯仰处理，标题「激光灯控制」。
- 打开期间每次 `tick()` 先走防抖/宽限计时，每 10 tick（约 0.5 秒）回读灯罩与共享总线：
  - 电源：`powerSettleTicks == 0` 时读灯罩亮度；外部改动直接 `OreToggle.setOn` 回填开关；
  - 俯仰：`!tiltDirty && tiltSettleTicks == 0` 时按灯罩方向取最近档，变化则刷新 Java slot 数值；
  - 张角/射程/亮度：仅当 `beamDirty/lightDirty` 均为 false 且两组 settle 都为 0 时调用一次
    `BeamConfigStore.refreshAt`，再把共享值写回 Host 字段。Vue 的 `rangeValue` / `coneState` /
    `brightnessValue` 及三个文本 getter 在 `page.sync()` 时重新读取，生成物自动更新滑条、下拉与标签；
  - 本地 `setPower` / `nudgePitch` / 光束 / 亮度改动分别标 dirty；防抖 `flush` 后各自再设 10 tick
    settle 宽限。编辑中或等待服务器回声时不回读对应通道，避免旧共享值抢回拖动中的滑条。

| 控件 | 行为 / 发送 |
| :--- | :--- |
| 电源开关 | `/trigger airport.ui set 1` |
| 俯仰步进器 | 旧/小 7 档（−45°..+45° 每 15°，动作 10..16）；大灯/激光灯 13 档（−90°..+90° 每 15°，动作 17..29）；10 tick 防抖，边界夹取 |
| 左转 / 右转 | `/trigger airport.ui set 3` / `set 2`（±22.5°） |
| 张角下拉（仅光束灯） | 15°/30°/45°/60°，与射程合并为 `airport.fov` → `airport.range`，10 tick 防抖 |
| 射程滑条 | 10..200 格；与张角共用光束防抖；本机乐观写共享配置 |
| 亮度滑条 | 10..150%；独立 `airport.beamlight` 通道和独立防抖 |
| 模组中心 | 打开 HiOre 内置模组中心 |
| 完成 / Esc | 关闭面板并 flush 未发送的值 |

**为什么不用旧低层布局**：26.12.32 起页面是网页式 Vue 组件；27.1.1 起由
`LightsPanelTheme`（SOFT 派生）统一渲染深海军蓝底板、淡黄开关/滑条与主按钮、暖暗金次要按钮与 HD 字体。
旧的 `SceneModel` + `OreBox`/`OreSegmentedControl` 布局和旧 `PanelTheme` 已删除，不要再恢复。

## 4. 共享值协议（D61 / D63）

射程、张角、亮度**不存客户端文件**，全服权威值写在与灯同格的 0 尺寸交互箱 `CustomName`：

- `mcoo_beam <射程> <张角>`（`airport_search_bus`）：
  - 面板改动先 `SearchlightCone.setConfig` 乐观写本机光柱，防抖 **10 tick** 后发
    `airport.fov` → `airport.range`（顺序固定，见 `SearchlightCommands.beam`）；
  - 面板打开时 `BeamConfigStore.refreshAt` 读一次同格总线；缺省 100 格 / 45°；
  - 数据包回收时连带删总线。
- `mcoo_beam_light <百分比>`（`airport_search_bus_light`）：
  - 独立的第二条总线，默认 100%；改值走 `airport.beamlight`，与光束防抖互不影响；
  - 亮度只影响渲染 alpha，不参与遮挡。
- `SearchlightCommands.beam` 的 fov/range、`brightness` 的独立通道以及 10 tick 防抖逻辑
  从旧面板原样保留；旧的局部 `config/mcoo_lights_beam.txt` 不再读写。

详细总线机制、为什么不用底座箱、宏/组件坑见 `SEARCHLIGHT-BEAM.md` §2.1 与
`../../docs/evidence/2026-12-11-searchlight-beam-sync.md`。

## 5. 动作协议（数据包侧）

- 计分板 `airport.ui`（trigger），由 `load.mcfunction` 创建，`tick.mcfunction` 每 tick
  `scoreboard players enable @a airport.ui` 并轮询 `@a[scores={airport.ui=1..}]`。
- `ui_apply.mcfunction` 按分数分发到电源/转向/俯仰函数；俯仰旧/小 `10..16`，大灯
  `17..29`。动作函数取**玩家 4.5 格内最近的光束灯交互箱**。
- 张角/射程/亮度各走独立 trigger：`airport.fov`、`airport.range`（只按 `range=10..` 轮询，
  所以 fov 必须先发）、`airport.beamlight`（只按 `airport.beamlight=10..` 轮询）。
- 发布/处理后分数清零；没找到灯箱也会清零。
- 改宏函数时每一行必须带 `$(变量)`；`CustomName` 必须写文本组件 `{text:"..."}`，
  不能写字符串 `'{"text":...}'`（会被当字面文本）。

## 6. 客户端共享规则（26.12.31，issue #1）

- `SearchlightModel` 是俯仰规格的唯一来源：
  - `LEGACY` / `SMALL`：7 档，动作 10..16；
  - `LARGE` / `LASER`：13 档，动作 17..29；
  - `LASER.hasCone = false`。
  面板下拉、读回、复制器的档位量化/夹取共用这张表。
- `SearchlightCommands` 是发送文本的唯一来源：`tilt(model, degrees)`、
  `beam(angle, range)`（固定 fov→range）、`brightness(percent)`。面板决定何时发、是否防抖。
- 数据包仍然是 `/trigger` 协议的事实源；本次 UI 重塑没有改 `ui_apply`、动作号、共享总线、
  复制器或渲染。

## 7. 红石灯联动（数据包 26.28.0，D60）

附着方块（地面灯下方 / 吊装灯上方）必须是**红石灯**；客户端面板不参与判断：

- 红石灯亮 → 光束灯强制开；面板「电源」和右键都不会改开关；
- 红石灯亮→灭 → 强制关一次；之后恢复手动模式，面板可以正常开关；
- 附着方块不是红石灯 → 完全按手动逻辑；
- 红石只锁**开关**；转向/俯仰/张角/射程仍可用。

**已知副作用**：红石灯亮时右键仍会弹出面板，点「电源」会发 trigger 但服务端拒绝；
27.1.5 起面板会先乐观显示点击值，宽限期后回读灯罩实际亮度并自动恢复为开。用户已接受该副作用。

## 8. 给别的灯复用

1. 新建自己的 Vue SFC（根 `<hub theme="soft">`、固定 512×288、侧栏 + 卡片布局，并复用
   `LightsPanelTheme.THEME` 与 HD 字体生命周期）；
2. 新建 `XxxPanelScreen extends HiOreScreen`，实现生成的 `Host` 接口，构造时传 parent；
   在 `init`/`tick` 调 `page.sync(host().scene().tree())`，关闭时 flush + 必要时 `unmount`；
3. 在新的 `XxxUi` 里做可用性/版本判断和反射入口；mixin 只负责识别交互目标；
4. 数据包侧新增 trigger 计分板和 `xxx_apply` 分发；
5. 如果额外接入 HiOre 模组中心，同时注册 `HiOreModCatalog.registerLauncher`；卡片描述来自
   `fabric.mod.json`，要验证两行能完整显示。
