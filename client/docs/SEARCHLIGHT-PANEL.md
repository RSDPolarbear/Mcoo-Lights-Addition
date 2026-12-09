# 探照灯控制面板（客户端，HiOre）

> 本文是 `client/` 里"25 号探照灯控制面板"的实现契约：入口、依赖、动作协议、如何给别的灯复用。
> 数据包侧动作函数见 `../../datapack/data/airport/function/ui_*.mcfunction`；证据见
> `../../docs/evidence/2026-12-09-searchlight-panel.md`。

## 1. 依赖

| 项 | 说明 |
| :--- | :--- |
| HiOre | 服主的统一 UI 库（客户端模组，LGPL-3.0），`mod id = hiore`，本模组在 `fabric.mod.json` 里 `suggests` |
| 编译 | `client/build.gradle` 用 `compileOnly files(<hiore.jar>)`；默认找客户端 mods 目录的 `hiore-*.jar`，可用 `-Phiore_jar=<path>` 覆盖 |
| 运行 | 没装 HiOre 时面板入口自动跳过（`FabricLoader.isModLoaded("hiore")`），右键回到数据包原生交互 |
| class 版本 | HiOre 是 Java 25（class 69），本模组编译到 21（Mixin 上限），所以屏幕类只反射实例化 |

## 2. 打开流程

1. `SearchlightPanelMixin` 注入 `MultiPlayerGameMode.interact` 的 HEAD（客户端右键实体）。
2. 放行的情况：**潜行**（数据包回收）、非探照灯交互箱、没装 HiOre。
3. 否则 `SearchlightUi.open(boxEntityId)` → 反射 `SearchlightPanelScreen` → `Minecraft.setScreenAndShow`，
   并 `InteractionResult.SUCCESS` 取消这次交互（不发交互包，服务端不会同时跑原生动作）。

**交互箱识别**：客户端拿不到实体 Tag，只用同步的碰撞盒尺寸判断——
`0.5×0.25`（底座开关箱）、`0.5×0.5`（灯头转向箱）、`0.375×0.25`（后盖俯仰箱）。
改箱子尺寸时**必须同步** `SearchlightUi.isSearchlightBox`。

## 3. 面板内容

`SearchlightPanelScreen` 用 HiOre `SceneBuilder.create(SceneSize.MEDIUM)`：

| 控件 | 动作 id（`/trigger airport.ui set N`） |
| :--- | :--- |
| 顶部状态标签 | 读旁边灯罩：`left_rotation` 的俯仰角 → `当前俯仰：下压 15°` |
| **电源行**：左"电源"标签 + 右侧**拨动开关**（HiOre `toggle`） | 1（初始位置读灯罩 `brightness`：绿色 = 开、灰色 = 关） |
| 逆时针旋转 | 3（水平 −22.5°） |
| 顺时针旋转 | 2（水平 +22.5°） |
| 俯仰：上仰 15° | 4 |
| 俯仰：持平 | 5 |
| 俯仰：下压 15° | 6 |
| **完成**（`ButtonVariant.PRIMARY`，绿色） | 直接 `onClose()`（不走 trigger） |

按钮点击后**面板保持打开**（方便连点）；顶部标签只在打开时读一次，关掉重开会重读。

> **布局注意**：HiOre `SceneBuilder` 的 `button` 放进 `row()` 后宽度会塌成 0（试过 `row`/`group`/
> 固定尺寸容器/`surface` 包裹都没用），所以旋转两个按钮只能竖排；要实现"一行两个动作按钮"得用
> 低层 `OreWidget` 自绘。`label` 和 `toggle` 放进 row 是正常的（电源行就是这么做的）。

## 4. 动作协议（数据包侧）

- 计分板 `airport.ui`（trigger 类型），由 `load.mcfunction` 创建，`tick.mcfunction` 每 tick
  `scoreboard players enable @a airport.ui` 并轮询 `@a[scores={airport.ui=1..}]`。
- `ui_apply.mcfunction` 按分数分发到 `ui_toggle` / `ui_rotate` / `ui_rotate_rev` /
  `ui_pitch_up|level|down`，最后把分数清 0。
- 动作函数取**玩家 4.5 格内最近的探照灯交互箱**，再调用原来的 `search_*`（与右键交互共用一套逻辑）。
- 新增动作 = 加一个 id + 一个 `ui_*.mcfunction` + 面板加一个按钮；超过 9 个 id 记得同步本文档。

## 5. 给别的灯复用

1. 新建 `SearchlightPanelScreen` 同级的 `XxxPanelScreen`（HiOre scene）+ 一个 `XxxUi` 反射入口；
2. 在自己的 mixin 里判断"点中的交互箱属于这盏灯"（尺寸/位置，客户端可见的字段）；
3. 数据包侧加自己的 trigger 计分板和 `xxx_apply` 分发；
4. 若一个面板要管多种灯，可以按 HiOre 的 PageLayout / tabs 分页，或一个下拉（`choiceBox`）切换目标。
