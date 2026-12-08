# 2026-12-08 黄闪警示灯（20 号，26.19.0）

## 需求

用户："做一下黄闪警示灯，一个灯就行，也是贴墙放，一秒闪一次。"

- 墙面展示框（Facing 2/3/4/5），单灯头；
- 1 秒一闪（0.5s 亮 / 0.5s 灭）；
- 零资源包、零档位、回收走普通灯路径。

## 件表与几何

复用 `tools/proto_signal_block.py` 的渲染链常数（`K = 0.38625`、`C0 = (0.5,0.5,0.11375)`、`H = 0.1875`、`LENS_CZ = 0.255`），
件表在 `tools/gen_warning.py`，`--write` 生成 `convert_now.mcfunction` 中 22 行区域。

| 件 | 方块 | 南向件心 | 尺寸 | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `black_concrete` | (0.5, 0.5, 0.11375) | 0.375 × 0.375 × 0.1875 | `airport_body` + `airport_warn_housing` + `airport_src_*` |
| 灯罩 | `yellow_concrete` | (0.5, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_warning` + `airport_warn_lens` |

离线自检（`python tools/gen_warning.py --check`）：

```text
四边边距（左/右/下/上）= 0.0625 / 0.0625 / 0.0625 / 0.0625（等宽）
Facing 2 (北): x[0.3125,0.6875] y[0.3125,0.6875] z[0.6875,0.9800] 距墙=0.0200 尺寸=0.375×0.375×0.292 灯面·朝向=1.000
Facing 3 (南): x[0.3125,0.6875] y[0.3125,0.6875] z[0.0200,0.3125] 距墙=0.0200 尺寸=0.375×0.375×0.292 灯面·朝向=1.000
Facing 4 (西): x[0.6875,0.9800] y[0.3125,0.6875] z[0.3125,0.6875] 距墙=0.0200 尺寸=0.293×0.375×0.375 灯面·朝向=1.000
Facing 5 (东): x[0.0200,0.3125] y[0.3125,0.6875] z[0.3125,0.6875] 距墙=0.0200 尺寸=0.293×0.375×0.375 灯面·朝向=1.000
件表自检通过：2 件 × 4 朝向，0.375×0.375×0.2925，四边距 0.0625
```

`python tools/check_transforms.py` 另从 `convert_now` 文本独立重算 12 条 summon（外壳 glow/plain + 灯罩）× 4 朝向，
translation / left_rotation / scale 与公式一致，包围盒 0.375 × 0.375 × 0.2925、距墙 0.02。

## 闪烁实现

`warning_blink.mcfunction`（`#wb` in `airport.warn`，0..3 循环）：

| `#wb` | 亮灭 | 时长 |
| :--- | :--- | :--- |
| 0、1 | 亮 15 | 2 × 5 tick = 0.5s |
| 2、3 | 灭 2 | 2 × 5 tick = 0.5s |

- `tick` 每 5 tick 预过滤 `airport_warn_lens` 后调用；无灯时零成本跳过。
- 所有黄闪灯共用 `#wb`，因此**全场同相**；要各灯错相得改成按实体记相位（未做）。
- 灭 = `brightness 2`（保留黄色、只压暗），与警戒灯/信号灯同一套表现。

## 实机验收（测试服 25566，`acceptance_warning.py`）

```text
== 四朝向：件数 / 交互箱 / 亮态 ==
Facing 2 (n): 展示 2/2  灯罩 1/1  外壳 1/1  交互 1/1  多余箱 0/0  亮度 15/15  PASS
Facing 3 (s): 展示 2/2  灯罩 1/1  外壳 1/1  交互 1/1  多余箱 0/0  亮度 15/15  PASS
Facing 4 (w): 展示 2/2  灯罩 1/1  外壳 1/1  交互 1/1  多余箱 0/0  亮度 15/15  PASS
Facing 5 (e): 展示 2/2  灯罩 1/1  外壳 1/1  交互 1/1  多余箱 0/0  亮度 15/15  PASS

== 1 Hz 闪烁（函数级，4 拍 = 1s）==
#wb=0 -> 1: 南灯 15  北灯 15  期望 15/15  PASS
#wb=1 -> 2: 南灯 2   北灯 2   期望 2/2    PASS
#wb=2 -> 3: 南灯 2   北灯 2   期望 2/2    PASS
#wb=3 -> 0: 南灯 15  北灯 15  期望 15/15  PASS

== 1 Hz 闪烁（tick 级：airport:tick 每 5 tick 调一次 warning_blink）==
5 tick ×1: #wb=1  亮度 15  期望 15  PASS
5 tick ×2: #wb=2  亮度 2   期望 2   PASS
5 tick ×3: #wb=3  亮度 2   期望 2   PASS
5 tick ×4: #wb=0  亮度 15  期望 15  PASS

== 回收（Facing 3 南向，普通框）==
灯 0/0  交互 0/0  纸 +1/1  框 +1/1  PASS

== 相邻隔离（460 / 461，收 460）==
460 灯 0/0；461 灯 2/2  PASS

== 边界：天花板 / 地面不转换 ==
天花板：框 1/1 灯 0/0；地面：框 1/1 灯 0/0  PASS

总计: 全部 PASS
```

回归（同一轮重跑，均全 PASS）：

- `acceptance_pedestrian.py`：行人灯双相位 / 同轴同色 / 回收；
- `acceptance_signal_width.py`：机动车灯四朝向 / 旧名不转 / 天花板 / 回收 / 相邻隔离。

## 坑与处理

1. **测试服 `tick step` 在冻结态不推进 tick 函数**：`tick freeze` 后 `tick step 5` 返回"Stepping 5 tick(s)"，但 `gametime` 不变、`#pt` 不动。
   改验收方法：直接 `function airport:tick` 调 5 次 = 一个闪烁相位。
2. **live tick 会让"初始亮度"不确定**：放灯后服务器仍在跑 `warning_blink`，查到 15 或 2 取决于取样时相位。
   验收时先 `tick freeze`，再 `scoreboard players set #wb …` + `function airport:warning_blink` 固定状态再读。
3. **统计"多余交互箱"不能用 `tag=airport_lamp,tag=!airport_warn_interact`**：两个 `block_display` 也带 `airport_lamp`，会把灯体算进去。
   选择器要加 `type=minecraft:interaction`。

## 关资源包复核（26.19.0，离线）

数据包里搜索资源包/档位引用，结果全 0（`take_signal` 里保留的 `kill @e[type=minecraft:item_display]` 只是历史清理，没有对应 summon）：

```text
0    summon minecraft:item_display
0    custom_model_data
0    block_state:{Name:"minecraft:light"
0    block_state:{Name:"minecraft:barrier"
0    block_state:{Name:"minecraft:structure_void"
0    block_state:{Name:"minecraft:cave_air"
0    block_state:{Name:"minecraft:void_air"
```

即 20 种灯（含 20 号）全部原版方块，装不装资源包外观一致。

## 人眼确认

2026-12-08 用户在测试服目视四盏黄闪灯（`440/444/448/452, 100, 340`）：外观与 1 Hz 节奏无问题。

## 构建产物

```text
Mcoo-Lights-addition-26.19.0-datapack.zip    (44 文件, 26052 字节)
Mcoo-Lights-addition-26.19.0-resourcepack.zip (49 文件, 43360 字节)
resourcepack SHA-1: 8d4ffbb46df13e0dc19402754a4224272a18190d
```
