# 2026-12-08 进站信号机（22 号，26.21.0）

## 背景与需求

用户线网按地铁体系（车站 3 区块、区段 3 区块，原版矿车）。21 号区间信号机验收通过后，继续做 22 号：

- **进站信号机**：红/黄/绿三显示；
- 本区段有车 → 红；本区段空、预告区段有车 → 黄；都空 → 绿；
- 两段长度按 3 区块 = 48 格：本区段 **0..48**、预告区段 **48..96**；
- 23 号蓝白调车信号机不做（用户确认）。

## 件表与几何

`tools/gen_entry_signal.py`，常数来自 `proto_signal_block`；外壳正好 1 格高：

| 件 | 方块 | 南向件心 | 尺寸 | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `black_concrete` | (0.5, 0.5, 0.11375) | 0.375 × 1.0 × 0.1875 | `airport_body` + `airport_entry_house` + `airport_entry_dir_*` + `airport_src_*` |
| 红灯罩（上） | `red_concrete`（初始 15） | (0.5, 0.8125, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_entry` + `airport_entry_lens` + `airport_entry_red` |
| 黄灯罩（中） | `yellow_concrete`（初始 2） | (0.5, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_entry_yellow` |
| 绿灯罩（下） | `lime_concrete`（初始 2） | (0.5, 0.1875, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_entry_green` |

- 四边距/灯罩间隙 0.0625；包围盒 **0.375 × 1.0 × 0.2925**，贴墙 0.02。
- 离线：`gen_entry_signal.py --check` 通过；`check_transforms.py` 从 `convert_now` 文本独立重算 **20 条 summon**（外壳 glow/plain + 红/黄/绿 × 4 朝向）与公式一致。

## 逻辑（entry_signal_state）

- 状态 `#es`：0 绿 / 1 红 / 2 黄；先查本区段，本区段有车直接红（红优先），本区段空才查预告段。
- 检测盒 2 宽 × 4 高 × 48 长，两段起点不同（Facing 2 为例：本段 `positioned ~-1 ~-2 ~`，预告段 `positioned ~-1 ~-2 ~48`）。
- 最后按状态只点亮一只灯罩（9 条 merge）：红态红 15、黄/绿 2；黄态黄 15、红/绿 2；绿态绿 15、红/黄 2。

## 实机验收（测试服 25566，`acceptance_entry_signal.py`）

```text
== 四朝向：件数 / 交互箱 / 空段绿 ==
Facing 2 (n): 展示 4/4  交互 1/1  方向 1/1  红/黄/绿 2/2/15  PASS
Facing 3 (s): 展示 4/4  交互 1/1  方向 1/1  红/黄/绿 2/2/15  PASS
Facing 4 (w): 展示 4/4  交互 1/1  方向 1/1  红/黄/绿 2/2/15  PASS
Facing 5 (e): 展示 4/4  交互 1/1  方向 1/1  红/黄/绿 2/2/15  PASS

== 三显示：本区段红 / 预告区段黄 / 都空绿 ==
n 本区段 +10  : (15, 2, 2)  PASS
n 预告段 +60  : (2, 15, 2)  PASS
s 本区段 -10  : (15, 2, 2)  PASS
s 预告段 -60  : (2, 15, 2)  PASS
w 本区段 +10  : (15, 2, 2)  PASS
w 预告段 +60  : (2, 15, 2)  PASS
e 本区段 -10  : (15, 2, 2)  PASS
e 预告段 -60  : (2, 15, 2)  PASS

== 两段边界（n 朝向）==
47 格 : (15, 2, 2)   PASS
49 格 : (2, 15, 2)   PASS
95 格 : (2, 15, 2)   PASS
97 格 : (2, 2, 15)   PASS

== 侧向 / 背后 / 双车 ==
本区段+预告段都有车 → 红 : (15, 2, 2)  PASS
侧向 2 格                : (2, 2, 15)  PASS
背后 -10                : (2, 2, 15)  PASS

== 回收（Facing 3 南向，普通框）==
灯 0/0  交互 0/0  纸 +1/1  框 +1/1  PASS

== 边界：天花板 / 地面不转换 ==
天花板：框 1/1 灯 0/0；地面：框 1/1 灯 0/0  PASS

总计: 全部 PASS
```

回归：`acceptance_block_signal.py`（21 号）、`acceptance_warning.py`、`acceptance_pedestrian.py`、`acceptance_signal_width.py` 全 PASS（新增的 tick/load/take_lamp 行未影响旧灯）。

## 演示位置（测试服）

- 四朝向：`(500/504/508/512, 100, 340)`。
- 500（Facing 2）预告段 60 格放矿车 → **黄**；508（Facing 4）本区段 10 格放矿车 → **红**；504 / 512 空 → **绿**。

## 构建产物

```text
Mcoo-Lights-addition-26.21.0-datapack.zip    (51 文件, 31213 字节)
Mcoo-Lights-addition-26.21.0-resourcepack.zip (49 文件, 43360 字节)
resourcepack SHA-1: 39c0f1e39b475190108ffbe4eeb8e9b36adcf3e6
```
