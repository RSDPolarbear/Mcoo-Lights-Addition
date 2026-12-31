# 激光灯客户端光束契约（26 号，客户端 26.12.30 / 数据包 26.46.0）

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 26 号激光灯的识别/渲染契约。
> 数据包规格：`../../REQUIREMENTS.md` §3.16、D80；几何/姿态：`../../docs/DISPLAY-RENDERING.md` §4.14。
> 状态：识别/渲染契约沿用 2026-12-24 实测；面板 UI 自 26.12.32 起为 HiOre 2.0 Vue AOT
> （2026-12-30 实测，证据 `../../docs/evidence/2026-12-30-hiore2-vue-ui.md`）。
> **26.39.0 的 6 件红激光、26.40.0 的“大灯 17 件共用外观”、26.41.0 的灰底座高灯弓外观均已废弃**；
> 26.46.0 起激光灯是独立的 13 件移动头模型（黑色单底板 + 灰色混凝土 4px 宽灯弓 + 黑色转轴盖 + 扁长灯箱 + 内嵌小石英灯孔）。
> 旧 480×156 / 6 行面板已替换为 512×288 两卡 Vue 面板；激光灯不隐藏/删除整个布局，而是用
> 「固定细平行光束，无张角。」替换张角下拉，并隐藏底部提示中的“张角”。详见
> `HIORE-UI-CONTRACT.md`。

## 1. 数据包提供什么

26 号激光灯（纸名 `激光灯`）是独立外观的移动头：黑色单底板、灰色混凝土灯弓（前后宽 4px、枢轴 y=0.38）、黑色转轴盖、
扁长灯箱、前脸 4 条挡板小孔内嵌石英灯孔；仍支持 16 向 × 13 俯仰 × 地面/吊装。
客户端只认**灯罩**这一件：

| 字段 | 值 | 用途 |
| :--- | :--- | :--- |
| `block_state` | `minecraft:quartz_block`（白色石英） | 识别（与光束灯的白玻璃/白混凝土区分） |
| `transformation.scale` | `(0.125, 0.125, 0.0625)`（小灯孔，容差 0.01） | 识别 |
| `transformation.left_rotation` | 16 档水平 × 13 档俯仰的合成四元数 | 光束方向：局部 **−Z** 为灯面法线 |
| `transformation.translation` | 方块角到灯罩的偏移 | 光束起点 |
| `brightness` | 开 = 15 / 关 = 2 | 开/关状态（服务端 `data merge` 后客户端同步） |

灯罩实体带 `airport_light_laser`（回收还 `激光灯` 纸）与 `airport_light_search`（搜索灯拾取路径找灯罩），
并带 `airport_search_head` / `airport_search_rot` / `airport_search_size_large` / `airport_ptilt_*`
（以及吊装 `airport_search_ceiling`）和 `airport_laser`。整个灯 13 件，转换标签是
`airport_kind_search_laser(_ceiling)` + `airport_search_size_large` + `airport_laser`；
姿态由独立的 `search_apply_pose_laser_{floor,ceiling}` 落，其余面板/交互箱/红石/共享总线/复制器仍按
`airport_search_size_large` 复用大灯体系。交互箱是 0.65×0.325 底座箱（地面 y=0 / 吊装 y=0.675）。

## 2. 客户端做什么

1. `SearchlightCone.extract` 匹配 `quartz_block` + scale `(0.125,0.125,0.0625)`，
   命中返回 `BeamState(..., modelScale=1.3, laser=true)`；`modelScale` 固定 1.3 只为让面板/复制器按
   大灯 13 档处理，灯罩本身不是大灯灯罩尺寸。普通大光束灯仍按白玻璃（兼容旧白混凝土）+ 1.3× 识别。
2. `effectiveConfig(beam)`：激光灯读同格共享总线的**射程 / 亮度**，张角强制为 **0°**
   （`BeamConfigStore` 的 `mcoo_beam` 总线仍可能存在，但激光灯忽略角度；面板显示固定平行光提示）。
3. 渲染：`SearchlightCone.emitLaser` 不走锥面，画 **4 个侧面组成的细方柱**，
   横截面 **0.0625×0.0625 格（1 个 Minecraft 像素）**、沿 `left_rotation` 局部 −Z 从小灯孔前表面
   延伸到共享射程；白色 `0xFFFFFF`、alpha `0.85×亮度`，宽度不随距离变化（**平行光、无张角**）。
   仍复用自建无雾 `position_color` 管线 / Iris 回退。
4. 遮挡/玻璃染色：`BeamOcclusion` 对激光灯只沿轴打 **1 条射线**（`castRay` 零径向、零张角），
   所有扇区填同一结果；`emitLaser` 取 `sectors[0]` 并按玻璃交界面分段染色。
5. 面板：`SearchlightPanelScreen` + `SearchlightPanel.vue`。识别到 `beam.laser()` 时，光束参数卡里的
   张角下拉替换为「固定细平行光束，无张角。」；俯仰 13 档、射程、亮度照常。面板固定 512×288，
   不再按型号改宽高/行数；`SearchlightUi.panelTitle` 返回「激光灯控制」。
   俯仰仍发 `airport.ui 17..29`，射程/亮度仍走共享总线。灯光参数复制器对激光灯按大灯 1.3× 13 档处理
   （复制/粘贴的张角字段对激光灯没有视觉效果）。

## 3. 开关、光影与没装模组

- L 面板「光束灯」开关（`RenderSettings.isSearchlightEnabled()`）同时控制激光光束；
  关掉后激光灯只剩灯体，与没装模组时一致。
- Iris 开了 shaderpack 时与光束灯一样改用原版 `entity_translucent_emissive`，阴影 pass 跳过。
- 没装模组的玩家只看到扁灯箱、细灯弓和小白石英灯孔；数据包不依赖客户端。

## 4. 版本配套与已验证

- 客户端 **26.12.30+** 需要数据包 **26.46.0+**；旧客户端（<=26.12.29）只认识大灯共用灯罩的
  quartz + 大灯 scale，看到新激光灯不会画光束。
- 历史实机（2026-12-24，隔离客户端 26.12.30 + HiOre 26.56.79 + 测试服 26.45.0；26.46.0 只做离线检查）
  独立 13 件外观（黑色单底板/灰色混凝土 4px 灯弓/扁长灯箱/内嵌小灯孔）、地面/吊装、16 档 yaw 16/16、13 档俯仰（p90）、
  白墙截断、激光灯面板 6 行无张角；
  大光束灯面板 7 行回归正常。
- 当前 UI：客户端 27.1.4（HiOre 2.0 26.74.100）为深海军蓝底板 / 淡黄色强调侧栏布局，固定页标题
  「灯具控制」+ 副标题「激光灯控制」；右卡确认无张角下拉、显示「固定细平行光束，无张角。」，
  13 档俯仰/射程/亮度仍可调。证据 `../../docs/evidence/2027-01-01-lights-ui-redesign.md`；
  早期 26.12.32 Modern 布局见 `../../docs/evidence/2026-12-30-hiore2-vue-ui.md`。
