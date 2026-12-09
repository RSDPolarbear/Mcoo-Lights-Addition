# 2026-12-09 探照灯客户端控制面板（HiOre，26.26.0，D48）

## 需求

用户希望"右键灯 → 弹一个 UI，里面调参数"，并且这个 UI 要走服主做的统一 UI 库
[HiOre](https://github.com/GeminiAlpha-1/HiOre)，方便以后别的灯复用。范围档这轮不做。

## 方案

```text
右键探照灯的交互箱（26.26.0 起新灯只有 1 个底座箱；老灯 3 个箱都认）
  → 客户端 mixin: MultiPlayerGameMode.interact(HEAD)
      潜行 → 放行（数据包回收）
      普通 → 尺寸是探照灯箱 + HiOre 已装 → 打开 SearchlightPanelScreen，取消交互包
  → HiOre 面板（低层 widget API：SceneModel(320×100) + OreBox 行容器 + 显式宽度按钮）
      电源行 = 左标签 + 右拨动开关（OreToggle）
      旋转行 = 两个 150×20 按钮并排：逆时针旋转 | 顺时针旋转
      俯仰行 = 左「俯仰：+15°」+ 右滑条（5 档：-30° / -15° / 0° / +15° / +30°，角度实时刷新）
      底部：完成（绿色 PRIMARY）
  → 控件发 /trigger airport.ui set <id>
  → 数据包 tick 轮询 → ui_apply 按 id 调
      ui_toggle / ui_rotate / ui_rotate_rev / ui_set_tilt_0..4
      这些函数取"玩家 4.5 格内最近的探照灯交互箱"，再执行原来的 search_* / search_set_tilt_*_lens
```

动作 id：**1 开关 / 2 转向+ / 3 转向− / 10..14 俯仰直接设档（0..4）**。

## 关键实现点

| 点 | 说明 |
| :--- | :--- |
| HiOre 是 Java 25（class 69） | 本模组编译目标是 21（Mixin 0.8.7 上限），所以**只编译期引用** HiOre，没有 class 版本冲突；`SearchlightPanelScreen` 由 `SearchlightUi` 反射实例化 |
| HiOre 可选 | `fabric.mod.json` 用 `suggests: {hiore: ">=26.52.57"}`；没装 / 版本太低时 `SearchlightUi` 不打开面板，右键回到数据包原生交互 |
| 不需要 OP | 用 trigger 计分板（`airport.ui`），`tick` 里每 tick `scoreboard players enable @a airport.ui`；按钮发 `/trigger` 即可 |
| 交互箱 | **新灯只生成 1 个底座箱**（0.5×0.25，`airport_search_power`）：普通右键开面板/开关、潜行回收。灯头转向箱、后盖俯仰箱已删（动作改由面板发 trigger）。老灯（≤26.26.0）仍有 3 个箱，客户端三种尺寸都认，回收时一并删掉 |
| 数据包只加通道 | 原 `search_toggle/rotate/pitch` 不动；新增 `ui_*` 包装 + `search_set_tilt_*_lens` + `search_rotate_rev*`（生成器出） |
| 关闭逻辑 | HiOre 的按钮保持面板打开（方便连点）；"完成"（绿色）/ Esc 退出 |

## 实机验证（测试服 25566，客户端 26.26.0 + HiOre 26.52.60+26.2）

- 右键探照灯交互箱：客户端日志 `[hiore] scene mounted on SearchlightPanelScreen`，面板出现
  （截图 `docs/evidence/2026-12-09-searchlight-panel.png`）。
- 布局（320×100，4 行）：**「电源」标签 + 右侧拨动开关**同一行；**「逆时针旋转 | 顺时针旋转」并排**（顺时针在右）；
  **「俯仰：+15°」+ 滑条**同一行（角度写在滑条前面，拖动实时变）；绿色"完成"。
- 新灯只有一个箱：`summon item_frame` + `function airport:tick` 在 `(530,101,341)` 摆灯后，
  `@e[tag=airport_search_interact]` 只查到 1 个箱子 `(530.5,101,341.5)`，5 个 display 正常，默认 `airport_tilt_3`。
- 老灯回收：对 `(538,101,356)` 的 3 箱老灯执行 `search_pickup` → 3 个箱子（底座/灯头/后盖）全部删除。
- 点 **"逆时针旋转"**：`airport_dir_8 → airport_dir_7`；点 **"顺时针旋转"**：`dir_7 → dir_8`。
- 拨 **电源开关**：灯罩 `brightness` 2 ↔ 15（开关绿/灰切换）。
- 拖动 **俯仰滑条**：左端 → `airport_tilt_0`（-30°）、中间 → `airport_tilt_2`（0°）、右端 → `airport_tilt_4`（+30°），
  灯罩 `transformation.left_rotation` 同步变化，左侧角度文字实时刷新（`俯仰：-30°` / `俯仰：0°`）。
- **"完成"**（绿色容器）与 Esc 都能退出；退出后视角/操作正常。
- 潜行 + 右键仍是数据包回收（mixin 放行）。

## 相邻灯回收连带删箱（2026-12-10 修复）

- 现象：两盏灯**相邻**摆放（隔 1 格），回收其中一盏时，邻居的交互箱被连带删掉，但邻居的展示实体还在
  → 邻居变成"点不了但看得见"的鬼灯。
- 根因：`search_pickup_at` 最后一行用 `kill @e[tag=airport_search_pitch,distance=..1.1]` 兜底删俯仰箱。
  相邻灯的俯仰箱最近只隔约 **0.5 格**（各自朝对方一侧时），1.1 半径必然误删。
- 修复：改成**按当前姿态精确删**（16 朝向 × 5 俯仰 = 80 套偏移，半径 0.05），并在开头先跑
  `search_migrate_pitch`（老灯标签迁移后才有 `airport_tilt_*` 参与匹配）。底座箱/老灯灯头箱本来就有固定偏移，不变。
- 验证（含 +x 相邻）：
  - 新灯（单箱）：在 `543`、`544` 两盏 +x 相邻的灯上，回收 `543` → `544` 的底座箱与 5 个展示实体全部保留；
  - 模拟老灯（3 箱）：给 `546`、`547`（+x 相邻）各补 aim/pitch 箱后回收 `546` → `546` 的 3 个箱全删，
    `547` 的 3 个箱全部保留；
  - 姿态精确性：`531` 灯（`dir_9`/`tilt_0`）在真实姿态偏移处放箱 → 回收时被删；0.4 格外另放的箱保留。
- 维护：修复前已经变成鬼灯的（有灯罩、没底座箱），OP 跑 `/function airport:search_repair` 会统一补回底座箱
  （实测：删掉 530 灯的底座箱 → 跑一次 → 箱子在 `(530.5,101,341.5)` 恢复）。

## 多灯状态串台（2026-12-10 修复）

- 现象：摆两盏灯，各自开面板；控制（开关/转向/俯仰）都作用在"点的那盏"，但面板显示的状态
  （俯仰角、开关）永远是同一盏灯的数据。
- 根因：`readLampState()` 用 `box.getBoundingBox().inflate(2.5)` 找灯罩，取**实体列表里第一个**能识别的
  `BlockDisplay`；灯只隔 1~2 格时会把邻居的灯罩也圈进来，取到谁取决于遍历顺序 → 状态固定来自某一盏。
- 修复：灯罩 display 和交互箱在同一方块角，改为**按 `blockPosition()` 相等**认本灯（同格优先、取最近的），
  找不到同格时退回最近的灯罩。控制路径本来就用"玩家 4.5 格内最近灯箱"，不受影响。
- 验证：两盏灯分别设成 `tilt_0`（-30°）和 `tilt_4`（+30°），各自开面板 → 一个显示 `俯仰：-30°`（滑条在最左）、
  另一个显示 `俯仰：+30°`（滑条在最右）。

## 复现

1. 客户端装 `hiore-26.52.60+26.2.jar`（`OreBox` 需要 ≥ 26.52.57）+ 本模组 26.26.0。
2. 服务端装 26.26.0 数据包，`/function airport:load`（或重启）建出 `airport.ui` 计分板。
3. 对着探照灯右键 → 面板。

## 遗留

- 面板**不自动刷新**状态：改完参数要关掉重开才会重新读（想要实时刷新可以每秒重建 scene，HiOre 支持重挂载）。
- 范围（锥面粗细）档位未做。
- 面板宽高固定 320×220（`SceneModel` 尺寸来自 Token），底部有留白；以后灯型多了可以上 PageLayout / tabs 分页。
- 构建需要 HiOre jar：`client/build.gradle` 默认取客户端 mods 目录里的 `hiore-*.jar`，可用 `-Phiore_jar=<path>` 覆盖。

## 附：为什么面板不用 SceneBuilder DSL（2026-12-09 深夜调研）

- 作者的 Wiki（[Components](https://github.com/GeminiAlpha-1/HiOre/wiki/Components) /
  [FAQ](https://github.com/GeminiAlpha-1/HiOre/wiki/FAQ)）确认：`SceneBuilder` 的 `button`
  **没有宽度参数**；`row()` / `group()` 只适合"标签 + 开关"这种自带固定宽度的控件。
- 官方 demo 模组（`hiore-official-example` 的 `HiOreComponentShowcaseScreen`）里"一行多个按钮"
  全部走**低层 widget API**：`OreBox` / `OreLayoutGroup` 当行容器 + `OreButton.style().width(74f)` 显式定宽。
- `26.52.57+26.2` 新增的 `SceneBuilder.box(w,h,content)`（无绘制固定尺寸容器）实测**仍然不行**：
  盒子里面的 button 宽度塌成 ~2px（26.52.60 实机截图两次验证）。
- 结论：DSL 里没有"给按钮指定宽度"的能力，所以面板按作者 demo 的写法重写为低层 widget 树
  （`SceneModel` 公开构造器 + `OreBox` + `OreButton`），实机通过。
