# AGENTS.md — Mcoo-Lights-Addition 客户端模组（`client/`）开发约束

> 本目录是 `E:\Harness\Mcoo-Lights-Addition`（灯光数据包）仓库里的**客户端模组子项目**；
> 仓库根 `AGENTS.md` 的通用约束仍然适用，本文件只写客户端部分。
> 单一事实源：功能与契约见 `README.md` 与 `docs/*.md`（UI 接入与 AOT 坑见 `docs/HIORE-UI-CONTRACT.md`）；**客户端版本号 = `client/VERSION`**（独立于数据包，构建时自动读取）。

---

## 1. 定位与技术基线

**定位**：Minecraft Java **26.2 / Fabric** 的**纯客户端**模组，为同一仓库的数据包提供"每个玩家各自正确"的渲染增强。
数据包负责全部可玩内容；本模组只做**客户端渲染覆盖**，服务端不安装、不改协议。

| 项 | 值 |
|---|---|
| 目标游戏版本 | 26.2 |
| Fabric Loader | 0.19.3（`fabric.mod.json` 声明 ≥ 0.19.2） |
| Fabric Loom | 1.19.4 |
| Java | 25（toolchain 锁定） |
| Mappings | 无（26.x 不再混淆） |
| mod id | `mcoo_lights` |
| 包名 | `dev.mcoo.lights` |
| 环境 | `client` |
| 客户端 UI 前置 | HiOre 2.0 `>=26.74.100`（可选；Vue 3 AOT 场景 + SOFT 派生定制主题） |

## 2. 构建与验证

环境（与 Mcoo-Flight-Simulator 相同）：

- JDK 25：`C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon`
- Gradle 9.9.1：`E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat`
- Node.js 24+（仅构建期，HiOre Vue AOT 需要）

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
```

产物：`client\build\libs\mcoo-lights-client-<VERSION>+mc26.2.jar`（`<VERSION>` 来自 `client/VERSION`，独立于数据包 `VERSION`）。

构建前置（不进仓库；`client/.gitignore` 已忽略 `libs/` 与 `.gradle/`）：

- `client/libs/hiore2.0-26.74.100+26.2.jar`：HiOre 2.0 的 `compileOnly` API；
- `client/libs/hiore-maven/`：HiOre 2.0 的 `dev.hiore.vue` Gradle 插件本地 Maven 仓库，由 `settings.gradle` 引用；
- `client/.gradle/hiore-vue/node_modules`：Vue 工具缓存；缺失时先运行 `gradle hioreInstallVueTools`（需要网络与 Node.js 24+）。

`build` 会自动执行 `hioreCompileVue` / `hioreValidateVue`。发布 jar 内不得出现 HiOre 类、`.vue`、`.cjs`、
`node_modules` 或 JS 引擎。可用 `-Phiore_jar=<path>` 覆盖 compileOnly jar（插件仓库仍从 `client/libs/hiore-maven` 解析）。

**完成标准**：构建通过 + 客户端能启动且无 Mixin 报错 + 日志出现 `Mcoo Lights Client 已加载`。
只编译通过不算完成。

## 3. 铁律

### 铁律一：纯客户端，服务端零改动

- `fabric.mod.json` 必须保持 `"environment": "client"`。
- 不注册任何 registry 内容，不发自定义网络包，不要求服务端安装。
- 没装本模组的玩家必须能正常游玩（数据包自己的兜底逻辑照常）。

### 铁律二：只读客户端拿得到的数据

- 可以读：`block_state`、`transformation`（scale/translation/left_rotation）、`brightness`、`view_range`、
  实体位置/朝向/类型、**实体 `CustomName`**（26.12.18 起：探照灯张角/射程的共享总线就是写在
  与灯同格的 0 尺寸 `interaction` 的 `CustomName` 上；它是原版本来就同步的实体元数据，
  且 0 尺寸没有碰撞盒 → 原版不渲染、Jade 指不到）。
- **不能读**：实体 `Tags`、任意自定义 NBT 字段、计分板、storage（都不同步到客户端）。
- 也不要指望服务端"发文件/发自定义包"：纯客户端模组收不到，原版数据包也发不出来；
  跨玩家同步只能借上面这些**已经同步**的字段。
- 识别条件必须能用"方块 + scale"这类稳定特征表达，且与数据包契约文档一致。

### 铁律三：契约变更两边同步

- 数据包侧改灯头几何 / 识别 `block_state` / `scale` / 阈值 → 本项目必须同步改，并升 `client/VERSION`。
- 判定必须走**每帧** `Display.BlockDisplay#blockRenderState()` 路径；不要退回 `getBlockState()`
  （那只在同步数据变化时调用，多人各自视角会失效）。
