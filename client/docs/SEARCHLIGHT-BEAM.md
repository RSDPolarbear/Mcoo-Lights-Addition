# 探照灯客户端光束契约（25 号）

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 25 号探照灯的识别/渲染契约。
> 数据包侧规格：`../../REQUIREMENTS.md` §3.14；渲染推导：`../../docs/DISPLAY-RENDERING.md` §4.13。
> 状态：26.25.0 实机可用；**自建无雾 `position_color` 管线已实机确认**（2026-12-09，D46）。
> 26.26.0：射程/张角改成**按灯存客户端配置**，并加了**残留条目清理**（见 §2.1）。
> 客户端 26.12.11：光柱**被方块截断**（CPU 射线裁剪，见 §2.3）。
> 客户端 26.12.12：玻璃/玻璃板**透光**、染色玻璃给光柱**染色**（遮光玻璃仍挡，见 §2.3）。
> 客户端 26.12.14：**光束精度六档 16/24/32/48/64/128**（L 面板「探照灯」）；默认射程 **100**、上限 **200**
> （每灯配置，见 §2.1）；遮挡计算范围随射程上限扩到 **208 格**。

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

> **地面 / 吊装两种安装方式客户端不用区分**（数据包 26.27.0，D54）：吊装灯罩只是 `transformation` 不同
> （底座贴天花板、灯头朝下），光束起点/方向照旧从 `transformation` 现算；交互箱尺寸不变（0.5×0.25），面板照常识别。

## 2. 客户端做什么

`dev.mcoo.lights.client.SearchlightCone` + 3 个 mixin：

1. `DisplayRendererExtractMixin`：展示实体提取渲染状态时调用 `SearchlightCone.extract(display)`，
   把 `BeamState(origin, direction, on)` 存进 `DisplayEntityRenderState` 的 `@Unique` 字段（`DisplayEntityRenderStateMixin`）。
2. `DisplaySubmitMixin`：`DisplayRenderer#submit` 末尾调用 `SearchlightCone.submit(...)`，
   用 `SubmitNodeCollector#submitCustomGeometry` 提交锥面三角形。
3. `DisplayCullingMixin`：把灯罩的剔除包围盒扩成"整条光束 + 4.5 格余量"（**世界坐标**），
   否则灯离开视锥实体被剔除、光束跟着消失。

光束长度：`BeamOcclusion`（每 4 tick 一次 CPU 射线）给出每个扇区的可画长度，`emitCone` 按扇区收口
（见 §2.3）；没有遮挡数据时每个扇区都走满射程。

渲染参数（26.25.0 实机确认）：

| 参数 | 值 |
| :--- | :--- |
| render type | **自建无雾管线**：`mcoo_lights:pipeline/searchlight_beam` → `RenderType.create("mcoo_lights_searchlight_beam", …)` |
| shader | 自带 `mcoo_lights:core/searchlight_beam`（等价原版 `core/position_color`：无雾、无光照、不采样贴图） |
| bind group / 顶点格式 | `BindGroupLayouts.MATRICES_PROJECTION` / `DefaultVertexFormat.POSITION_COLOR`（只写 Position + Color） |
| 混合 / 深度 | `BlendFunction.TRANSLUCENT`；`DepthStencilState(GREATER_THAN_OR_EQUAL, false)`（**26.2 是 reverse-Z**，写成 `LESS_THAN_OR_EQUAL` 会整条不可见） |
| 回退 | 管线/登记/创建任一步失败 → `RenderTypes.entityTranslucent(textures/particle/flash.png)`（有雾有光照，发灰） |
| 几何 | 顶点在灯罩内 `BEAM_START = −0.5` 格，向配置的射程（默认 100 格，可调 10..200）处张开 |
| 层 | 3 层锥面：半径系数 `1.00 / 0.88 / 0.74` |
| alpha | 灯口 `0.10 / 0.11 / 0.12`，圆周 `0`（中心亮、边缘透明） |
| 颜色 | 纯白 `(1, 1, 1)`（无光照调制，比 entityTranslucent 更白） |
| 拓扑 | 每段 4 顶点（退化四边形 → 一个三角形），沿 **N 段**圆周（N = 光束精度，默认 32，六档 16..128） |

自建管线必须在客户端 init 里用 `RenderPipelinesInvoker`（`@Invoker("register")`）登记进
`RenderPipelines.PIPELINES_BY_LOCATION`；`ShaderManager` 只给登记过的管线编译 program，
不登记 = 提交了也画不出来。细节与踩坑见 `../../docs/evidence/2026-12-09-searchlight-custom-pipeline.md`。

调试开关（仅开发）：`-Dmcoo.searchlight.custom=false` 强制走回退；`-Dmcoo.searchlight.alpha=N` 把灯口 alpha 乘 N。

开关：`Brightness.unpack(brightnessOverride).block() >= 10` 才画；关灯不画。

### 2.1 每灯射程/张角（客户端配置）与残留清理

