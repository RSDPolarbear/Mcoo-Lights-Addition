# 探照灯客户端光束契约（25 号）

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 25 号探照灯的识别/渲染契约。
> 数据包侧规格：`../../REQUIREMENTS.md` §3.14；渲染推导：`../../docs/DISPLAY-RENDERING.md` §4.13。
> 状态：26.25.0 实机可用（entityTranslucent 版）；自建无雾管线实验在分支 `exp/searchlight-custom-pipeline`。

## 1. 数据包提供什么

25 号探照灯 = 5 个 `block_display` + 2 个 `interaction`。客户端只认**灯罩**这一件：

| 字段 | 值 | 用途 |
| :--- | :--- | :--- |
| `block_state` | `minecraft:yellow_concrete` | 识别 |
| `transformation.scale` | ≈ `(0.3125, 0.3125, 0.0625)`（容差 0.01） | 识别（与其它黄灯罩区分） |
| `transformation.left_rotation` | 仰角 15° × 水平 16 档的合成四元数 | 光束方向：局部 **−Z** 为灯面法线 |
| `transformation.translation` | 方块角到灯罩的偏移 | 光束起点 |
| `brightness` | 开 = 15 / 关 = 2 | 开/关状态（服务端 `data merge` 后客户端同步） |

灯罩实体位置固定在**方块角**，世界坐标 = `pos + translation + R·(scale/2)`。

## 2. 客户端做什么

`dev.mcoo.lights.client.SearchlightCone` + 3 个 mixin：

1. `DisplayRendererExtractMixin`：展示实体提取渲染状态时调用 `SearchlightCone.extract(display)`，
   把 `BeamState(origin, direction, on)` 存进 `DisplayEntityRenderState` 的 `@Unique` 字段（`DisplayEntityRenderStateMixin`）。
2. `DisplaySubmitMixin`：`DisplayRenderer#submit` 末尾调用 `SearchlightCone.submit(...)`，
   用 `SubmitNodeCollector#submitCustomGeometry` 提交锥面三角形。
3. `DisplayCullingMixin`：把灯罩的剔除包围盒扩成"整条光束 + 4.5 格余量"（**世界坐标**），
   否则灯离开视锥实体被剔除、光束跟着消失。

渲染参数（26.25.0 实机确认）：

| 参数 | 值 |
| :--- | :--- |
| render type | `RenderTypes.entityTranslucent(textures/particle/flash.png)`，UV 取中心 `(0.5,0.5)`（纯白），`OverlayTexture.NO_OVERLAY`，`0xF000F0` 全亮 |
| 几何 | 顶点在灯罩内 `BEAM_START = −0.5` 格，向 30 格处张开 |
| 层 | 3 层锥面：半径系数 `1.00 / 0.78 / 0.55` |
| alpha | 灯口 `0.10 / 0.12 / 0.14`，圆周 `0`（中心亮、边缘透明） |
| 颜色 | 纯白 `(1, 1, 1)` |
| 拓扑 | 每段 4 顶点（退化四边形 → 一个三角形），沿 32 段圆周 |

开关：`Brightness.unpack(brightnessOverride).block() >= 10` 才画；关灯不画。

## 3. 约束

- 只用客户端同步得到的数据（`Tags` / 自定义 NBT / 计分板都拿不到）；
- 不改服务端、不发网络包、不注册 registry；
- 没装模组的玩家：数据包已不再撒粒子（D45），只看得到灯体；
- 识别必须走每帧 `Display.BlockDisplay#blockRenderState()` 路径（与 PAPI 覆盖一致）。

## 4. 与数据包同步的改动

| 数据包改动 | 客户端需同步 |
| :--- | :--- |
| 灯罩尺寸 / 方块 | `LENS_SCALE_*` 与 `Blocks.CONCRETE.yellow()` |
| 开/关亮度档 | `ON_BLOCK_LIGHT` |
| 光束长度 / 张角 / 浓度 | `BEAM_LENGTH` / `END_RADIUS` / `LAYERS` |
| 灯面方向语义（局部 −Z） | 不改；若改朝向约定必须同步 |

## 5. 未决实验

自建**无雾** `core/position_color` 管线（追求更白更透）当前只能画出灯内一段，矩阵 bind group
（`DYNAMIC_TRANSFORMS` + `PROJECTION`）的最新修复尚未实机验证。
代码在分支 `exp/searchlight-custom-pipeline`，详见 `../../docs/evidence/2026-12-09-searchlight-custom-pipeline-wip.md`。