- 不要为了让功能变简单去要求服务端改协议或加字段。

### 铁律四：不与 MFS 同装

- MFS 目前仍带同名 PAPI 覆盖；两个模组同时装会重复改写同一方法。
- MFS 移除该功能由 MFS 项目负责；**本项目不得修改 MFS 任何文件**。

### 铁律五：版本号

当前版本 `27.1.8+mc26.2`（日期制 `YY.M.D`：26.12.9 = 2026-12-09 客户端首版，26.12.10 = HiOre 版本硬性检查，
26.12.11 = 探照灯光柱方块遮挡，26.12.12 = 玻璃透光 + 染色玻璃染色，26.12.13 = L 键客户端渲染面板，
26.12.14 = 光束精度六档 + 默认射程 100 / 上限 200，26.12.15 = 单灯面板俯仰/张角改分段按钮，
26.12.16 = 选中条改淡黄 + 单灯面板张角/射程对调，26.12.17 = 接入 HiOre 跨模组切换（左上角汉堡 +
`mcoo_lights:panel` 注册）+ 设置/关于页签（齿轮/info 图标，关于页无完成按钮），单灯交互面板不动，
**26.12.18 = 探照灯张角/射程改服务端共享**（读 0 尺寸交互箱 `CustomName` 总线；删除本地
`config/mcoo_lights_beam.txt` 读写与残留清理；面板改值走 trigger + 10 tick 防抖），
**26.12.19 = 单灯面板删掉张角/射程注释行**（八行 320×184 → 六行 320×156，无死代码），
**26.12.20 = 光束亮度全服共享**（第二条 0 尺寸总线 `mcoo_beam_light`；面板第七行「亮度」无极滑条
10–150%；`apexAlpha × 亮度/100`），
**26.12.21 = 25 号改名「光束灯」**（仅 UI 文案：单灯面板标题、L 面板分节/开关、HiOre 提示；
数据包 26.31.0 同时把纸名改成「光束灯」，旧纸名不再转换），
**26.12.22 = 「灯光参数复制器」**（紫水晶碎片铁砧改名；潜行 + 左键复制整灯参数、普通左键覆盖粘贴；
数据包 26.32.0 新增 `airport.dir` 绝对朝向 + `airport.power` 绝对电源 trigger，D65），
**26.12.24 = 光束灯三尺寸**（数据包 26.35.0：旧「光束灯」1.0× / 「小光束灯」0.5× / 「大光束灯」1.3×；
客户端按灯罩 scale 识别三档、锥面灯内顶点后缩量 `0.5×模型缩放`；三种底座箱尺寸都能开面板，
小/大单灯面板标题按箱尺寸显示，D69），
**26.12.25 = 大光束灯移动头**（数据包 26.36.0，D70：白染色玻璃灯罩（兼容白混凝土）识别、面板俯仰按底座箱尺寸在
-90..+90° 每 30° / -45..+45° 每 15° 间切换，复制器按尺寸量化/夹取俯仰角），
**26.12.26 = 大灯 13 档俯仰**（数据包 26.37.0，D71：大灯面板 13 段 480×180、动作 17..29；旧/小仍 7 段 320×180、
动作 10..16；复制器按尺寸选 13/7 档）。
**26.12.27 = 单灯面板只对光束灯家族打开**（D72：`SearchlightUi.isSearchlightBox` 尺寸匹配后要求同格有
`SearchlightCone.extract` 可识别灯罩，普通灯/PAPI 的 0.5×0.5 通用箱不再误弹面板；老灯的 0.5×0.5/0.375×0.25
额外箱保留）。数据包 26.38.0 的大光束灯 17 件分层配色只是外观改动，灯罩 scale/位置不变，客户端 26.12.27 不需要升级。
**26.12.28 = 26 号激光灯细光束初版**（D74：数据包 26.39.0，已被 26.40.0 的定稿替代），
**26.12.29 = 26 号激光灯改大光束灯移动头**（D74：数据包 26.40.0；`SearchlightCone` 识别
`quartz_block` + 大灯灯罩 scale `[0.40625,0.40625,0.08125]`，画 1/16 格宽、无张角的白色平行方柱；
遮挡用 `BeamOcclusion` 单条轴向射线；面板隐藏张角行（6 行/480×156）；与大光束灯共用模型/姿态/总线/复制器；
L 面板「光束灯」开关同时控制激光光束），
**26.12.30 = 26 号激光灯独立外观**（D75：数据包 26.41.0；激光灯改为 13 件扁灯箱/细灯弓/小石英灯孔，
`SearchlightCone` 识别 `quartz_block` + scale `[0.125,0.125,0.0625]`，`modelScale` 固定 1.3 供 13 档面板/复制器；
数据包 26.42.0（D76）进一步把底座简化为黑色单底板、灯弓降矮变细，共 10 件；数据包 26.43.0（D77）把灯弓材质改为灰色混凝土；数据包 26.44.0（D78）把灯弓厚度恢复、宽度收窄；数据包 26.45.0（D79）加长灯箱、灯孔内嵌、灯弓前后宽 4px（13 件）；数据包 26.46.0（D80）把转轴盖改成黑色；客户端无需再升级）。
**26.12.31 = issue #1 客户端规则整理**（俯仰档位表/动作号收拢到 `SearchlightModel`，`/trigger` 命令生成收拢到
`SearchlightCommands`；面板与复制器共用，数据包、协议、存档、渲染与交互策略不变；已发布纯客户端 `v26.12.31`）。
**26.12.32 = HiOre 2.0 Vue AOT UI**（`ClientRenderPanel.vue` / `SearchlightPanel.vue` 编成 Modern 512×288 卡片界面；
接入 `HiOreModCatalog.registerLauncher`，模组中心卡片可以点击打开 L 面板，`fabric.mod.json` 中文简介控制在两行内；
`PanelIcons` / `PanelTheme` 与旧低层 widget 面板删除；单灯协议、10 tick 防抖、渲染、复制器与数据包不变；
HiOre 最低版本升到 26.74.100，仍是可选 UI 前置；当时本地构建，后随 27.1.4 发布）。
**27.1.1 = UI 视觉重塑**（L / 单灯面板改为深海军蓝 + 信号绿的 SOFT 派生主题 `LightsPanelTheme`，左右侧栏 +
主区卡片布局，启用 HiOre HD 字体并在关闭/移除时恢复；两面板接入模组中心返回后的 AOT 条件组重入修复，
L 面板保留当前页签，单灯面板固定页标题「灯具控制」+ 灯型副标题；控制/协议/10 tick 防抖/渲染/复制器与数据包不变）。
**27.1.2 = 单灯俯仰步进器 + 防抖**（短下拉在固定 512×288 画布会截断 13 档末尾，单灯俯仰改为 `− / 当前角度 / +`
步进器；Host 新增 `stepPitch` / `pitchLabel`，按型号 7/13 档夹取；俯仰命令加入 10 tick 防抖并在关闭时 flush，
连续快速点击只发送最终角度）。
**27.1.3 = 淡黄色主题与俯仰数值居中**（`LightsPanelTheme` 背景 / 卡片深海军蓝保持不变，强调色、选中态、
开关、滑条、焦点与主按钮改淡黄色；单灯俯仰数值改为 Java slot 的 `OreLabel`（`TextAlign.CENTER`）居中显示，
`setPitch` 时刷新；`OreButton.setText` 不标脏的问题已实证并避开）。
**27.1.4 = 模组 logo 与 HiOre 菜单图标**（新增用户提供的 `05 Mcoo Lights Client.svg` 原始文件与 128×128 PNG，
`fabric.mod.json` 设置标准 `icon`；`HiOreModSwitcher` 的切换菜单入口改用
`textureIconId = mcoo_lights:textures/gui/icon.png`，替代 `OreIcons.MENU` 三条杠）。
**27.1.5 = 单灯面板实时刷新**（Vue 显示值改从 Host getter 读取；打开期间每 10 tick 回读灯罩亮度/俯仰与两条共享总线，
外部改动自动回显；本地拖动/待发送字段用 dirty + 10 tick settle 宽限保护，避免旧值抢回；协议不变，
已随数据包 `v26.46.1` 作为可选客户端附件发布）。
**27.1.6 = 光影下跳过菜单背景模糊**（Iris 开光影时，26.2 的 `blurBeforeThisStratum` 偶尔把面板背后整片背景
渲染成黑色一帧；L 面板与单灯面板的 `blurBackground()` 改为 `!IrisCompat.shadersActive()`，没开光影仍保留原模糊；
面板内容、协议、数据包与渲染不变；已发布纯客户端 Release `v27.1.6`；**27.1.8 已撤销该模糊屏蔽**）。
**27.1.7 = 光影下模组界面黑帧兜底**（`GameRendererBlurMixin` 在 Iris shaderpack 激活且当前为非原版
模组界面时取消 `GameRenderer.processBlurEffect()`；覆盖 HiOre 模组中心、其它 HiOre 面板、Clair de Mcoo
面板与模组配置界面；原版界面/没开光影保持原样；数据包与协议不变；**27.1.8 已删除该 mixin 并撤销**）。
**27.1.8 = 切屏强制帧根因修复**（26.2 的 `Minecraft.setScreenAndShow(screen)` 在 `Gui.setScreen` 后强制
`renderFrame(false)`，该帧跳过世界提取，透明模组面板会闪一帧黑背景，开关 Iris 都会发生，不是模糊问题
（Alioth MFS #1315 / Clair #1266 / HiOre #1336）。新增 `ui/ScreenSwitch.show` 只调 `Gui.setScreen`；
L 面板与单灯面板入口、关闭回调共 4 处 `setScreenAndShow` 全部替换，自有代码不再调用它。撤销 27.1.6
`blurBackground()` 与 27.1.7 `GameRendererBlurMixin`，恢复 HiOre 默认模糊背景。隔离测试开关光影各两组
共 4169 帧 0 暗帧；已发布纯客户端 Release `v27.1.8`）。
**版本事实源：`client/VERSION`**（`build.gradle` 直接读取，不在 `gradle.properties` 里再写一份）；
客户端版本**独立于数据包**，不再跟随仓库根 `VERSION`；以后改客户端递增这里。

