# 探照灯客户端光束契约（25 号）

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 25 号探照灯的识别/渲染契约。
> 数据包侧规格：`../../REQUIREMENTS.md` §3.14；渲染推导：`../../docs/DISPLAY-RENDERING.md` §4.13。
> 状态：26.25.0 实机可用；**自建无雾 `position_color` 管线已实机确认**（2026-12-09，D46）。

## 1. 数据包提供什么

25 号探照灯 = 5 个 `block_display` + 2 个 `interaction`。客户端只认**灯罩**这一件：

| 字段 | 值 | 用途 |
| :--- | :--- | :--- |
| `block_state` | `minecraft:yellow_concrete` | 识别 |
| `transformation.scale` | ≈ `(0.3125, 0.3125, 0.0625)`（容差 0.01） | 识别（与其它黄灯罩区分） |
| `transformation.left_rotation` | 俯仰（上仰 15° / 持平 / 下压 15°）× 水平 16 档的合成四元数 | 光束方向：局部 **−Z** 为灯面法线（26.26.0 起含俯仰） |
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
| render type | **自建无雾管线**：`mcoo_lights:pipeline/searchlight_beam` → `RenderType.create("mcoo_lights_searchlight_beam", …)` |
| shader | 自带 `mcoo_lights:core/searchlight_beam`（等价原版 `core/position_color`：无雾、无光照、不采样贴图） |
| bind group / 顶点格式 | `BindGroupLayouts.MATRICES_PROJECTION` / `DefaultVertexFormat.POSITION_COLOR`（只写 Position + Color） |
| 混合 / 深度 | `BlendFunction.TRANSLUCENT`；`DepthStencilState(GREATER_THAN_OR_EQUAL, false)`（**26.2 是 reverse-Z**，写成 `LESS_THAN_OR_EQUAL` 会整条不可见） |
| 回退 | 管线/登记/创建任一步失败 → `RenderTypes.entityTranslucent(textures/particle/flash.png)`（有雾有光照，发灰） |
| 几何 | 顶点在灯罩内 `BEAM_START = −0.5` 格，向 30 格处张开 |
| 层 | 3 层锥面：半径系数 `1.00 / 0.78 / 0.55` |
| alpha | 灯口 `0.10 / 0.12 / 0.14`，圆周 `0`（中心亮、边缘透明） |
| 颜色 | 纯白 `(1, 1, 1)`（无光照调制，比 entityTranslucent 更白） |
| 拓扑 | 每段 4 顶点（退化四边形 → 一个三角形），沿 32 段圆周 |

自建管线必须在客户端 init 里用 `RenderPipelinesInvoker`（`@Invoker("register")`）登记进
`RenderPipelines.PIPELINES_BY_LOCATION`；`ShaderManager` 只给登记过的管线编译 program，
不登记 = 提交了也画不出来。细节与踩坑见 `../../docs/evidence/2026-12-09-searchlight-custom-pipeline.md`。

调试开关（仅开发）：`-Dmcoo.searchlight.custom=false` 强制走回退；`-Dmcoo.searchlight.alpha=N` 把灯口 alpha 乘 N。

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
| 俯仰档（26.26.0，上仰/持平/下压） | **不用同步**：俯仰只是灯罩 `left_rotation` 变了，光束方向/剔除盒都从 `transformation` 现算 |

## 5. 已决实验（2026-12-09）

自建**无雾**管线（追求更白更透）已实机可用：自带 `core/searchlight_beam` shader + `MATRICES_PROJECTION` +
`POSITION_COLOR`，并在客户端 init 登记进 `RenderPipelines`。两个关键坑：
**① 26.2 是 reverse-Z（深度比较必须 `GREATER_THAN_OR_EQUAL`）；② 自建管线不登记就没有 program，画不出来。**
证据：`../../docs/evidence/2026-12-09-searchlight-custom-pipeline.md`。

> **面板可调（26.26.0）**：射程 10..100 格（无极，默认 **50**）、张角 15/30/45/60°（外锥全角，四档，默认 **45°**）在面板里用滑条调，**按每盏灯的方块位置分别存**（客户端 `config/mcoo_lights_beam.txt`），SearchlightCone.setBeam(length, angleDeg) 改静态参数；远端半径 = 	an(半角) ×（射程 + 0.5），三层系数仍是 1.00 / 0.78 / 0.55。这两个是**纯客户端观感参数**（只影响本机渲染），不写进灯、不同步给别人。
