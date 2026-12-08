# 2026-12-08 区间信号机（21 号，26.20.0）

## 背景与需求

用户线网规划按**地铁体系**（不是高铁）：车站 3 区块、区段 3 区块；列车是**原版矿车**，车站已实现“指定站侧线停靠 / 未选站正线通过”。
确认的方案：

- 21 号 **区间信号机**：红/绿双显示（双灯位，竖向）；
- 22 号 **进站信号机**：红/黄/绿三显示（下一步做）；
- 23 号蓝白**调车信号机**：不做（用户 2026-12-08 确认）。

## 件表与几何

复用 19 号行人灯几何（`tools/gen_block_signal.py`，常数来自 `proto_signal_block`）：

| 件 | 方块 | 南向件心 | 尺寸 | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `black_concrete` | (0.5, 0.5, 0.11375) | 0.375 × 0.6875 × 0.1875 | `airport_body` + `airport_block_house` + `airport_block_dir_*` + `airport_src_*` |
| 红灯罩（上） | `red_concrete`（初始 15） | (0.5, 0.65625, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_block_signal` + `airport_block_lens` + `airport_block_red` |
| 绿灯罩（下） | `lime_concrete`（初始 2） | (0.5, 0.34375, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_block_green` |

- 四边距/灯罩间隙 0.0625；整灯包围盒 **0.375 × 0.6875 × 0.2925**，贴墙 0.02。
- 离线：`gen_block_signal.py --check` 通过；`check_transforms.py` 从 `convert_now` 文本独立重算 **16 条 summon**（外壳 glow/plain + 红/绿 × 4 朝向）与公式一致。

## 语义与检测

- 灯面朝**来车方向**；保护区段在灯**背面**（列车前进方向）**48 格 = 3 区块**。
- 每 5 tick：`tick` 预过滤 `airport_block_house` → `block_signal_update` 遍历外壳 → `block_signal_state`：
  - Facing 2（+Z）：`positioned ~-1 ~-2 ~` + 盒子 `dx=2,dy=4,dz=48`
  - Facing 3（-Z）：`positioned ~-1 ~-2 ~-48` + 同尺寸
  - Facing 4（+X）：`positioned ~ ~-2 ~-1` + `dx=48,dy=4,dz=2`
  - Facing 5（-X）：`positioned ~-48 ~-2 ~-1` + 同尺寸
- 检测实体：`#airport:trains` = 原版各种矿车（`data/airport/tags/entity_type/trains.json`）。
- 有车 → `#bs=1` → 红 15 / 绿 2；无车 → `#bs=0` → 绿 15 / 红 2。

## 实机验收（测试服 25566，`acceptance_block_signal.py`）

```text
== 四朝向：件数 / 交互箱 / 空段 ==
Facing 2 (n): 展示 3/3  交互 1/1  方向 1/1  红/绿 2/15  PASS
Facing 3 (s): 展示 3/3  交互 1/1  方向 1/1  红/绿 2/15  PASS
Facing 4 (w): 展示 3/3  交互 1/1  方向 1/1  红/绿 2/15  PASS
Facing 5 (e): 展示 3/3  交互 1/1  方向 1/1  红/绿 2/15  PASS

== 占用：前方 0..48 有车 → 红 ==
n 前方 +10: 红/绿 15/2  PASS
s 前方 -10: 红/绿 15/2  PASS
w 前方 +10: 红/绿 15/2  PASS
e 前方 -10: 红/绿 15/2  PASS

== 边界：超距 / 侧向 / 背后 都不应误判 ==
n 47 格: 红/绿 15/2   PASS
n 49 格: 红/绿 2/15   PASS
n 侧向 2 格: 红/绿 2/15  PASS
n 背后 -10: 红/绿 2/15  PASS
s 背后 +10: 红/绿 2/15  PASS
n 清空后: 红/绿 2/15   PASS

== 回收（Facing 3 南向，普通框）==
灯 0/0  交互 0/0  纸 +1/1  框 +1/1  PASS

== 相邻隔离（486 / 487，收 486）==
486 灯 0/0；487 灯 3/3  PASS

== 边界：天花板 / 地面不转换 ==
天花板：框 1/1 灯 0/0；地面：框 1/1 灯 0/0  PASS

总计: 全部 PASS
```

回归：`acceptance_pedestrian.py`、`acceptance_warning.py`、`acceptance_signal_width.py` 全 PASS（tick/load/take_lamp 改动未影响旧灯）。
注意：行人灯的两个验收夹具之前被信号灯验收脚本的 `kill ... distance=..30` 清掉了，补放 `(406,100,330)` Facing 2 / `(410,100,330)` Facing 4 后全 PASS——各验收脚本的清理半径会互相影响，跑回归前先补夹具。

## 非平凡问题：选择器 `dx/dy/dz` 不是区间

1. **现象**：四盏区间信号机全部停在初始红；手动 `block_signal_update` 无效果；日志 `Failed to load function airport:block_signal_state`。
2. **根因**：本版本实体选择器的 `dx/dy/dz` 是**盒子尺寸（单个 double）**，不是范围。写成 `dx=-1..1` 直接解析失败，整个函数不加载，状态永不更新，灯停在召唤时的初始红。
3. **修复**：先用 `positioned ~-1 ~-2 ~` 把执行点挪到盒子最小角，再给正尺寸 `dx=2,dy=4,dz=48`；四个朝向各一条。错误原文 `Invalid double '-1..1' at position …: …trains,dx=<--[HERE]`。
4. **验证**：上表四朝向 + 47/49 格 + 侧向 + 背后全部 PASS；`reload` 后无 `Failed to load function`。

## 演示位置（测试服）

- 四朝向：`(470/474/478/482, 100, 340)`；其中 470 号（Facing 2）前方 10 格 `(470, 100, 350)` 放了一个矿车 → 亮红；其余三盏绿。
- 矿车移走/推走 → 下一拍（≤5 tick）变绿。

## 构建产物

```text
Mcoo-Lights-addition-26.20.0-datapack.zip    (48 文件, 28750 字节)
Mcoo-Lights-addition-26.20.0-resourcepack.zip (49 文件, 43360 字节)
resourcepack SHA-1: f7b9cef5e6b573cbaf0284b3564eff1af3cebcc3
```
