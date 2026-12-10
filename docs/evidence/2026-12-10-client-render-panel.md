# 2026-12-10 客户端渲染面板（L 键，客户端 26.12.13，D55）

## 1. 需求

用户原文：“接下来我想调整一下UI面板，现在UI不是右键灯会触发吗，这个是单独对点击灯光的设置，保留，
另外，增加一个新的UI面板，默认打开快捷键是L，里面先做一个菜单，叫做客户端渲染，这个下面有两个并排的
拨动开关，一个是PAPI灯，一个探照灯，开启就是现在的效果，关闭就是未启用模组的效果”。

范围：
- **保留** 25 号探照灯“右键灯 → 控制面板”的入口（管点中的那盏灯）；
- **新增** 全局面板，默认 `L`，先放「客户端渲染」一个菜单；
- 菜单下**两个并排**拨动开关：`PAPI灯`、`探照灯`；
- **开 = 现在的效果；关 = 没装模组的效果**（只影响本机，不改服务端、不影响别人）。

## 2. 方案

```text
L 键（原版 KeyMapping，默认 L、可改键、分类 Mcoo Lights）
  → KeyboardHandlerMixin（KeyboardHandler.keyPress HEAD）
      只处理 PRESS、无界面、玩家存在、matches(当前键位)
      → ClientRenderPanelUi.open()（HiOre 可用才反射实例化面板）
      → 成功打开 → cancel 整个按键事件（L 不会再触发原版「进度」）
      → HiOre 不可用 → 不放行失败，按键继续走原版（进度照常）
  → ClientRenderPanelScreen（HiOre 低层 widget）
      灯光设置 / 客户端渲染 / OreSurface(CARD) 内两个并排 OreToggle / 注释 / 完成
      → 拨动开关 → RenderSettings.setPapi / setSearchlight（立即生效 + 落盘）

关闭时的门控：
  PAPI灯 关 → PapiDisplayMixin HEAD 直接 return（灯头用服务端同步的红/白 = 数据包“最近玩家”兜底）
  探照灯 关 → SearchlightCone.submit 不画、cullingBox 不扩、BeamOcclusion.tick 不算（只剩灯体）
```

**为什么拦按键而不是 tick 轮询**：`L` 同时是原版「进度」默认键。若在 tick 里 `consumeClick()`，
`Gui.handleKeybinds()` 会先消费 `keyAdvancements` 打开进度，`setScreen` 的 `releaseAll()` 又把本模组
clickCount 清掉——实测只会弹出「进度」。改为在 `KeyboardHandler.keyPress` HEAD 拦截，面板打开成功才
取消事件；HiOre 不可用时放行，L 仍是原版进度。

**按键怎么进原版按键列表**：`McooLightsKeys` 在客户端 init 里构造 `KeyMapping` + 注册自定义分类；
`OptionsMixin` 注入 `Options.load()V` HEAD，把 mapping 追加进 `Options.keyMappings`（位置在逐项读取
`options.txt` 的 `key_*` 之前，所以能读回改键）。**不依赖 Fabric API**；与 Fabric API 的同名
`OptionsMixin` 共存（两边都只是追加，本类按对象身份去重）。

## 3. 关键实现点

| 点 | 说明 |
| :--- | :--- |
| `client/.../client/RenderSettings` | `papi` / `searchlight` 两个 `volatile boolean`，默认 `true`；`config/mcoo_lights_render.txt`（`papi=true` / `searchlight=true`，`#` 注释）启动读回、拨动即写 |
| `client/.../client/McooLightsKeys` | 自定义分类 `KeyMapping.Category.register(mcoo_lights:client)` + `KeyMapping("key.mcoo_lights.open_render_panel", KEYSYM, GLFW_KEY_L, CATEGORY)`；lang 中/英各一份 |
| `client/.../mixin/OptionsMixin` | `@Shadow @Final @Mutable Options.keyMappings`，`load()` HEAD 追加；重复调用去重 |
| `client/.../mixin/KeyboardHandlerMixin` | `keyPress(JILKeyEvent;)V` HEAD，`cancellable`；只在 panel 真打开时 cancel |
| `client/.../ui/ClientRenderPanelUi` | HiOre 可用性复用 `SearchlightUi.available()`；反射实例化屏幕；返回 `boolean` 给按键层决定是否放行 |
| `client/.../ui/ClientRenderPanelScreen` | `320×142`；标题 20 + 分区 16 + 卡片 44 + 注释 10 + 完成 20，行距 4、padding 8；卡片内边距 12，两个半格 136，开关宽 28 |
| 关 PAPI | `PapiDisplayMixin` HEAD：`!RenderSettings.isPapiEnabled()` → return（不改灯头状态、不碰缓存） |
| 关探照灯 | `SearchlightCone#submit` / `#cullingBox` / `BeamOcclusion#tick` 三处早退；右键面板与每灯射程/张角配置不动 |
| 版本 | `client/VERSION` 26.12.12 → **26.12.13**；数据包 `VERSION 26.27.0` 不变（纯客户端），`dist/` 不重建 |