射程 10..200 格（无极，默认 **100**）、张角 15/30/45/60°（外锥全角，默认 **45°**）在 HiOre 面板里调，
**按每盏灯的方块坐标**存在客户端 `config/mcoo_lights_beam.txt`（每行 `x y z 射程 张角`，
按坐标排序、坏行跳过）。只影响本机渲染，不同步给别人，也不写进灯。
**旧存档/旧配置不迁移**：文件里已显式写着的射程（例如之前手调的 50）保持原值；只有"没配过"的灯
按新默认 100 算。

存储与清理在 `BeamConfigStore`：

| 触发 | 行为 |
| :--- | :--- |
| 面板打开（`SearchlightPanelScreen.init`） | 校验当前这盏灯：同格没有灯罩 → 立即删条目 + 落盘 |
| 客户端 tick（`MinecraftTickMixin` → `Minecraft#tick` TAIL） | 每 **3 秒**扫一遍条目：只查**玩家 64 格内**且 `Level#isLoaded` 的坐标；**连续 2 次**找不到灯罩才删，删后立即 `save()` |
| 远处 / 未加载 | 跳过并清零缺失计数；**绝不为校验加载区块** |
| 面板调参 `set()` | 写内存 + 清计数 + 立即落盘 |

判定"这里还有没有灯罩"来自本文 §1 的客户端可见特征（`yellow_concrete` + `scale` +
`blockPosition()` 相等），**不是**读实体 Tag——客户端拿不到 `airport_search_head`。

tick 钩子不依赖 Fabric API：直接 Mixin 注入 `Minecraft#tick()V` 的 TAIL。

已知边界：key 只有坐标（多世界/服务器同坐标会共用）；回收后 2~6 秒窗口内立刻在同坐标放新灯，
条目还没删完，仍可能继承旧值。

### 2.2 Iris 光影兼容

**现象**：开 shaderpack 后日志报 `Missing program mcoo_lights:pipeline/searchlight_beam in override list`，
光束不画（近看只剩半透明块）；shadow pass 里也会报同一条。

**根因**：自建管线不在任何 shaderpack 的 program 映射表里，Iris 找不到对应 program。

**处理**（`IrisCompat`，反射 Iris API v0，不硬依赖）：

| 情况 | 行为 |
| :--- | :--- |
| Iris `isShaderPackInUse()` = true | 改用原版 `RenderTypes.entityTranslucentEmissive(flash.png, false)`（`minecraft:pipeline/entity_translucent_emissive`，自发光、shaderpack 认识，Complementary 会给 bloom） |
| Iris `isRenderingShadowPass()` = true | **跳过**光束提交（不投影，也不在阴影 pass 里找 program） |
| 没开光影 / 没装 Iris / API 不可用 | 原自建无雾管线（不变），失败仍回退 `entityTranslucent` |

`renderType()` 每帧判断，运行中开关光影下一帧即切换；光影回退只提示一次日志。
顶点写入按 `customActive` 决定是否补 UV/overlay/光照/法线——光影模式走原版管线，必须补全
（`entity_translucent_emissive` 的顶点格式与 `entityTranslucent` 相同）。

实测（26.26.0）：ComplementaryReimagined r5.10 + EuphoriaPatches 1.11.2 下 4 道光柱正常；
关光影仍走自建管线。证据 `../../docs/evidence/2026-12-10-searchlight-iris-shaders.md`。

### 2.3 方块遮挡 + 玻璃透光/染色（客户端 26.12.12）

**问题**：深度测试只保证"不画在墙里"，锥面仍会沿射程延伸（默认 100 格），墙后/侧面看就是"穿墙"。
**做法**：沿锥面射线找第一个**挡住光**的方块，逐扇区缩短锥面；可透光玻璃不算挡，穿过时记下染色
（纯客户端，服务器零开销）。

实现 `client/.../client/BeamOcclusion.java` + `SearchlightCone.emitCone` 的分段锥面：

| 项 | 值 |
| :--- | :--- |
| 更新 | `MinecraftTickMixin` → `BeamOcclusion.tick`，每 **4 tick（0.2s）** |
| 范围 | 玩家 **208 格**内、开着（`brightness >= 10`）的灯（`MAX_RANGE 200 + 8`，覆盖最大射程） |
| 采样 | 沿锥面圆周 **N 个方向**（N = `SearchlightCone.segments()` = L 面板「光束精度」，默认 32，六档 16/24/32/48/64/128；与渲染共用 `SearchlightCone#radials`）；从灯口世界坐标 `ClientLevel.clip(ClipContext.Block.COLLIDER, Fluid.NONE, CollisionContext.empty())` |
| 透光玻璃 | `minecraft:glass` / `*_stained_glass` / `glass_pane` / `*_stained_glass_pane`（**命名空间 `minecraft`**）：命中后记交点、从该方块外继续 clip；**`tinted_glass`（遮光玻璃）不算，照常挡住** |
| 染色 | 染色玻璃按 `DyeColor#getTextureDiffuseColor` 取色、拉满亮度（最大通道 = 255）后 RGB 相乘；多层玻璃颜色相乘 |
| 长度 | 穿过所有透光玻璃后第一个不透光方块的距离 × `(方向·轴)`，钳在 `[0, 射程]`；没命中 = 射程 |
| 缓存 | `pos → Sector[N]`（轴向长度 + 玻璃交界面 + 每段颜色，`ConcurrentHashMap`，发布后只读）；射程/张角/段数变了就作废，灯灭/离开 208 格删条目 |
| 画 | 每个扇区按交界面切成几段：玻璃前白色、过后乘玻璃颜色；`rim = origin + axis*t + radial*tan(半角)*(t+0.5)`，三层共用同一组分段；没有遮挡数据时与 26.26.0 几何完全一致 |
| 区块 | 只算 `level.isLoaded` 的灯；客户端空区块读作空气，**不加载区块** |
| 调试 | `-Dmcoo.searchlight.occlusion=false` 关闭遮挡与玻璃透光（A/B）；`-Dmcoo.searchlight.occlusion.debug=true` 每次重算打一条耗时日志 |

