# 2026-12-09 探照灯俯仰三档（26.26.0，D47）

## 需求

25 号探照灯原来固定 **+15° 仰角**，光束永远往天上打。用户要求"能往地上打"。
选择方案：**可交互的三档俯仰**（不是放置时的纸名变体）——后盖下方加一个小交互箱，
普通右键循环 **上仰 15° → 持平 → 下压 15°**（下压角与上仰同幅，用户指定）。

> 物理限制（已告知用户）：灯头离地约 0.45 格，下压 15° 的光束约 **1.7 格**就落到地面，
> 视觉上是灯脚前的一摊白色光斑，不是照远处的探照灯。

## 实现

姿态 = **16 水平档 × 3 俯仰档 = 48 套**（四元数 `q = qy(180° − i·22.5°) ⊗ qx(pitch)`）。

| 文件 | 作用 |
| :--- | :--- |
| `tools/gen_searchlight.py` | 单一事实源：件表 + 48 套姿态 + 下面全部生成物 |
| `convert_now.mcfunction` | 按 `airport_dir_*` 生成 5 件 + **3 个交互箱**（底座开关 / 灯头转向 / 后盖俯仰），放置默认俯仰 0（上仰 15°） |
| `search_rotate_at.mcfunction` | 转向映射表（16+3+1 行）：dir+1、pitch 不变；老灯自动补 `airport_pitch_0` |
| `search_pitch_at.mcfunction` | 俯仰映射表（16+3+1 行）：pitch+1、dir 不变 |
| `search_apply_pose.mcfunction` | **48 分支**集中落变换：3 个转动件 `data merge` + 俯仰箱 `tp` + 换 dir/pitch 标签 |
| `search_pickup_at.mcfunction` | 回收：按「固定偏移 + 当前姿态偏移」精确删 3 个箱子 |
| `search_pitch.mcfunction` | 后盖箱右键 → 找本灯灯罩 → `search_pitch_at` |
| `take_lamp_step.mcfunction` | 新增后盖箱分支（普通右键调俯仰，潜行仍是回收） |

为什么把 48 套变换集中到 `search_apply_pose`：否则「转向 × 俯仰」要各写 48 份变换
（约 2×3×48 条 `data merge`），函数体积翻倍且两处容易漂移；现在映射表只记 target，
落变换只有一份。

## 实机验证（测试服 25566，RCON）

新摆一盏灯在 `530,101,341`（dir_0 = 灯面朝 +Z/南）：

| 操作 | 结果 |
| :--- | :--- |
| 放置 | 灯罩 Tags 含 `airport_dir_0` + `airport_pitch_0`；俯仰箱 Pos = `(530.5, 101.2522, 341.2283)` = 方块角 + `(0.5, 0.2522, 0.2283)`，与生成器一致 |
| `search_pitch_at` ×1 | Tags → `airport_pitch_1`；灯罩 `left_rotation = [0,1,0,0]`（纯水平）；俯仰箱 → `(530.5, 101.325, 341.2188)` |
| `search_pitch_at` ×2 | Tags → `airport_pitch_2`；灯罩 `left_rotation = [0, 0.9914475, 0.13050626, 0]` → 灯面方向 `(0, −0.2588, 0.9659)` = **下压 15°**；俯仰箱 → `(530.5, 101.3978, 341.2283)` |
| 下压状态转向 | `search_rotate_at`：`dir_0 → dir_1`，`airport_pitch_2` **保留**（姿态表生效） |
| 回收 | 对后盖箱跑 `search_pickup`：本灯 3 个箱子全部删除，相邻老灯（`542,101,341`）的 2 个箱子**未受影响**（按方块角 + 姿态偏移精确删） |
| 老灯兼容 | `542,101,341`（26.25.0 摆，无 pitch 标签）跑 `search_rotate_at`：`dir_4 → dir_5` 且自动补 `airport_pitch_0`，转向不再断 |

**画面**：
- `docs/evidence/2026-12-09-searchlight-pitch-down.png`：下压档，灯头明显低头，白色光束打在地面上；
- `docs/evidence/2026-12-09-searchlight-pitch-down-side.png`：侧面看，光束在灯脚前落地。

客户端**零改动**：`client/SearchlightCone` 的光束方向一直取灯罩 `left_rotation` 的局部 −Z，
俯仰改了几何，光束自动跟着低头（自建无雾管线 + `DisplayCullingMixin` 不变）。

## 复现命令

```text
# 摆一盏新灯（Facing:1 = 地面框）
summon minecraft:item_frame 530 101 341 {Facing:1b,Item:{id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"探照灯"}}}
function airport:tick

# 俯仰循环（在灯罩上执行）
execute as @e[type=minecraft:block_display,tag=airport_light_search,tag=airport_dir_0,tag=airport_pitch_0] at @s run function airport:search_pitch_at
```

## 遗留

- 已摆放的 26.25.0 老灯**没有俯仰箱**（箱子是放置时生成的），只能回收重放才有下压档；
  但转向仍可用（自动补 `airport_pitch_0`）。
- 俯仰箱的点击判定沿用现有「视线前 2.5 格找最近交互箱」的粗机制；箱体在后盖下方，
  实测能选中（`take_lamp_step` 的 0.2 判别通过，生成器自检保证与灯头箱拉开 ≥0.25）。