## 4. 实机验证

测试服 25566（数据包 26.27.0 已同步），客户端 `26.12.13+mc26.2` + HiOre `26.52.60+26.2`，
1280×720 窗口抓取；命令走 RCON（`E:\Minecraft\PCL\airport-test-server\rcon.py`），截图脚本
`E:\Harness\_launch\shot.ps1` / 按键 `sendkey.ps1` / 鼠标 `click.ps1`。

### 4.1 L 打开面板与布局

- 进服后按 `L`：弹出「灯光设置」面板（**不是**原版「进度」），日志无 Mixin 报错：
  ![面板：客户端渲染 + 两个并排开关](2026-12-10-client-render-panel.png)
- 布局：标题「灯光设置」；分区「客户端渲染」；卡片内左 `PAPI灯`、右 `探照灯` 两个拨动开关并排，
  均为绿色（开）；小字「关 = 未启用模组的效果（仅影响本机）」；绿色「完成」。
- 两个开关独立：点 `PAPI灯` → 该开关变灰并写盘，`探照灯` 不变；点 `探照灯` → 同理。
  `config/mcoo_lights_render.txt` 实测写入：
  ```text
  # mcoo_lights 客户端渲染开关（L 键面板）：false = 与未安装模组的效果一致
  papi=false
  searchlight=true
  ```
- 面板可 Esc / 完成关闭；开着面板时 `L` 不会重复叠面板（有界面时拦截逻辑直接放行给屏幕）。

### 4.2 PAPI 灯 A/B（冻结法，排除服务端兜底）

1. 站到城市 PAPI 正面：`tp RSDPolarbear 39.98 -59.59 35.51 90 -5`；`time set noon`；
   **PAPI灯开**：4 灯头按本地玩家视线显示 `白 白 红 红`。
2. `tick freeze`；`scoreboard players set #pt airport.papi 1`；
   `execute as @e[tag=airport_papi_head] run data merge entity @s {block_state:{Name:"minecraft:red_concrete"}}`
   （10 个灯头被改，`data get` 确认 `{Name: "minecraft:red_concrete"}`）；`tick step 1` 同步。
3. **PAPI灯开** 截图：服务端全是红，客户端仍显示 `白 白 红 红` → 逐帧覆盖生效：
   ![PAPI 开着：服务端全红，客户端仍 2 白 2 红](2026-12-10-client-render-papi-on-serverred.png)
4. 按 `L` 打开面板 → 点 `PAPI灯` 关 → 完成/Esc，同机位截图：4 灯头**全红**（= 服务端状态 = 没装模组效果）：
   ![PAPI 关着：显示服务端全红](2026-12-10-client-render-papi-off-serverred.png)
5. `tick unfreeze`；数据包下一轮 5 tick 自动恢复混合颜色；PAPI 开关重新打开。

### 4.3 探照灯 A/B

- 机位沿用光柱遮挡证据：`tp RSDPolarbear 579.5 -36 292 180 5`，夜间（`time set midnight`）；
- **探照灯开**：画面可见三层锥形光柱：
  ![探照灯开着：锥形光柱](2026-12-10-client-render-beam-on.png)
- 按 `L` → 点 `探照灯` 关 → Esc，同机位：光束**完全消失**，只剩灯体：
  ![探照灯关着：没有光柱](2026-12-10-client-render-beam-off.png)
