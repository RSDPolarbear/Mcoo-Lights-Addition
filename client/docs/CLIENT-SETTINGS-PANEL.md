# 客户端渲染面板（L 键，Vue AOT / HiOre 2.0）

> 本文是 `client/` 中 L 键全局面板的当前契约：按键、页面、开关/精度语义、持久化、
> 模组中心接入与版本门控。它与右键单灯面板（`SEARCHLIGHT-PANEL.md`）是两个独立入口：
> 右键面板管点中的那一盏灯，本面板管**本机全局渲染设置**。
> 当前 UI 从 **26.12.32** 起由 `src/main/vue/ClientRenderPanel.vue` 经 HiOre 2.0 Vue AOT
> 生成；**27.1.1** 起改为侧栏 + 主区卡片布局与 HD 字体，**27.1.3** 起为深海军蓝底板 / 淡黄色强调主题。
> **27.1.8** 起切屏改走 `Gui.setScreen`（`ScreenSwitch.show`），不再用会强制 `renderFrame(false)`
> 的 `Minecraft.setScreenAndShow`，消除透明面板首帧黑背景；27.1.6/27.1.7 的模糊屏蔽已撤销。
> 旧 320×250 / 低层 `OreTabs` 页面和旧 `PanelIcons`/`PanelTheme` 已删除。通用接入规则见
> `HIORE-UI-CONTRACT.md`。
> 「光束灯 / 激光灯」开关是共用光束渲染器的总开关，同时隐藏 26 号激光灯平行光束。

## 1. 入口与按键

| 项 | 值 |
| :--- | :--- |
| 默认快捷键 | **L**（原版 `KeyMapping`，可改键） |
| 按键分类 | 自定义分类 `Mcoo Lights`（`key.category.mcoo_lights.client`） |
| 按键名 | `key.mcoo_lights.open_render_panel`（中/英 lang 都有） |
| 注册 | `McooLightsKeys`：客户端 init 时构造 `KeyMapping` + 注册分类；不依赖 Fabric API |
| 进按键列表 | `OptionsMixin` 注入 `Options.load()V` HEAD，把本模组 `KeyMapping` 追加进 `Options.keyMappings`（在逐项读取 `options.txt` 的 `key_*` 之前） |
| 触发 | `KeyboardHandlerMixin` 注入 `KeyboardHandler.keyPress(JILKeyEvent;)V` HEAD：仅 `action == GLFW_PRESS`、无界面、玩家存在、`KeyMapping.matches(event)` 时尝试打开；**成功打开才 cancel** |

**为什么不在 tick 里 `consumeClick()`**：`L` 同时是原版「进度（Advancements）」的默认键，
`Gui.handleKeybinds()` 会先在 tick 里消费 `keyAdvancements`、打开进度界面，
`setScreen` 触发的 `KeyMapping.releaseAll()` 又会清掉本模组的 clickCount —— 结果只会弹进度。
所以在按键进入游戏逻辑前拦截：面板打开成功 → 取消整个按键事件；**HiOre 不可用导致面板
打不开 → 不取消，L 继续走原版进度**（并记一次跳过日志）。

**冲突说明**：默认 L 与「进度」同键；本模组的键还是 L 时，L 优先进本面板。
玩家把本模组的键改到别处后，L 自动恢复成原版「进度」。当前只拦截键盘按键；
改键绑定到鼠标键不会触发本面板。

**HiOre 可选**：面板需要 **HiOre 2.0 ≥ 26.74.100**（Vue AOT / `OreSurface` / `OreToggle` 等）。
没装 HiOre 时 `ClientRenderPanelUi.open()` 返回 false，按键放行；装了更低版本时启动阶段
`SearchlightUi.checkRequirementOrCrash()` 直接抛错终止（与右键面板共用检查）。

屏幕入口使用 `ClientRenderPanelScreen(Screen parent)`（反射），关闭时回到 parent。
保留无参构造供旧反射/测试调用。

## 2. 页面内容

`ClientRenderPanelScreen` 托管 `ClientRenderPanelAotScene`，场景固定 512×288、
`LightsPanelTheme.THEME`（SOFT 派生），`FitPolicy.NONE` + `Space.NONE`：

```text
┌ Mcoo / LIGHTS CLIENT / v27.1.4 ┐  渲染                    [完成]
│ 设置                             │  管理客户端灯光显示与光束精度。
│ [渲染]  ← 当前                   │ ┌ 客户端渲染 ──┐ ┌ 光束精度 ─────┐
│  关于                            │ │ PAPI 灯头  ● │ │ 遮挡与分段 [32▾] │
│                                  │ │ 光束灯/激光灯●│ │ 两行说明         │
│ [模组中心]                       │ └──────────────┘ └────────────────┘
│                                  │ 设置即时保存 · 仅影响本机 · 按 L 可再次打开
└──────────────────────────────────┘
```