### 铁律六：许可

- 本模组 **GPL-3.0-only**（`client/LICENSE`，Copyright (C) 2026 McooServers）。
- PAPI 规则代码来源为 MIT（见 `NOTICE.md`）；MIT 与 GPL-3.0 兼容，必须保留来源声明。

## 4. 目录

```text
src/main/java/dev/mcoo/lights/
  McooLightsClient.java            入口点、MOD_ID、日志；init 里登记探照灯自建管线
  client/SearchlightCone.java      光束灯客户端锥形光束 + 26 号激光灯平行光束（3 层锥面 / 剔除盒扩展 / 自建 position_color 管线 + entityTranslucent 回退）；每灯配置的读取入口；光束精度段数（16..128，默认 32）的运行时读取点；灯罩识别 = 黄混凝土 1.0/0.5× 或白染色玻璃（兼容白混凝土）1.3×（D70）+ 激光灯 quartz_block 0.125²×0.0625（D75–D80，独立 13 件外观；`emitLaser` 画 0.0625 格宽白色平行方柱、无张角；modelScale 固定 1.3）
  client/BeamConfigStore.java      探照灯每灯射程/张角/亮度：**读服务端两条共享总线**（0 尺寸交互箱 `CustomName`：`mcoo_beam <射程> <张角>` + `mcoo_beam_light <百分比>`，每 20 tick 扫玩家 208 格并**按方块坐标合并**，射程 10..200 / 张角 5..80 / 亮度 10..150，默认 100 格 / 45° / 100%）+ 内存缓存；面板打开 `refreshAt` 即时读、改值 `setLocal` 乐观写
  client/BeamOcclusion.java        探照灯**光柱方块遮挡 + 玻璃透光/染色**：每 4 tick 对 208 格内每盏灯沿锥面 N 个方向（光束精度，默认 32）做 CPU 射线（ClientLevel.clip，COLLIDER）；玻璃/玻璃板（排除遮光玻璃）穿过并记染色，缓存 pos→Sector[N]（长度 + 玻璃交界面 + 每段颜色），只算已加载区块
  client/SearchlightModel.java     光束灯型号规格：俯仰档位表（角度 + airport.ui 动作号，7/13 档）+ 是否有张角；面板按钮/读回、复制器量化共用（26.12.31）
  client/SearchlightCommands.java  面板/复制器共用 trigger 生成：tilt 按型号表取档、beam 固定先 fov 后 range、brightness 独立通道（26.12.31）
  client/SearchlightCopyTool.java  「灯光参数复制器」（D65）：紫水晶碎片 + 铁砧改名识别；潜行左键复制整灯六参数、普通左键覆盖粘贴；内存剪贴板（俯仰存角度，粘贴按目标尺寸量化/夹取）、按字段差异发 `/trigger`、动作条反馈；按住左键去抖；26 号激光灯按大灯 1.3× 13 档处理（张角字段对激光灯无视觉效果）
  client/IrisCompat.java           Iris 光影兼容：反射 Iris API v0（isShaderPackInUse / isRenderingShadowPass），光影下切原版自发光管线、跳过阴影 pass
  client/RenderSettings.java       客户端渲染设置（L 键面板）：PAPI灯 / 探照灯 / 光束精度六档，存 config/mcoo_lights_render.txt；关 = 未启用模组效果
  client/McooLightsKeys.java       原版 KeyMapping：自定义分类 Mcoo Lights + 默认 L 的「打开客户端渲染面板」（不依赖 Fabric API）
  ui/SearchlightUi.java            面板入口：HiOre 是否可用（最低 26.74.100）、交互箱尺寸识别（含大灯/激光灯 0.65×0.325 判定）+ 同格光束灯/激光灯灯罩校验（D72，排除普通灯 0.5×0.5 通用箱）、标题（含「小/大光束灯」「激光灯」）、反射打开屏幕并传 parent，经 `ScreenSwitch.show` 切屏
  ui/ScreenSwitch.java             切屏统一入口：只调 `Gui.setScreen`，替代会强制 `renderFrame(false)` 的 `Minecraft.setScreenAndShow`（27.1.8）
  ui/LightsPanelTheme.java         两面板共用的深海军蓝 / 淡黄色主题：从 OreTokens.SOFT 派生，背景与卡片色不变，覆盖强调色、选中态、按钮、开关、滑条、焦点环与紧凑字号度量（27.1.3）
  ui/SearchlightPanelScreen.java   Vue AOT 单灯面板宿主：`SearchlightPanel.vue` → 自定义 SOFT 512×288 + FitPolicy.NONE；页标题固定「灯具控制」、副标题显示灯型；Host 回调发电源/转向/俯仰（`airport.ui`）、张角+射程（先 fov 后 range）、亮度（`airport.beamlight`）；俯仰由 `nudgePitch`/`pitchText` 按型号 7/13 档步进并 10 tick 防抖；张角/射程/亮度 10 tick 防抖、全服共享、本地乐观更新；打开期间每 10 tick 回读灯罩/共享总线，Host getter 驱动 Vue 实时绑定；三型号共用，激光灯把张角控件替换成固定平行光束提示；保留 HiOre 默认模糊背景
  ui/ClientRenderPanelUi.java      L 键面板入口：HiOre 可用性 + 反射实例化（传当前 parent），经 `ScreenSwitch.show` 切屏；返回 boolean 给按键层决定是否放行
  ui/ClientRenderPanelScreen.java  客户端渲染面板宿主：`ClientRenderPanel.vue` → 自定义 SOFT 512×288 + FitPolicy.NONE；侧栏与主区、渲染/关于两页、PAPI/光束灯开关与光束精度六档；设置写 RenderSettings；拥有 parent 返回链；保留 HiOre 默认模糊背景
  ui/HiOreModSwitcher.java         注册 HiOreScreenRegistry（跨模组切换）与 HiOreModCatalog.registerLauncher（模组中心卡片打开 L 面板），available = SearchlightUi::available；没装 HiOre 跳过
  mixin/PapiDisplayMixin.java      PAPI 每帧着色覆盖（RenderSettings.papi 关时直接不介入）
  mixin/PapiBlockDisplayAccessor.java  读取相邻灯头缓存状态（防递归）
  mixin/DisplayEntityRenderStateMixin.java  给展示实体渲染状态挂光束参数
  mixin/DisplayRendererExtractMixin.java    提取灯罩 → BeamState
  mixin/DisplaySubmitMixin.java             DisplayRenderer#submit → 提交锥形光束（RenderSettings.searchlight 关时不画）
  mixin/DisplayCullingMixin.java            扩大灯罩剔除盒（世界坐标；关探照灯时不扩）
  mixin/RenderTypeInvoker.java              @Invoker 打开包私有 RenderType.create
  mixin/RenderPipelinesInvoker.java         @Invoker 打开包私有 RenderPipelines.register（管线必须登记才有 program）
  mixin/OptionsMixin.java                   Options.load() HEAD 把本模组 KeyMapping 并进 keyMappings（可改键/存档，不依赖 Fabric API）
  mixin/KeyboardHandlerMixin.java           KeyboardHandler.keyPress HEAD 拦截 L：面板打开成功才 cancel（避开与「进度」同键）
  mixin/SearchlightPanelMixin.java          MultiPlayerGameMode.interact → 右键光束灯开面板（三尺寸 + 同格灯罩校验；潜行放行）
  mixin/SearchlightCopyMixin.java           MultiPlayerGameMode.attack → 「灯光参数复制器」潜行复制 / 普通左键粘贴；命中灯则取消攻击包，按住去抖
  mixin/MinecraftTickMixin.java             Minecraft#tick TAIL → BeamConfigStore.tick + BeamOcclusion.tick + SearchlightCopyTool.tick（不依赖 Fabric API 的 tick 钩子）
src/main/vue/
  ClientRenderPanel.vue           L 面板 SFC：自定义 SOFT 512×288，深海军蓝侧栏 + 主区，渲染/关于两页 + 模组中心入口
  SearchlightPanel.vue            单灯 SFC：自定义 SOFT 512×288，侧栏 + 灯体控制/光束参数两卡；俯仰 `− / 当前角度 / +` 步进器；显示值用 `computed(() => props.host.xxx())` 实时读取 Host，不在本地缓存初始状态；三型号共用，激光隐藏张角控件
src/main/resources/
  fabric.mod.json
  mcoo_lights.mixins.json
  assets/mcoo_lights/icon.png       128×128 模组图标（fabric.mod.json icon，27.1.4）
  assets/mcoo_lights/icon.svg       用户提供的 Mcoo Lights Client 原始 SVG（27.1.4）
  assets/mcoo_lights/textures/gui/icon.png  HiOre 菜单行纹理图标（27.1.4）
  assets/mcoo_lights/lang/{en_us,zh_cn}.json   按键名/分类翻译
  assets/mcoo_lights/shaders/core/searchlight_beam.{vsh,fsh}   自建无雾 shader（等价原版 position_color）
docs/PAPI-OVERRIDE.md              PAPI 识别与判定契约（与数据包对齐）
docs/SEARCHLIGHT-BEAM.md           探照灯光束契约（识别字段 / 开关 / 方向 / 长度 / 管线）
docs/SEARCHLIGHT-COPY.md           「灯光参数复制器」契约（工具 / 手势 / 六字段 / trigger 协议 / 剪贴板 / 限制）
docs/SEARCHLIGHT-PANEL.md          单灯 Vue AOT 面板契约（入口 / Vue 源 / 控件 / 动作 id / trigger 协议 / 复用）
docs/CLIENT-SETTINGS-PANEL.md      L 键 Vue AOT 面板契约（按键 / 页面 / 开关+光束精度语义 / 持久化 / 模组中心入口）
docs/LASER-BEAM.md                 26 号激光灯客户端光束契约（识别 quartz_block + 小灯孔 scale / 1 像素白色平行光束 / 面板固定平行光提示 / 复用共享总线与复制器）
docs/HIORE-UI-CONTRACT.md          HiOre 2.0 Vue AOT 接入、固定场景、模组中心、AOT 限制与本项目已知坑
```

