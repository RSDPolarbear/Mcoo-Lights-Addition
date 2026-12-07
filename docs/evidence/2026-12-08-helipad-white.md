# 2026-12-08 绿色/白色直升机坪灯（17 改名 + 18 新增，26.12.0）

> 版本：26.12.0；目标 MC 26.2。
> 关联：`REQUIREMENTS.md` §3.1 / §3.8 / D19、`docs/DISPLAY-RENDERING.md` §4.7、`tools/gen_extra_lamps.py`。

---

## 1. 需求

用户要求：把现有 `直升机坪灯` 改名为 **`绿色直升机坪灯`**，并新增一盏 **`白色直升机坪灯`**（模型一样，只换灯罩颜色）。

## 2. 实现

| 项 | 17 绿色 | 18 白色 |
| :--- | :--- | :--- |
| 纸名 | `绿色直升机坪灯` | `白色直升机坪灯` |
| 转换函数 | `convert_helipad` | `convert_helipad_white` |
| kind 标签 | `airport_kind_helipad` | `airport_kind_helipad_white` |
| 回收灯罩标签 | `airport_light_helipad` | `airport_light_helipad_white` |
| 灯罩方块 | `lime_concrete` | `white_concrete` |
| 几何 | 底座 0.25²×0.03125 + 灯罩 0.1875²×0.0625 | **完全相同** |

- 两盏都由 `gen_extra_lamps.py` 生成（件表里只是灯罩方块不同），实体数各 2 + 1 交互箱，回收 0.2；
- 回收：`take_lamp_corner` 按灯罩标签分别返还对应纸（两行 give）。

**破坏性变更**：纸名是外部契约，`直升机坪灯` 这个旧名字**不再转换**。世界里已经摆着的旧坪灯仍是完整实体，
但回收时会返还**新名字**（绿色）的纸；玩家手里旧名字的纸需要重新改名。

## 3. 验证（测试服 `world-clean`）

```text
# 各放 1 个框
绿色坪灯：airport_light_helipad       计数 1
白色坪灯：airport_light_helipad_white 计数 1，block_state = minecraft:white_concrete

# 回收（真实入口 take_lamp_floor）
绿色直升机坪灯 纸 1 ✓
白色直升机坪灯 纸 1 ✓
两处 airport_lamp 实体都归 0 ✓
```

- 探针现场已清理、`forceload` 已解除，探针给玩家的 2 纸 + 2 框已收回；
- `build.py` 五项校验通过（回收标签校验覆盖了新增的 `airport_light_helipad_white`）。
