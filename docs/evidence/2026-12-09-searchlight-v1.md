# 2026-12-09 探照灯 v1（25 号，26.25.0）

## 目标

新增地面探照灯：16 档水平朝向 + 固定 15° 仰角，5 件全原版方块，服务端粒子光束；
先把"看得见"的版本落地，开关/转向/客户端光束留到 v2（D41）。

## 件表（`tools/gen_searchlight.py --check`）

16 个朝向逐个打印包围盒、灯面单位向量和光束起点，全部通过：

```text
朝向档数 16 × 22.5°，仰角 15.0°，件数 5
dir_0  x[0.2500,0.7500] y[0.0000,0.6958] z[0.1658,0.8423] 尺寸=0.500×0.696×0.676 灯面=(-0.00,0.26,0.97)
...
dir_15 x[0.2158,0.7842] y[0.0000,0.6958] z[0.1434,0.8760] 尺寸=0.568×0.696×0.733 灯面=(0.37,0.26,0.89)
件表自检通过：16 朝向 × 5 件，全部贴地且在 0..1 格内；光束 8 步 × 1.4 格 = 11.2 格
```

- 灯面方向 = `(0, sin15°, -cos15°)` 经 16 档 yaw 旋转；dir_0（南）为 `(0, 0.26, 0.97)`，dir_8（北）为 `(0, 0.26, -0.97)`；
- 最高点 0.6958，最宽 0.733，全部在 0..1 格内（回收半径 0.2 安全）。

## 转换实测（测试服 25566，RCON）

**用例 A：8 格内没有玩家**（frame 在 `500,100,300`，玩家在 500 格外）

```text
summon item_frame 500 100 300 {Facing:1b,Item:{...custom_name:"探照灯"}}
→ 1 tick 后：
  @e[tag=airport_lamp,distance=..1.5] 计数 = 6（5 展示 + 1 交互）
  灯罩 Tags = ["airport_search_head","airport_dir_0","airport_lamp","airport_lens","airport_light_search"]
  transformation.left_rotation = [0.0, 0.9914475, -0.13050626, 0.0]（15° 俯仰 + 0° 水平，模长 1）
```

**用例 B（第一次失败，修完 A 才通过）：frame 附近 500 格外无玩家时……**

第一次实现没有默认档：`airport_dir_*` 只在 `@p[distance=..8,y_rotation=...]` 命中时才加。
在 `45,-56,40` 放框时玩家已跑到 500 格外 → 一个档都没命中 → `convert_now` 仍然清空物品并
`kill` 框，**框和纸被吞、一盏灯都没生成**。修复：`convert_search` 先无条件 `tag @s add airport_dir_0`
（默认朝南），命中其它档时再移除默认档；8 格内没玩家也至少出一盏朝南的灯。

## 光束

`search_beam_one.mcfunction` 由生成器写死 16 档 × 10 条粒子命令（8 个 dust + 2 个 end_rod）；
`tick` 用独立假玩家 `#sb` 每 2 tick 调一次 `search_beam` → `@e[tag=airport_search_head]` 逐盏撒。
覆盖半径：每档 11.2 格（8 步 × 1.4），`force` 参数让远处玩家也能收到粒子包。

## 未验证 / 下一步

- **人眼视觉效果**（形状、亮度、粒子粗细、白天可见度）未做，等用户实机；
- 开关、原地转向、客户端长光束/动态光 = v2；
- 8 格内没玩家时的默认朝南属于兜底，正常游玩不会触发。

---

## v2 交互（同日追加：开关 / 转向 / 潜行回收）

### 实现

| 交互 | 入口 | 做法 |
| :--- | :--- | :--- |
| 开/关 | 底座箱 `0.5×0.25`（`airport_search_power`） | 灯罩 `airport_search_off` 标签 + `brightness` 15/2；光束按 `tag=!airport_search_off` 过滤 |
| 转向 | 灯头箱 `0.5×0.5`（`airport_search_aim`） | 水平 +22.5°，16 档循环；改灯箱/后盖/灯罩三件的 `transformation` |
| 回收 | 潜行 + 右键任一箱 | `predicate airport:is_sneaking`；`search_pickup` 按 y ±0.2499 精确删两个箱子，再走普通灯回收 |

### 踩到的两个坑（都已修）

1. **`execute at @e[...]` 不改 `@s`**：第一版 `search_toggle` / `search_rotate` 写成
   `execute at @e[tag=airport_search_head,...] run function ...`，函数里 `@s` 还是 RCON/玩家，
   标签和亮度全没动。改成 `execute as @e[...] at @s run function ...` 后正常。
2. **标签级联**：`search_rotate_at` 第一版按“删旧档→加新档”逐档写 16 个分支。
   删完旧档、加完新档后，**后面的分支立刻命中新标签**，于是 16 个分支一路转一圈、正好回到原档，
   表面看“完全没转”。改成三步：记 `airport_target_*` → 按 target 落三件 `transformation` →
   统一删旧 `airport_dir_*`、按 target 落新档、最后清 target。

### 实测（测试服 25566，RCON 直接调函数）

```text
# 开关
search_toggle → Tags 出现 airport_search_off，brightness {block:2,sky:2}
search_toggle → 标签消失，brightness {block:15,sky:15}

# 转向（在 500,100,300 的测试灯上）
rotate 1 次：airport_dir_0 → airport_dir_1，灯罩 left_rotation
             [0.0,0.9914475,-0.13050626,0]，灯箱同步为 dir_1 的四元数
再 rotate 15 次：回到 airport_dir_0，四元数与初始完全一致（16 档循环闭合）

# 回收路径
kill 测试灯后计数 0，无残留；两个箱子由 search_pickup 按精确 y 删除，不误伤邻灯
```

- 转换后实体数从 v1 的 **6**（5 展示 + 1 交互）变为 **7**（5 展示 + 2 交互）；
- 旧版本（v1）摆下的探照灯没有 `airport_search_rot` / 新箱子，**必须回收重放**才能用开关和转向。
