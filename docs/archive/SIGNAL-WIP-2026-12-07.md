> **归档说明（2026-12-07）**：这是信号灯做到一半时的原始记录，保留仅作历史参考。
> 当时的「未解决」问题已解决，现行实现见 `docs/SIGNAL-LAMP.md` 与 `docs/DISPLAY-RENDERING.md`。
# 信号灯当前实验状态（未完成）

> 记录时间：2026-12-07
> 状态：**实验性，未提交，未发布**。已发布的 v26.2.2 不受影响。

## 已完成

- `公路-机动车灯红` 一种纸可用（item_display 方案）
- 模型：`resourcepack/assets/airport/models/item/item_vehicle_red.json`
  - 外壳 x -8.8~8.8、y -3.6~3.6、z -1.5~1.5（以原点为中心）
  - 红灯罩在 x=+5.6，其余两个灭灯
- 物品分派：`assets/minecraft/items/paper.json`，CMD=20 → 该模型
- 转换：`convert_sig1` + `convert_frame_wall` + tick 墙面扫描 + `take_lamp_corner` 回收

## 已验证

- **朝北（Facing 2）完全正确**：
  `translation [0.99375, 1.0, 1.386]`、`left_rotation [0,1,0,0]`
- 朝南（Facing 3）正确：
  `translation [0.00625, 1.0, -0.386]`、旋转 0°

## 未解决

- 东/西（Facing 4/5）反复调不准：
  - 当前尝试值：西 `[0.49375,1,0.114]`、东 `[0.50625,1,0.886]`
  - 问题：旋转 90° 后模型的空间偏移方向推导错误

## 建议的下次做法

1. **数学推导**：把北向的偏移当作"局部偏移向量"，用旋转矩阵 R 统一变换：
   ```
   T_facing = C + R·(T_north − C)，C=(0.5,0.5,0.5)
   ```
   而不是手工对调 x/z。
2. **或者**回到 block_display（位置、朝向已在游戏里验证正确），颜色烘焙进 3 个外壳模型，占 3 个档位（端灯已腾出 4 个）。
3. 也可以先只做朝北/朝南（已验证），东西向以后再说。

## 相关文件

- `/datapack/data/airport/function/convert_now.mcfunction`（第 X 段：airport_signal_v1）
- `/datapack/data/airport/function/convert_sig1.mcfunction`
- `/datapack/data/airport/function/convert_frame_wall.mcfunction`
- `/resourcepack/assets/minecraft/items/paper.json`
- `/resourcepack/assets/airport/models/item/item_vehicle_red.json`
