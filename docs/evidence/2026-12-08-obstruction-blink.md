# 2026-12-08 障碍灯慢闪（26.11.0 同轮追加）

> 版本：26.11.0；目标 MC 26.2。
> 关联：`REQUIREMENTS.md` §3.7、`docs/DISPLAY-RENDERING.md` §4.6、`obstruction_blink.mcfunction`。

---

## 1. 需求

用户要求障碍灯（16 号）能闪，并问"闪烁间隔应该是多少"。

## 2. 间隔选型

按航空界惯例（中强度障碍灯，FAA L-864 / ICAO 同类规格约 **30 闪/分钟**）：

| 周期 | 频率 | 观感 |
| :--- | :--- | :--- |
| **2 s（本实现）** | **30 闪/分钟** | 标准"一下一下"的警示灯 |
| 1 s | 60 闪/分钟 | 更急，像故障/紧急 |
| 3 s | 20 闪/分钟 | 更慢，远看容易漏 |

采用 **2 秒一个周期：亮 0.5s、灭 1.5s**（25% 占空比），比"亮灭各 1 秒"更像真实闪光灯。

## 3. 实现

`obstruction_blink.mcfunction`，由 `tick` 每 5 tick 驱动（与 PAPI / 警戒灯共用节拍）：

```text
scoreboard players add #ob airport.obstruction 1
execute if score #ob airport.obstruction matches 8.. run scoreboard players set #ob airport.obstruction 0
# 相位 0/1 → 亮；相位 2..7 → 灭
execute if score #ob airport.obstruction matches ..1 as @e[type=minecraft:block_display,tag=airport_light_obstruction] run data merge entity @s {brightness:{block:15,sky:15}}
execute if score #ob airport.obstruction matches 2.. as @e[type=minecraft:block_display,tag=airport_light_obstruction] run data merge entity @s {brightness:{block:0,sky:0}}
```

- 计数器 0..7 × 5 tick = **40 tick（2s）**；
- `tick` 里先 `if entity @e[...,tag=airport_light_obstruction,tag=airport_lens,limit=1]` 预过滤，场上没灯就完全不跑；
- 用 `brightness` 15 ↔ 0，灯头始终是 `red_concrete`，不换方块；
- 新增计分板 `airport.obstruction`（`load.mcfunction` 里创建 + 初始化 `#ob`）。

## 4. 验证

```text
# reload 后函数可加载
> function airport:obstruction_blink
Running function airport:obstruction_blink        # #ob 0 → 2

# 实机放一盏障碍灯，每 ~0.5s 采样 brightness.block
sample 1: 15
sample 2: 0
sample 3: 0
sample 4: 0
sample 5: 15
sample 6: 0
```

亮/灭比例符合 0.5s : 1.5s（采样间隔 ~0.5s，命中亮的概率 1/4）。
探针灯已清理、`forceload` 已解除；`build.py` 五项校验通过（`data merge` 目标为 `@s`）。

**未覆盖**：多盏障碍灯同时在场时的同相效果（当前全世界同相，应当符合警示灯观感）。
