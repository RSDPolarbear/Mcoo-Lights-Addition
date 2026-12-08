# 公路-机动车灯红（信号灯）实现说明

> **26.4.0 起信号灯已改为混合方案**（3 个原版方块结构件 + 1 个 CMD 30 灯罩 + 交互箱），现行实现见 `docs/HYBRID-LAMP.md` 与 `docs/DISPLAY-RENDERING.md` §4；本文记录 26.3.0 单模型版，作历史基线保留。
> **26.13.0**：纸名改为 `机动车信号灯`，整灯 1.1 → **1.0** 格宽；**26.14.0** 三色灯罩 + 三色循环。现行规格见 `REQUIREMENTS.md` §3.4。
> 2026-12-07：东/西朝向已解决。之前 `SIGNAL-WIP.md` 里「未解决」的记录已归档到 `docs/archive/SIGNAL-WIP-2026-12-07.md`，仅作历史参考。
> 本文的计算已按 26.2 客户端源码核对（`DisplayRenderer$ItemDisplayRenderer`、`ItemTransform`、`FaceBakery`、`HangingEntity`）。

## 效果

- 纸用铁砧改名 `公路-机动车灯红`，放进**贴在墙上**的物品展示框（Facing 2/3/4/5）。
- 下一个 tick：框消失，原地出现一盏三灯罩信号灯；红灯罩自发光（`light_emission: 15`），外壳跟随环境光。
- 右键灯：还给纸 + 原来的展示框（普通框还普通框、发光框还发光框）。
- 天花板朝下的框（Facing 0）不转换。

## 结构

- **整灯只有 1 个 `item_display`**：item = `paper` + `custom_model_data {floats:[20]}` → `airport:item/item_vehicle_red`。
- 模型：1.1 × 0.45 × 0.1875 格；红灯罩在模型局部 **-Z** 面。
- 不占 `light`/`barrier` 档位——item 模型用 CMD 分派，这正是选 `item_display` 而不是 `block_display` 的原因。
- 点击箱：1 个 `interaction`（1.2 × 0.5），放在格子中心（四个朝向通用，灯伸出本格也能点到）。

## 变换推导（关键）

`item_display` 的渲染链（26.2）：

```
世界 = 实体位置 + T + R_left · ( Ry180 · (v − 0.5) )
```

| 符号 | 含义 | 来源 |
|---|---|---|
| `v` | 模型坐标（格，JSON 像素 ÷ 16） | `FaceBakery.bakeVertex`：`from.div(16)` |
| `Ry180` | 内置的 180° Y 翻转 | `DisplayRenderer$ItemDisplayRenderer.submitInner` 里的 `Axis.YP.rotation(PI)` |
| `v − 0.5` | 模型居中平移 | `ItemTransform.NO_TRANSFORM.apply` 里的 `translate(-0.5,-0.5,-0.5)` |
| `T` / `R_left` | NBT `transformation` 的 `translation` / `left_rotation` | `Transformation`：`T·R·S·R_right` |

模型中心 `v = 0` 代入：`Ry180·(−0.5,−0.5,−0.5) = (0.5,−0.5,0.5)`，于是

```
T = C − R_left · (0.5, −0.5, 0.5)
C = (0.5, 0.5, 0.5) − 0.386 · d        # 灯心，d = 展示框朝向
R_left = 把模型 +Z 轴转到 d 的 Y 轴旋转
```

`0.386 = 0.46875（框心到方块中心）− 0.08275（灯心比框面再往外）`，这两个数是按北/南两面在游戏里校准过的结果。

## 四个朝向的参数

实体用 `align xyz` 落在**方块角**，所以 `T` 是相对方块角的值：

| Facing | 朝向 | `C` | `translation` | `left_rotation [x,y,z,w]` |
|---|---|---|---|---|
| 2 | 北 | (0.5, 0.5, 0.886) | `[1.0, 1.0, 1.386]` | `[0, 1, 0, 0]`（180°Y） |
| 3 | 南 | (0.5, 0.5, 0.114) | `[0.0, 1.0, -0.386]` | `[0, 0, 0, 1]`（单位） |
| 4 | 西 | (0.886, 0.5, 0.5) | `[1.386, 1.0, 0.0]` | `[0, -0.70710678, 0, 0.70710678]`（−90°Y） |
| 5 | 东 | (0.114, 0.5, 0.5) | `[-0.386, 1.0, 1.0]` | `[0, 0.70710678, 0, 0.70710678]`（+90°Y） |

自检（脚本按上式算包围盒）：四个朝向都是 1.1×0.45 的灯面朝外、背面距墙面 0.02 格，互相对称。

## 回收

- 回收走原来的 `take_lamp` → `take_lamp_ray` → `take_lamp_step`。
- `take_lamp_step` 按交互箱上的 `airport_signal_interact` 标签分流：
  - 信号灯 → `take_signal`：align 到方块角（`item_display` 实体就在角上），按 **0.1 格**精确还纸/还框/删除；
  - 普通灯 → `take_lamp_floor` → `take_lamp_corner`（原来的逻辑）。
- 信号灯的交互箱在**格子中心**（带 `airport_signal_interact`），由 `take_lamp_step` 末尾统一删除。
- 灯宽 1.1 格会伸出本格，**不能用大半径**回收，否则会误删相邻信号灯，也会误伤同格的普通灯。

## 旧方案为什么不对

1. 灯体用 `block_display`（模型 0..1，没有内置翻转），灯罩用 `item_display`（模型居中 −0.5、渲染时再翻 180°），两种坐标约定差 0.5 格；同一套 `translation` 不可能同时对上。
2. 东/西的 Y 旋转写反了：西应 **−90°**、东应 **+90°**（旧代码正好相反）。
3. 只用北/南的手调值去对调 x/z，推不出旋转后的位移；必须统一用 `T = C − R·(0.5,−0.5,0.5)`。
4. 旧的 16 条 summon 写在 `kill @s` 之后。`@s` 是否能匹配到已移除的实体属于实现细节，依赖它很脆弱；现已全部移到 `kill` 之前。

## 测试清单

1. `/reload`（或重启），确认没有函数报错。
2. 在四面墙上各贴一个框，分别放 `公路-机动车灯红`。
3. 每盏灯应：贴在框原来的墙上、灯面朝外、红灯亮、左右不歪。
4. 右键回收：拿回纸 + 对应的框；灯完全消失。
5. 相邻两格各放一盏，回收其中一盏，另一盏不受影响。
6. 天花板（朝下）框放同名纸：不转换，框和纸都在。

## 文件

- 数据包：`datapack/data/airport/function/{convert_frame_wall,convert_sig1,take_signal,take_lamp_floor}.mcfunction`、`convert_now.mcfunction` 的信号灯段、`take_lamp_step.mcfunction` 的分流
- 资源包：`resourcepack/assets/minecraft/items/paper.json`（CMD 20）、`assets/airport/models/item/item_vehicle_red.json`
- 扫描：`tick.mcfunction` 只扫 Facing 2/3/4/5 的框