**可选 UI 前置 HiOre 2.0**（Java 25，LGPL-3.0-only）：`fabric.mod.json` 用
`suggests.hiore = ">=26.74.100"` 声明；`client/build.gradle` 用 `compileOnly` 引
`client/libs/hiore2.0-26.74.100+26.2.jar`（可用 `-Phiore_jar=<path>` 覆盖），构建期用
`dev.hiore.vue` 插件把 `src/main/vue/*.vue` AOT 成
`build/generated/sources/hioreVue/java/dev/mcoo/lights/ui/vue/*AotScene.java`。生成物和 HiOre 都不进发布 jar。

**基础行为不变**：

- **没装 HiOre**：`SearchlightUi` 跳过面板，右键走数据包原生交互；L 键面板打不开，按键放行给原版
  （L 仍是「进度」），模组其余功能照常。
- **装了但版本 < 26.74.100**：客户端启动时 `SearchlightUi.checkRequirementOrCrash()` 抛
  `IllegalStateException` 终止并提示更新（HiOre 2.0 的 Vue AOT/模组中心 API 是面板必需）。
- 屏幕类仍**只能反射实例化**（本模组编译到 class 65，HiOre 是 class 69）；UI 源码只在
  `ui/vue/*AotScene` 的公开 `Host` 接口与 `ui/*Screen` 里调用 HiOre 公开 API。

