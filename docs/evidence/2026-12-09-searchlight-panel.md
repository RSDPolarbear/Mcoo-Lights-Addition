# 2026-12-09 探照灯客户端控制面板（HiOre，26.26.0，D48）

## 需求

用户希望"右键灯 → 弹一个 UI，里面调参数"，并且这个 UI 要走服主做的统一 UI 库
[HiOre](https://github.com/GeminiAlpha-1/HiOre)，方便以后别的灯复用。范围档这轮不做。

## 方案

```text
右键探照灯的交互箱
  → 客户端 mixin: MultiPlayerGameMode.interact(HEAD)
      潜行 → 放行（数据包回收）
      普通 → 尺寸是探照灯箱 + HiOre 已装 → 打开 SearchlightPanelScreen，取消交互包
  → HiOre 面板（SceneBuilder / SceneSize.MEDIUM）
      顶部标签"当前俯仰：…"；「电源」行 = 左标签 + 右拨动开关（toggle）
      再往下：逆时针旋转 / 顺时针旋转 / 俯仰 上仰·持平·下压 / 完成（绿色 PRIMARY）
  → 按钮发 /trigger airport.ui set <id>
  → 数据包 tick 轮询 → ui_apply 按 id 调
      ui_toggle / ui_rotate / ui_rotate_rev / ui_pitch_up|level|down
      这些函数取"玩家 4.5 格内最近的探照灯交互箱"，再执行原来的 search_* 函数
```

动作 id：**1 开关 / 2 转向+ / 3 转向− / 4 上仰 / 5 持平 / 6 下压**。

## 关键实现点

| 点 | 说明 |
| :--- | :--- |
| HiOre 是 Java 25（class 69） | 本模组编译目标是 21（Mixin 0.8.7 上限），所以**只编译期引用** HiOre，没有 class 版本冲突；`SearchlightPanelScreen` 由 `SearchlightUi` 反射实例化 |
| HiOre 可选 | `fabric.mod.json` 用 `suggests: {hiore: ">=26.46"}`；没装 HiOre 时 `isModLoaded("hiore")` 为 false → 不打开面板，右键回到数据包原生交互 |
| 不需要 OP | 用 trigger 计分板（`airport.ui`），`tick` 里每 tick `scoreboard players enable @a airport.ui`；按钮发 `/trigger` 即可 |
| 交互箱识别 | 客户端读不到实体 Tag，只能按同步的碰撞盒尺寸认：0.5×0.25（底座）、0.5×0.5（灯头）、0.375×0.25（后盖）——与其它灯的箱子尺寸不冲突 |
| 数据包只加通道 | 原 `search_toggle/rotate/pitch` 不动；新增 `ui_*` 包装 + `search_rotate_rev*`（反向转向，生成器出） |
| 关闭逻辑 | HiOre 的按钮保持面板打开（方便连点）；"完成"（绿色）/ Esc 退出 |

## 实机验证（测试服 25566，客户端 26.26.0）

- 右键探照灯交互箱：客户端日志 `右键交互箱 … 是探照灯箱=true hiore=true` → `[hiore] scene mounted on SearchlightPanelScreen`，面板出现（截图 `docs/evidence/2026-12-09-searchlight-panel.png`）。
- 点 **"逆时针旋转"**：`airport_dir_8 → airport_dir_7`；点 **"顺时针旋转"**：`dir_7 → dir_8`（水平 ±22.5°，标签不再写度数）。
- 拨 **电源开关**：灯罩 `brightness` 15 → 2（开关由绿变灰），再拨回亮。
- 点 **"俯仰：下压 15°"**：`airport_pitch_0 → airport_pitch_2`，面板保持打开。
- 顶部状态行：`当前俯仰：上仰 15°`（读灯罩状态）。
- **"完成"**（绿色容器）与 Esc 都能退出；退出后视角/操作正常。
- 布局：电源行用 `row(标签 + toggle)` 省一行；旋转两个按钮**竖排**——HiOre `SceneBuilder.button`
  放进 `row` 后宽度塌成 0（`row`/`group`/固定尺寸容器/`surface` 包裹都试过），一行两个动作按钮要另做。
- 潜行 + 右键仍是数据包回收（mixin 放行）。

## 复现

1. 客户端装 `hiore`（26.46.57+26.2 实测）+ 本模组 26.26.0。
2. 服务端装 26.26.0 数据包，`/function airport:load`（或重启）建出 `airport.ui` 计分板。
3. 对着探照灯右键 → 面板。

## 遗留

- 面板**不自动刷新**状态：改完参数要关掉重开才会重新读（想要实时刷新可以每秒重建 scene，HiOre 支持重挂载）。
- 范围（锥面粗细）档位未做。
- 面板宽高固定为 `SceneSize.MEDIUM`；以后灯型多了可以改成多页/分栏（HiOre 有 PageLayout / tabs）。
- 构建需要 HiOre jar：`client/build.gradle` 默认取客户端 mods 目录里的 `hiore-*.jar`，可用 `-Phiore_jar=<path>` 覆盖。

## 附：旋转按钮并排的调研（2026-12-09 深夜）

- 作者的 Wiki（Components / FAQ）确认：SceneBuilder 的 utton **没有宽度参数**；ow()/group()
  只适合"标签 + 开关"这种自带固定宽度的控件。官方 demo 模组
  （hiore-official-example，HiOreComponentShowcaseScreen）里"一行多个按钮"全部走**低层 widget API**：
  OreBox/OreLayoutGroup 当行容器 + OreButton.style().width(74f) 显式定宽。
- 26.52.57+26.2 新增了 SceneBuilder.box(w,h,content)（无绘制固定尺寸容器），实测**仍然不行**：
  盒子里面的 button 宽度塌成 ~2px（26.52.60 实机截图两次验证）。
- 结论：DSL 里没有"给按钮指定宽度"的能力；并排两个动作按钮只能：
  1. 用 SceneModel(SizeToken, SizeToken, OreTheme, Space, Space, List<IWidgetFactory>) 公开构造器
     自拼一行（OreBox + 两个 OreButton，各 style().width(140f)）；
  2. 或者给 HiOre 提 issue 让 DSL 的 button 支持宽度。
- 期间把测试客户端 HiOre 从 26.46.57+26.2 换成最新 26.52.60+26.2（旧 jar 备份在
  `E:\Harness\_tmp\hiore-backup\`），面板在新旧版本都能正常打开；client/build.gradle 的默认
  编译 jar 已指向 26.52.60。