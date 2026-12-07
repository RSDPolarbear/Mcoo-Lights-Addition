# 2026-12-08 新增 14 号跑道警戒灯（26.9.0）

> **后续变更**：26.10.0 把灯头改成**两个黄灯**并加交替闪、整体压扁（总高 0.25→0.125），
> 见 `docs/evidence/2026-12-08-guard-blink.md`。本文保留 26.9.0 当时的件表作为历史基线。

> 版本：26.9.0；目标 MC 26.2。
> 关联：`REQUIREMENTS.md` §3.5 / D17、`docs/DISPLAY-RENDERING.md` §4.4、`tools/gen_guard.py`。

---

## 1. 需求

用户要一盏「跑道警戒灯」：**黄黑底座 + 红/黄灯头**，放在**地面朝上的展示框**里，和 1–11 号同一套放置/回收方式。
属于机场灯光序列，13 号（公路-机动车灯红）保持冻结不动。

## 2. 件表（全原版方块，5 件 + 1 交互箱）

r0 基准朝向（长边沿 X）：

| 件 | 方块 | 尺寸 S（格） | 件心 C（格） | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| 警示条 左 | `black_concrete` | 0.25 × 0.125 × 0.375 | (0.25, 0.0625, 0.5) | 贴地 |
| 警示条 中 | `yellow_concrete` | 0.25 × 0.125 × 0.375 | (0.5, 0.0625, 0.5) | 贴地 |
| 警示条 右 | `black_concrete` | 0.25 × 0.125 × 0.375 | (0.75, 0.0625, 0.5) | 贴地 |
| 红灯头 | `red_concrete` | 0.1875 × 0.125 × 0.1875 | (0.3125, 0.1875, 0.5) | `brightness` 全亮 |
| 黄灯头 | `yellow_concrete` | 0.1875 × 0.125 × 0.1875 | (0.6875, 0.1875, 0.5) | `brightness` 全亮 |

- 整灯包围盒 **0.75 × 0.25 × 0.375**；四朝向都在 0..1 格内 → 回收半径沿用普通灯 **0.2 格**。
- 灯体 3 件带 `airport_src_glow` / `airport_src_plain` 两套（回收时决定返还普通框还是发光框）；
  两个灯头带 `airport_light_guard`（回收时按它返还 `跑道警戒灯` 纸）。

## 3. 四朝向推导（铁律四）

不靠 `left_rotation` 糊，直接把件转过去：

- 绕方块竖直中轴 `(0.5, 0.5)` 旋转 90° 整数倍：`C' = center + R(a)·(C − center)`，
  `R(a) = [[cos a, sin a], [−sin a, cos a]]`（作用在 (x,z) 上）。
- 角度映射与端灯一致：`r0 → 0°`、`r90 → −90°`、`r180 → 180°`、`r270 → +90°`（`convert_guard` 的 yaw 分档同 `convert_end_red`）。
- 轴对齐长方体转 90° 仍是轴对齐长方体，所以 r90/r270 只要交换 S 的 X/Z：`S' = (S_z, S_y, S_x)`；
  四朝向 `left_rotation` 全部是单位四元数，`T = C' − S'/2`。
- 自检（`python tools/gen_guard.py --check`）：

```text
rot_  0: x[0.1250,0.8750] y[0.0000,0.2500] z[0.3125,0.6875]
rot_ 90: x[0.3125,0.6875] y[0.0000,0.2500] z[0.1250,0.8750]
rot_180: x[0.1250,0.8750] y[0.0000,0.2500] z[0.3125,0.6875]
rot_270: x[0.3125,0.6875] y[0.0000,0.2500] z[0.1250,0.8750]
件表自检通过：4 朝向 × (底座 3 件 + 灯头 2 件)，全部贴地且在 0..1 格内
```

- 生成量：灯体 3 件 × 2 种来源 × 4 朝向 = **24 条**，灯头 2 件 × 4 朝向 = **8 条**，共 32 条 summon 写进 `convert_now.mcfunction`。

## 4. 接线

| 位置 | 改动 |
| :--- | :--- |
| `convert_frame.mcfunction` | 新增 `跑道警戒灯` 两行名字匹配（纯字符串 / 文本组件两种存法） |
| `convert_guard.mcfunction` | 新增：yaw 分档 → `airport_rot_*` → 打 `airport_kind_guard` + `airport_light_guard` → `function airport:convert_now` |
| `convert_now.mcfunction` | 灯体段接在端灯后面、灯头段接在端灯灯罩后面（`tools/gen_guard.py --write` 生成） |
| `take_lamp_corner.mcfunction` | 新增 `airport_light_guard` → `give 跑道警戒灯 纸 1` |
| 回收半径 | 沿用普通灯 0.2（件全在方块角、都在本格内） |

墙面框（`convert_frame_wall`）**不**处理这个名字：警戒灯只支持地面朝上框，天花板/墙面框保持原样、不吞纸。

## 5. 实机验证（测试服 `world-clean`，端口 25566）

```text
# 1) 转换：summon 地面框（纸=跑道警戒灯）→ 下一 tick
#body 3   #head 2   #interaction 1   #frame 0
#   灯体 Tags: ["airport_body","airport_rot_0","airport_lamp","airport_src_plain"]
#   灯体 transformation: translation [0.125,0,0.3125] scale [0.25,0.125,0.375]（与件表一致）
#   灯头 transformation.scale: [0.1875,0.125,0.1875]

# 2) 回收：走真实入口 take_lamp_floor（玩家 = @s，交互箱中心）
clear 前：纸 0 / item_frame 0
execute as RSDPolarbear positioned 301.5 100 300.5 run function airport:take_lamp_floor
clear 后：纸 1 / item_frame 1；现场 airport_lamp 实体 0
```

- 探针区域（`300,100,300` 一带）已清理，`forceload` 已解除，探针给玩家的 1 纸 + 1 框已收回。
- **坑**：`execute positioned 300 100 300` 会被块中心校正到 `300.5 100 300.5`，手测 `distance=..0.2` 选择器时会误判"没删掉"；
  真实回收入口内部先 `align xyz`，所以不受影响（`docs/NEW-SESSION.md` 已知坑 #2）。

**未覆盖**：四朝向在不同玩家 yaw 下的观感（受无人/固定 yaw 限制）与相邻两格回收隔离，留 T1 实机验收。