- 重新打开后光柱恢复；`BeamOcclusion` 在关闭期间不跑射线（`tick` 早退），重新打开 4 tick 内重建缓存。
- 测试现场只有吊装灯 `(579,-39,272)`（地面灯已不在）；两态截图不受影响。

### 4.4 按键绑定 / 冲突

- “选项 → 按键控制 → 按键绑定”里出现分类 **Mcoo Lights**、条目 **打开客户端渲染面板 = L**（中文 lang 生效）：
  ![按键绑定里的 Mcoo Lights](2026-12-10-client-render-keybind.png)
- 改键按钮可正常进入绑定态；绑定后 `options.txt` 出现：
  `key_key.mcoo_lights.open_render_panel:key.keyboard.l`
  （测试中曾把 Alt 误绑进来——自动化脚本 `sendkey.ps1` 的“ALT tap 解锁”会被绑定界面当成输入；
  用不带 Alt 的 `rawkey.ps1` 重新绑回 L，属测试工具坑，不是产品问题。）
- **冲突行为**：默认 L 与「进度」同键。按 L 只弹本面板，「进度」不弹；把本模组键改到别处后，
  L 应恢复原版进度（`matches` 每次读当前键位）。开着聊天框时 L 正常输入字母 `l`、不弹面板。
- **持久化**：把两个开关都关掉 → 完全退出客户端 → 重启。
  启动日志：`客户端渲染开关已读取：PAPI=false 探照灯=false`；按 L 打开面板，两个开关都是灰的：
  ![重启后读回关闭状态](2026-12-10-client-render-persist-off.png)
  随后点回两个开关（绿色，文件恢复 `papi=true` / `searchlight=true`）。

### 4.5 右键探照灯面板保留

- 对吊装灯 `(579,-39,272)` 的底座交互箱右键：仍弹出原来的八行探照灯面板
  （电源 / 逆时针旋转+顺时针旋转 / 俯仰 −30° / 射程 50 格 / 张角 45° / 完成），
  与 `SearchlightPanelMixin`/`SearchlightPanelScreen` 未改动一致：
  ![右键探照灯面板仍可用](2026-12-10-client-render-rightclick-panel.png)

### 4.6 日志与清理

- `latest.log` 中无任何 `mcoo_lights` 的 WARN/ERROR；Mixin 无 apply 报错；
  `GL ERROR ... Invalid key -1` 是本实例模组组合的老问题（改动前日志同样大量存在），与本改动无关。
- 现场清理：`tick unfreeze`、`time set noon`、`weather clear`、玩家送回 `(570.31, -48.29, 276.77)`；
  PAPI 灯头由数据包自动恢复；两个开关恢复全开。

## 5. 版本与产物

- `client/VERSION`：26.12.12 → **26.12.13**；
- jar：`client/build/libs/mcoo-lights-client-26.12.13+mc26.2.jar`（已装入测试实例
  `mods/[Mcoo]mcoo-lights-client-26.12.13+mc26.2.jar`，旧的 26.12.12 已删）；
- 数据包 `VERSION` **26.27.0 不变**（纯客户端改动），`dist/` 不重建；26.27.0 仍未发布。

## 6. 已知限制

1. **L 与「进度」冲突**：本模组用 L 时优先打开面板，原版进度在这套键位下按 L 不会打开；把任意一个
   改键即可恢复（改本模组的键 → L 自动回到进度）。这是用户指定默认 L 的直接结果。
2. **只拦截键盘按键**：改键界面允许绑鼠标键，但当前实现只挂 `KeyboardHandler.keyPress`，绑到鼠标键不会
   触发面板（默认 L 是键盘；需要鼠标触发时再补 `MouseHandler`）。
2. **必须有 HiOre**：没装 HiOre 时 L 不弹面板（放行给原版进度）；装了但 < 26.52.57 启动阶段直接报错终止（D51）。
3. 开关只影响**本机画面**；服务端、其他玩家、数据包逻辑完全不变。
4. 关探照灯只停“画光束/算遮挡”，右键面板和每灯射程/张角配置仍保留；重新打开后按原参数显示。
5. 面板打开期间不自动刷新（开关值只由本面板自己改；暂无外部修改来源）。