- 左侧栏（`var(--size-md)`=128 宽）：`Mcoo` / `LIGHTS CLIENT` / 版本号品牌区、「设置」分组、
  「渲染 / 关于」两个导航按钮（当前页 `secondary` 深绿，另一页 `ghost`）、底部「模组中心」（ghost）。
- 主区：页头 `渲染` / `关于` 标题与副标题（标题 `role="title"`），右侧「完成」（`primary`）。
  不再使用旧顶部页签行；页面切换由侧栏导航按钮 + `v-if` 完成。
- 切换页签时 Vue 的 `selectRender` / `selectAbout` 同步调用 `Host.setTab`，Java 记录当前页，
  供模组中心返回重挂载时恢复；重入修复见 `HIORE-UI-CONTRACT.md` §7。
- **渲染页**：
  - 卡片「客户端渲染」：`PAPI 灯头`、`光束灯 / 激光灯` 两个开关；
  - 卡片「光束精度」：`dropdown` 六档 16/24/32/48/64/128，默认 32；
  - 关闭说明拆为两行短标签，底部保留提示条。
- **关于页**：版本（从 Fabric mod metadata 动态读）、中文简介、GPL-3.0 声明、
  HiOre 2.0 / Vue 3 AOT 说明、HiOre/Mcoo 致谢、作者/版权；页头仍有「完成」。
- 两个开关的 Host 回调直接写 `RenderSettings.setPapi` / `setSearchlight`；精度下拉写
  `RenderSettings.setSegments`。写入即生效并落盘，下一帧渲染读取。
- `page.scene().withFit(FitPolicy.NONE, Space.NONE)` 与 `LightsPanelTheme.THEME` 传给 `HiOreScreen`；
  面板显示期间启用 HarmonyOS Sans，`onClose()`/`removed()` 恢复字体；`init()` 后和每个 `tick()` 调
  `page.sync(host().scene().tree())`。
- 页面关闭路径：`完成` → `Host.close` → `ClientRenderPanelScreen.onClose()` → unmount 后
  返回 parent；Esc 走 `HiOreScreen.onClose()` 的同一路径。

**旧实现已删除**：旧页面的 `OreTabs`、`PanelIcons`（齿轮/info 自定义图标）、
`PanelTheme.DARK_GLOW` 淡黄选中条、320×250 固定尺寸和 `FitPolicy.CONTAIN` 都不在新 UI 中。
不要再恢复这些低层控件或反射包私有 `SceneModel` 构造器。

## 3. 开关语义（关 = 没装模组的效果）

| 开关 | 开（默认） | 关 |
| :--- | :--- | :--- |
| **PAPI 灯头** | `PapiDisplayMixin` 每帧按本地玩家视线改灯头 `white/red_concrete`（多人各自正确） | mixin 直接返回，灯头保持服务端同步的红/白 = 数据包“最近玩家”兜底 |
| **光束灯 / 激光灯** | 画 3 层锥形光束、激光平行光束、N 扇区方块遮挡/玻璃染色，并扩展剔除盒 | `SearchlightCone.submit` 不画、`cullingBox` 不扩、`BeamOcclusion.tick` 不算；只剩灯体。右键单灯面板与共享参数保留，重新打开后按原配置显示 |

### 光束精度（26.12.14 起）

| 项 | 说明 |
| :--- | :--- |
| 六档 | **16 / 24 / 32 / 48 / 64 / 128 段**（默认 32）；同时是**锥面圆周分段数**与**遮挡射线数**，两者必须一致 |
| 含义 | 段数越高，墙边/建筑边缘的截断越细；代价是每盏灯每 4 tick 的 `ClientLevel.clip` 射线数和锥面三角形数线性增加 |
| 实现 | `RenderSettings.segments()`；`SearchlightCone.radials()` / `emitCone` 与 `BeamOcclusion.cast` 都读它；`setSegments()` 会 `BeamOcclusion.reset()`，下一轮按新段数重算 |
| UI 写入 | Vue `dropdown` 的 `@select` 调 Java Host，立即 `RenderSettings.setSegments`；不再靠 tick 轮询 `OreSegmentedControl` |
| 选中样式 | 定制 SOFT 主题的淡黄主色（`#FFE08A`）+ 暖暗金 `secondary` 导航选中背景（`#3B321B`）；旧 `PanelTheme` 的淡黄 `ACCENT_LIP` 已删除 |
| 默认 | 32（约 11.25°/段；45° 锥、200 格射程时远端弦长约 16 格） |