**Vue AOT 面板约定**：

- 根节点 `<hub theme="soft">`，Java 侧用 `LightsPanelTheme.THEME`（`OreTokens.SOFT` 派生深海军蓝 / 淡黄色）；
  场景固定 512×288，`page.scene().withFit(FitPolicy.NONE, Space.NONE)`（不随窗口放大）。
- 页面标题、页签、卡片、按钮、开关、下拉框、滑条全部由 Vue SFC 渲染；Java 只做状态读取、
  协议命令、`Host` 回调和 `page.sync(host().scene().tree())`。
- 模组中心卡片名称/简介来自 `fabric.mod.json` 顶层 `name` / `description`；简介上限两行，
  超长会省略。`HiOreModCatalog.registerLauncher` 必须注册，否则卡片点击无反应。
- 面板显示期间启用 HiOre HD 字体，关闭/移除时恢复快照；AOT 条件组在模组中心返回重挂载后需切页重建
  （L 面板切当前页签，单灯面板用侧栏按钮切换内部条件），细节见 `docs/HIORE-UI-CONTRACT.md` §7。
- AOT 语法、CSS token、公开组件、已知编译器坑见 `docs/HIORE-UI-CONTRACT.md`。不要在 Vue 模板里
  直接读 `props.x` 或恢复旧 `OreBox`/`OreTabs` 低层面板；`v-if` 只放在控件或根级节点上，
  不要放在嵌套的 `div`/`surface` 上（否则生成的 Java 缺 `lastVis` 字段）。