限制：
1. `Block.COLLIDER` + `Fluid.NONE` 只认**方块碰撞箱**：液体（水/岩浆，含流动）完全不参与、直接穿过；草丛/花等无碰撞的不挡；**玻璃按上面的白名单透光**，其它有碰撞的方块（树叶/栅栏/石头）照常挡；
2. 玻璃板是薄碰撞箱：斜着擦过板边、没真正与板面相交的射线不算穿过（光从板边绕过去），只有打在板上才染色；
3. 只采样本外围 N 条射线（默认 32；N 越小越省 CPU，但墙边截断越粗），锥体内部不开洞，细柱子只挡它所在的扇区；
4. 射线从灯口出发，与渲染半径公式相差 `tan(半角)×0.5` 格（默认约 0.2 格）；
5. 墙面变化最多滞后 0.2s；射程/张角/段数刚改完的 0~0.2s 按新参数满射程画；
6. 208 格外的灯不裁剪（保持满射程）；208 格内灯多时射线/扫描成本随之上升，当前每 4 tick 一次性重算。

实机证据：`../../docs/evidence/2026-12-10-searchlight-beam-occlusion.md`（同机位开/关墙、
侧面石板对比、光影开/关、服务端 `tick query` 6.1ms）；
玻璃透光/染色：`../../docs/evidence/2026-12-10-searchlight-glass-tint.md`。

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
| 光束长度 / 张角 / 浓度 | `BeamConfigStore.DEFAULT_RANGE`（默认 100，范围 10..200）/ `DEFAULT_ANGLE`（45°）与 `LAYERS` |
| 灯面方向语义（局部 −Z） | 不改；若改朝向约定必须同步 |
| 配置清理语义（面板校验 / 3 秒扫描 / 连续 2 次） | `BeamConfigStore` 的 `SCAN_INTERVAL_TICKS` / `SCAN_RADIUS` / `MISS_THRESHOLD` |
| 俯仰 7 档（26.26.0） | **不用同步**：俯仰只是灯罩 `left_rotation` 变了，光束方向/剔除盒都从 `transformation` 现算 |
| 方块遮挡语义（26.12.11 / 26.12.14） | `BeamOcclusion` 的 `UPDATE_INTERVAL_TICKS`（4）/ `LAMP_RADIUS`（208 = 最大射程 200 + 8）/ 采样方向数（= `SearchlightCone.segments()`，六档 16..128，默认 32）；数据包侧**没有对应逻辑**，纯客户端 |
| 玻璃透光/染色（26.12.12） | `BeamOcclusion` 的玻璃白名单（`glass` / `*_stained_glass` / `glass_pane` / `*_stained_glass_pane`，排除 `tinted_glass`）与染色算法（`DyeColor#getTextureDiffuseColor` + 拉满亮度 + RGB 相乘）；数据包侧同样没有逻辑 |

## 5. 已决实验（2026-12-09）

自建**无雾**管线（追求更白更透）已实机可用：自带 `core/searchlight_beam` shader + `MATRICES_PROJECTION` +
`POSITION_COLOR`，并在客户端 init 登记进 `RenderPipelines`。两个关键坑：
**① 26.2 是 reverse-Z（深度比较必须 `GREATER_THAN_OR_EQUAL`）；② 自建管线不登记就没有 program，画不出来。**
证据：`../../docs/evidence/2026-12-09-searchlight-custom-pipeline.md`。

> **面板可调（26.26.0 / 26.12.14）**：射程/张角走 `SearchlightCone.configFor(BlockPos)` / `setConfig(BlockPos, range, angleDeg)`，
> 实际存储在 `BeamConfigStore`（见 §2.1）；远端半径 = `tan(半角) × (射程 + 0.5)`。光束精度走
> `RenderSettings.setSegments(...)`（六档 16/24/32/48/64/128，L 键面板「探照灯」），会同时改渲染分段和
> 遮挡射线数并清空 `BeamOcclusion` 缓存。这些是**纯客户端观感参数**，只影响本机渲染，不写进灯、不同步给别人。