实现门控点：

- `PapiDisplayMixin#mcoo$renderPapi` HEAD：`!RenderSettings.isPapiEnabled()` → return（保持原状态）
- `SearchlightCone#submit` / `#cullingBox`：`!RenderSettings.isSearchlightEnabled()` → return / null
- `BeamOcclusion#tick`：关掉时不跑射线；重新打开后 4 tick 内重建缓存

## 4. 持久化

- 文件：客户端 `config/mcoo_lights_render.txt`
- 格式：每行 `key=value`，`false` 才关；`#` 开头是注释：

  ```text
  # mcoo_lights 客户端渲染设置（L 键面板）：false = 与未安装模组的效果一致
  papi=true
  searchlight=true
  segments=32
  ```

- 启动时 `RenderSettings.load()` 读回（缺文件/坏行/缺项一律默认：全开 / 32 段；
  `segments` 只接受六档）；开关/精度变化立即写文件，下一帧生效。
- 纯客户端，不同步给服务器/其他玩家；删掉文件等于恢复全开 + 32 段。
- **光束灯射程/张角/亮度不在这里**：它们在右键单灯面板里按灯存服务端共享总线，
  客户端只读；见 `SEARCHLIGHT-PANEL.md` 和 `SEARCHLIGHT-BEAM.md`。
- 旧版 `config/mcoo_lights_beam.txt` 不再读取，可手动删除。

## 5. 模组中心与跨模组切换

`HiOreModSwitcher.register()` 在客户端 init（`SearchlightUi.checkRequirementOrCrash()` 之后）
执行；无 HiOre 直接跳过，注册异常只记日志。当前注册两项：

1. **旧跨模组切换入口**：`HiOreScreenRegistry.register(new Entry(
   "mcoo_lights:panel", LiteralText("Mcoo Lights"), OreIcons.MENU, null, 100,
   SearchlightUi::available, () -> ClientRenderPanelUi.open()))`。
   当前 Vue 页面**不再放左上角汉堡按钮**，但保留注册供 HiOre 其它入口使用。
2. **模组中心卡片**：`HiOreModCatalog.registerLauncher("mcoo_lights",
   () -> ClientRenderPanelUi.open())`。模组中心卡片由 `fabric.mod.json` 的
   `name` / `description` 生成，点击卡片打开 L 面板。
   `suggests.hiore >= 26.74.100` 让本模组出现在模组中心。

**卡片简介**：控制在两行内。当前 `fabric.mod.json` 的
`description` 为纯中文说明（见文件），实测在 HiOre 2.0 26.74.100 的卡片刻度下两行完整显示，
不带省略号。改简介后必须重开模组中心验证；超过两行会被 HiOre 自动省略，不增加卡片高度。

**入口按钮**：Vue 侧栏底部的「模组中心」调用
`HiOreModHubScreen.open(Minecraft.getInstance().gui.screen())`；当前屏幕为 L 面板，因此
从模组中心关闭会按 HiOre 的屏幕栈回到进入模组中心前的屏幕。
**单灯面板**也有「模组中心」按钮，但不在模组中心注册自己的卡片（仍只有 L 面板这张卡）。

## 6. 验证

当前版本（27.1.4，HiOre 2.0 `26.74.100+26.2`，隔离 profile）：

- 构建：`hioreValidateVue OK (2 files)` + `gradle build` 通过；
- L 键打开：深海军蓝侧栏 + 主区卡片、渲染/关于两页、PAPI 与光束灯开关、光束精度 32→64、设置文件写入；
- 模组中心：显示 `Mcoo Lights Client` 卡片，简介两行完整；点击卡片打开 L 面板；
- 从模组中心返回并再次按 Esc 重挂载后，页面内容仍完整、当前页签不丢；
- 面板显示期间字体为 HarmonyOS Sans（HD），关闭后恢复；
- 去掉 HiOre 后仍能启动，L 键放行给原版进度，日志只有一次
  `客户端渲染面板需要 HiOre >= 26.74.100` 提示；
- 证据与截图：`../../docs/evidence/2026-12-30-hiore2-vue-ui.md`、
  `../../docs/evidence/2027-01-01-lights-ui-redesign.md`。

旧版本的验证记录仍在 `../../docs/evidence/`：`2026-12-10-client-render-panel.md`、
`...-client-beam-segments-range.md`、`...-panel-lip-row-swap.md`、
`...-hiore-mod-switcher.md`。旧版布局和 `PanelIcons`/`PanelTheme` 的实现细节已不适用于当前 UI。
