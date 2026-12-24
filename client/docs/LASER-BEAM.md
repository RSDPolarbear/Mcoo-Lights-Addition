# 激光灯客户端光束契约（26 号，客户端 26.12.29 / 数据包 26.40.0）

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 26 号激光灯的识别/渲染契约。
> 数据包规格：`../../REQUIREMENTS.md` §3.16、D74；渲染/姿态：`../../docs/DISPLAY-RENDERING.md` §4.14（复用 §4.13 大灯）。
> 状态：本地构建实机通过（2026-12-24）；证据 `../../docs/evidence/2026-12-24-laser-lamp.md`。
> **26.39.0 的 6 件红激光初版已废弃**；26.40.0 起激光灯 = 大光束灯移动头模型的同款变体。

## 1. 数据包提供什么

26 号激光灯（纸名 `激光灯`）复用 25 号大光束灯的 **17 件移动头模型**（16 向 × 13 俯仰 × 地面/吊装），
唯一几何差异是**灯罩方块**；客户端只认**灯罩**这一件：

| 字段 | 值 | 用途 |
| :--- | :--- | :--- |
| `block_state` | `minecraft:quartz_block`（白色石英） | 识别（与光束灯的白玻璃/白混凝土区分） |
| `transformation.scale` | `(0.40625, 0.40625, 0.08125)`（大灯灯罩 scale，容差 0.01） | 识别（同时得到 `modelScale=1.3`） |
| `transformation.left_rotation` | 16 档水平 × 13 档俯仰的合成四元数 | 光束方向：局部 **−Z** 为灯面法线 |
| `transformation.translation` | 方块角到灯罩的偏移 | 光束起点 |
| `brightness` | 开 = 15 / 关 = 2 | 开/关状态（服务端 `data merge` 后客户端同步） |

灯罩实体带 `airport_light_laser`（回收还 `激光灯` 纸）与 `airport_light_search`（搜索灯拾取路径找灯罩），
并带大灯的 `airport_search_head` / `airport_search_rot` / `airport_search_size_large` / `airport_ptilt_*`
（以及吊装 `airport_search_ceiling`），所以大灯的 16×13 姿态表、13 档俯仰、0.65×0.325 底座箱、
红石联动、共享总线与面板动作全部直接复用；帧上额外带 `airport_laser` 让大灯区域只换灯罩方块。
交互箱是大灯同款 0.65×0.325 底座箱（地面 y=0 / 吊装 y=0.675），不是普通灯 0.5×0.5 箱。

## 2. 客户端做什么

1. `SearchlightCone.extract` 先匹配 `quartz_block` + scale `(0.40625,0.40625,0.08125)`，
   命中返回 `BeamState(..., modelScale=1.3, laser=true)`；普通大光束灯仍按白玻璃（兼容旧白混凝土）+ 1.3× 识别。
2. `effectiveConfig(beam)`：激光灯读同格共享总线的**射程 / 亮度**，张角强制为 **0°**
   （`BeamConfigStore` 的 `mcoo_beam` 总线仍可能存在，但激光灯忽略角度；面板也不显示张角行）。
3. 渲染：`SearchlightCone.emitLaser` 不走锥面，画 **4 个侧面组成的细方柱**，
   横截面 **0.0625×0.0625 格（1 个 Minecraft 像素）**、沿 `left_rotation` 局部 −Z 从灯罩前表面
   延伸到共享射程；白色 `0xFFFFFF`、alpha `0.85×亮度`，宽度不随距离变化（**平行光、无张角**）。
   仍复用自建无雾 `position_color` 管线 / Iris 回退。
4. 遮挡/玻璃染色：`BeamOcclusion` 对激光灯只沿轴打 **1 条射线**（`castRay` 零径向、零张角），
   所有扇区填同一结果；`emitLaser` 取 `sectors[0]` 并按玻璃交界面分段染色。
5. 面板：`SearchlightPanelScreen` 识别到 `beam.laser()` 时隐藏张角行，面板变 **480×156、6 行**
   （电源 / 转向 / 俯仰 13 档 / 射程 / 亮度 / 完成）；`SearchlightUi.panelTitle` 返回「激光灯控制」。
   俯仰仍发 `airport.ui 17..29`，射程/亮度仍走共享总线。灯光参数复制器对激光灯按大灯 1.3× 13 档处理
   （复制/粘贴的张角字段对激光灯没有视觉效果）。

## 3. 开关、光影与没装模组

- L 面板「光束灯」开关（`RenderSettings.isSearchlightEnabled()`）同时控制激光光束；
  关掉后激光灯只剩灯体，与没装模组时一致。
- Iris 开了 shaderpack 时与光束灯一样改用原版 `entity_translucent_emissive`，阴影 pass 跳过。
- 没装模组的玩家只看到灯体和白色石英灯罩；数据包不依赖客户端。

## 4. 版本配套与已验证

- 客户端 **26.12.29+** 需要数据包 **26.40.0+**；旧客户端（<=26.12.28）看到激光灯灯体但不会画光束
  （不会把 `quartz_block` 误认成光束灯灯罩；初版 `red_stained_glass` 识别已移除）。
- 实机（2026-12-24，隔离客户端 26.12.29 + HiOre 26.56.79 + 测试服 26.40.0）：
  地面/吊装各 17 展示 + 0.65×0.325 箱；单盏地面灯白墙前 1 像素白色平行光束；地面 +30°/吊装 −30° 同时可见；
  激光灯面板 6 行无张角；大光束灯面板 7 行（含张角）回归正常。
