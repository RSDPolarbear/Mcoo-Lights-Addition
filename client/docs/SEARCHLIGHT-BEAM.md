# 探照灯客户端光束契约

> 本文是 `client/` 与 **Mcoo-Lights-Addition** 数据包之间关于 25 号探照灯的识别/渲染契约。
> 数据包侧规格：`../../REQUIREMENTS.md` §3.14；渲染推导：`../../docs/DISPLAY-RENDERING.md` §4.13。

## 1. 数据包提供什么

25 号探照灯 = 5 个 `block_display` + 2 个 `interaction`。客户端只认**灯罩**这一件：

| 字段 | 值 | 用途 |
| :--- | :--- | :--- |
| `block_state` | `minecraft:yellow_concrete` | 识别 |
| `transformation.scale` | `≈ (0.3125, 0.3125, 0.0625)`（容差 0.01） | 识别（与其他黄灯罩区分） |
| `transformation.left_rotation` | 俯仰 15° × 水平 16 档的合成四元数 | 光束方向：局部 **−Z** 为灯面法线 |
| `transformation.translation` | 方块角到灯罩的偏移 | 光束起点 |
| `brightness` | 开 = 15 / 关 = 2 | 开/关状态（服务端 `data merge` 后客户端同步） |

灯罩实体位置固定在**方块角**，世界坐标 = `pos + translation + R·(scale/2)`。

## 2. 客户端做什么

`dev.mcoo.lights.client.SearchlightBeam`：

1. 每 10 tick 在玩家周围 96 格扫描 `Display.BlockDisplay`，按 §1 条件缓存灯罩；
2. 每 2 tick 对每盏**开着**（`Brightness.unpack(brightnessOverride).block() >= 10`）的灯撒粒子：
   - 灯口 2 颗 `end_rod`；
   - 沿灯面方向 30 格，9 个 `dust`（暖白 `0xFFF2D0`，scale 0.7 → 2.2，锥形半径 `0.05 + 0.03·d`）；
   - 用 `addAlwaysVisibleParticle`，不受客户端粒子距离裁剪影响。
3. 首次撒出时打一条日志 `探照灯客户端光束已激活（30 格）`（便于验收）。

数据包自己的 11.2 格服务端粒子**保留**：没装模组的玩家仍能看到短光束。

## 3. 约束

- 只用客户端同步得到的数据（`Tags` / 自定义 NBT / 计分板都拿不到）；
- 不改服务端、不发网络包；
- 关灯（`brightness` 2）时客户端不撒粒子；
- 扫描每 10 tick 一次、发射每 2 tick 一次；单盏约 11 颗粒子/2 tick。

## 4. 与数据包同步的改动

| 数据包改动 | 客户端需同步 |
| :--- | :--- |
| 灯罩尺寸 / 方块 | `LENS_SCALE_*` 与 `Blocks.CONCRETE.yellow()` |
| 开/关亮度档 | `ON_BLOCK_LIGHT` |
| 光束长度 / 粒子观感 | `BEAM_LENGTH` / `STEPS` / `DUST_COLOR` |
| 灯面方向语义（局部 −Z） | 不改；若改朝向约定必须同步 |
