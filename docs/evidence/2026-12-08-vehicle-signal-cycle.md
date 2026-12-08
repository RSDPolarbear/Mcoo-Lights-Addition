# 2026-12-08 机动车信号灯三色循环（26.14.0）

> 类型：**动态行为 + 实机验收**。
> 版本：26.14.0（基线 26.13.0）；目标 MC 26.2；测试服 `E:\Minecraft\PCL\airport-test-server`（port 25566，RCON）。
> 复现：`python tools/proto_signal_block.py --check` / `--write` / `python tools/check_transforms.py` / `python tools/build.py`。

## 1. 需求

用户要求：**红灯在最左、中间黄灯、右边绿灯；绿灯 10s 常亮 → 黄灯闪烁 3s → 红灯 5s 常亮，循环**。

实现：
- 三只灯罩改为 **红 / 黄 / 绿**（面向灯面左→右），不再用灰灭灯罩；`red_concrete` / `yellow_concrete` / `lime_concrete`，各 0.25 × 0.25 × 0.115。
- 亮 = `brightness:{block:15,sky:15}`，灭 = `{block:2,sky:2}`；保留灯罩颜色，不换 `block_state`。
- 新增 `vehicle_signal_cycle.mcfunction`，由 `tick` 每 5 tick 调用；计数 `#vs airport.signal` 0..71，72 × 5 tick = **18s**。

## 2. 相位表

| 相位 | `#vs` | 时长 | 亮灯 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| 绿 | 0..39 | 40 × 5 = **10s** | 绿 15，红/黄 2 | 常亮 |
| 黄 | 40..51 | 12 × 5 = **3s** | 黄 15 半周期、2 半周期 | `(#vs−40) % 4 ≤ 1`：0.5s 亮 / 0.5s 灭，共 **3 闪** |
| 红 | 52..71 | 20 × 5 = **5s** | 红 15，黄/绿 2 | 常亮 |

每拍先三色全灭，再按相位点亮当前色；**全局同相**（所有信号灯共用一个计数器）。`tick` 先用 `if entity @e[type=minecraft:block_display,tag=airport_sig_lens,limit=1]` 预过滤，无信号灯不调用。

## 3. 件表 / 标签

| 件 | 方块 | `C_p`（南向） | `S` | 标签 | 初始亮度 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 外壳 | `black_concrete` | (0.5, 0.5, 0.11375) | 1.0 × 0.45 × 0.1875 | `airport_sig_housing` | — |
| 红灯罩 | `red_concrete` | (0.15, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_sig_lens` + `airport_sig_red` | 2 |
| 黄灯罩 | `yellow_concrete` | (0.50, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_sig_lens` + `airport_sig_yellow` | 2 |
| 绿灯罩 | `lime_concrete` | (0.85, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_sig_lens` + `airport_sig_green` | 15 |

- 四朝向包围盒仍为 1.000 × 0.450 × 0.2925、贴墙 0.02；交互箱 1.0 × 0.5；回收仍 0.1。
- `convert_now` 16 条 summon（4 件 × 4 朝向）由 `tools/proto_signal_block.py --write` 生成；`check_transforms.py` 独立重算。

## 4. 离线校验

```text
python tools/proto_signal_block.py --check
Facing 2 (北): x[0.0000,1.0000] y[0.2750,0.7250] z[0.6875,0.9800] 距墙=0.0200 尺寸=1.000×0.450×0.292 灯面·朝向=1.000
Facing 3 (南): x[0.0000,1.0000] y[0.2750,0.7250] z[0.0200,0.3125] 距墙=0.0200 尺寸=1.000×0.450×0.292 灯面·朝向=1.000
Facing 4 (西): x[0.6875,0.9800] y[0.2750,0.7250] z[0.0000,1.0000] 距墙=0.0200 尺寸=0.293×0.450×1.000 灯面·朝向=1.000
Facing 5 (东): x[0.0200,0.3125] y[0.2750,0.7250] z[0.0000,1.0000] 距墙=0.0200 尺寸=0.293×0.450×1.000 灯面·朝向=1.000
四朝向：距墙 / 高度 / 长边 / 朝向全部通过（4 件：外壳 + 红/黄/绿）

python tools/check_transforms.py
16 条 summon 与公式一致（外壳 1 + 红/黄/绿 3）× 4 朝向；初始亮度绿 15 / 红黄 2
四朝向包围盒：贴墙 / 高度 / 长边 / 朝向全部通过
```

`python tools/build.py` 五道校验通过，产出 26.14.0 两个 zip。

## 5. 实机验收（测试服）

临时脚本：`E:\Minecraft\PCL\airport-test-server\acceptance_signal_cycle.py`（不属于仓库）。
方法：`tick freeze` 后手动设 `#vs`、调 `vehicle_signal_cycle`，再读三只灯罩 `brightness`，不依赖真实 18s 等待。

```text
== 三色循环 ==
green        #vs=10  红/黄/绿=2/2/15  期望 2/2/15  PASS
yellow_on    #vs=40  红/黄/绿=2/15/2  期望 2/15/2  PASS
yellow_off   #vs=42  红/黄/绿=2/2/2   期望 2/2/2   PASS
red          #vs=52  红/黄/绿=15/2/2  期望 15/2/2  PASS
wrap_green   #vs= 0  红/黄/绿=2/2/15  期望 2/2/15  PASS

== 灯罩顺序（Facing 3 南向：面向灯面左→右 = x 小→大）==
red/yellow/green translation.x = 0.025/0.375/0.725  PASS

== 灯罩方块 ==
red    -> PASS  {Name: "minecraft:red_concrete"}
yellow -> PASS  {Name: "minecraft:yellow_concrete"}
green  -> PASS  {Name: "minecraft:lime_concrete"}

总计: 全部 PASS
```

`tick` 驱动计数（未冻结时，1.2s 采样）：`#vs 32 → 38`，说明 5 tick 节拍接线正常。

回归（`acceptance_signal_width.py`，新灯重放后）：

```text
Facing 2/3/4/5: 各 4 件 + 1 交互 + 朝向标签 4/4  PASS
外壳 scale [1.0, 0.45, 0.1875]  PASS
旧名不转 + 天花板保护  PASS
回收：纸 +1、框 +1、4 件全消失  PASS
相邻 434/435：收 434，435 仍 4 件  PASS
```

## 6. 兼容性

- **全局同相**：所有信号灯共用一个 `#vs`；不是每个路口独立相位（没有每灯配置入口）。
- 26.13.0 摆下的旧信号灯只有 `airport_sig_lens`（红灯罩），没有 `airport_sig_red/yellow/green` 标签；循环会把红罩压暗、灰灭灯罩不受影响，看起来“一直灭”。**回收重放一次**即可换成三色循环版。
- 三色灯罩全部原版方块，仍零资源包；CMD 30/31/32 对照分支已从 `proto_signal_block.py` 移除（资源包里的旧模型保留，不再使用）。

## 7. 结论

26.14.0 机动车信号灯：**左红 / 中黄 / 右绿，绿 10s → 黄闪 3s（0.5s 半周期，3 闪）→ 红 5s，18s 循环**，五相位亮度、灯罩顺序/颜色、tick 驱动、回收/边界回归全部通过。
仍待用户人眼确认：循环节奏与三色观感；如需调黄闪频率/时长，改 `vehicle_signal_cycle` 的相位区间即可。
