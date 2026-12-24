# 激光灯客户端光束契约（26 号，客户端 26.12.28 / 数据包 26.39.0）

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 26 号激光灯的识别/渲染契约。
> 数据包规格：`../../REQUIREMENTS.md` §3.16、D74；渲染推导：`../../docs/DISPLAY-RENDERING.md` §4.14。
> 状态：本地构建实机通过（2026-12-24）；证据 `../../docs/evidence/2026-12-24-laser-lamp.md`。

## 1. 数据包提供什么

26 号激光灯（纸名 `激光灯`）= **6 件 `block_display` + 1 个普通灯 0.5×0.5 `interaction` 箱**；
客户端只认**灯罩**这一件：

| 字段 | 值 | 用途 |
| :--- | :--- | :--- |
| `block_state` | `minecraft:red_stained_glass` | 识别（红染色玻璃，与所有其它灯罩区分） |
| `transformation.scale` | `(0.1875, 0.1875, 0.06)`（容差 0.01） | 识别（唯一尺寸，不参与模型缩放分档） |
| `transformation.left_rotation` | 16 档水平旋转四元数（无俯仰） | 光束方向：局部 **−Z** 为灯面法线 |
| `transformation.translation` | 方块角到灯罩的偏移 | 光束起点 = `translation + R·(scale/2)` |
| `brightness` | `{block:15,sky:15}` | 灯罩常亮（客户端 `>=10` 才画） |

灯罩实体位置固定在**方块角**；16 档映射与 25 号光束灯相同（index 0 = 南，玩家 yaw 中心 i×22.5°），
但激光灯只支持地面框（`Facing:1`），没有吊装/俯仰。交互箱是 `convert_now` 末尾的普通灯全局箱
（格子中心、0.5×0.5、`airport_lamp`），不参与客户端识别。

## 2. 客户端做什么

与光束灯**共用** `SearchlightCone` 的渲染链和 `DisplayRendererExtractMixin` /
`DisplaySubmitMixin` / `DisplayCullingMixin`，只在提取与参数上分派：

1. `SearchlightCone.extract` 先匹配 `red_stained_glass` + scale `(0.1875,0.1875,0.06)`，
   命中则返回 `BeamState(..., laser=true)`；其它光束灯仍按黄混凝土 / 白染色玻璃 + 1.0×/0.5×/1.3× 识别。
2. 参数固定：**0.8° 全角 / 100 格 / 100% 亮度**（`SearchlightCone.LASER_*`），不读共享总线；
   `effectiveConfig` 对激光灯直接返回 `LASER_CONFIG`。
3. 渲染：仍是 3 层锥面 + 自建无雾 `position_color` 管线 / Iris 回退；颜色 `0xFF3030`（红），
   灯口 alpha `0.45 / 0.60 / 0.80`；顶点从灯罩中心直接射出（后缩量 0，不像光束灯那样退到灯罩后方）。
4. 遮挡/玻璃：`BeamOcclusion` 用同一套 `effectiveConfig` 做射线裁剪与玻璃透光/染色；
   因为 0.8° 很窄，32 条射线几乎等价于一条细光柱，但缓存/更新/剔除逻辑完全复用。
5. **不做**面板、开关、张角/射程/亮度/俯仰控制；不连共享总线（`airport_search_bus*`）。
   `SearchlightUi.isSearchlightBox` / `SearchlightPanelMixin` 明确排除激光灯（`!beam.laser()`），
   所以激光灯的普通 0.5×0.5 箱不会误弹光束灯面板；`SearchlightCopyTool` 同样忽略激光灯。

## 3. 开关与光影

- L 面板的「光束灯」开关（`RenderSettings.isSearchlightEnabled()`）同时控制激光光束；
  关掉后激光灯只剩灯体，与没装模组时一致。
- Iris 开了 shaderpack 时与光束灯一样改用原版 `entity_translucent_emissive`，阴影 pass 跳过。
- 没装模组的玩家只看到灯体和红玻璃灯罩；数据包不依赖客户端。

## 4. 版本配套与已验证

- 客户端 **26.12.28+** 需要数据包 **26.39.0+**；旧客户端（<=26.12.27）看到激光灯灯体但不会画光束
  （不会把 `red_stained_glass` 误认成光束灯灯罩）。
- 实机（2026-12-24，隔离客户端 26.12.28 + HiOre 26.56.79 + 测试服 26.39.0）：
  单盏激光灯白色墙前 100 格红光被墙截断；三盏并排同向光束一致；普通右键不弹面板；
  光束灯面板右键回归正常（`screen host attached to SearchlightPanelScreen`）。
