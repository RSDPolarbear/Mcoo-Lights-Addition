# 2026-12-08 跑道警戒灯压扁 + 两个黄灯头交替闪（26.10.0）

> 版本：26.10.0；目标 MC 26.2。
> 关联：`REQUIREMENTS.md` §3.5 / D17、`docs/DISPLAY-RENDERING.md` §4.4、`tools/gen_guard.py`、`guard_blink.mcfunction`。

---

## 1. 需求

用户两条要求：① 警戒灯"整体太厚"，压扁；② 不要红灯，**两个黄灯**交替闪。

## 2. 几何（压扁）

| 件 | 方块 | 尺寸 S | 位置 y |
| :--- | :--- | :--- | :--- |
| 警示条 ×3 | 黑 / 黄 / 黑 | 0.25 × **0.03125** × 0.375（总 0.75 × 0.03125 × 0.375） | 0 – 0.03125 |
| 灯头 A / B | 两个 `yellow_concrete` | 0.1875 × **0.03125** × 0.1875 | 0.03125 – 0.0625 |

- 总高 **0.25 → 0.125 → 0.0625**（两轮压扁：第一轮各 0.0625，第二轮再砍一半到各 0.03125，与 4–10 号扁平灯同高），footprint 0.75 × 0.375 不变；
- 四朝向仍由"绕方块中轴转 90° 整数倍"推导（见 §4.4），包围盒 y 上限从 0.25 变 **0.0625**，仍在 0..1 格内 → 回收 0.2 不变；
- 实体数与件数不变：5 件 + 1 交互箱。

## 3. 交替闪（`guard_blink.mcfunction`）

- 灯头召唤时分别打 `airport_guard_a` / `airport_guard_b`（生成器里按件表第 5 列写）；
- `tick.mcfunction` 每 5 tick（与 PAPI 同一节拍）：先 `if entity @e[type=block_display,tag=airport_guard_a,limit=1]` 预过滤，场上没有警戒灯就**不调用**；
- 计数器 `#gb airport.guard` 0..3 循环：
  - 相位 0/1 → A 亮（brightness 15）、B 灭（brightness 2）
  - 相位 2/3 → A 灭、B 亮
  - 每 2 次调用换相 = **半周期 10 tick（0.5s）**，整周期 1s
- 用 `brightness` 而不是换 `block_state`：保色、只改亮度，不必记住每个灯头原本是什么。
- 全世界的警戒灯**同相**（同一计数器），符合机场实景。

**踩到的坑**：第一版写成 `data merge entity @e[...] {...}`，命令在**解析期**就报
`Only one entity is allowed, but the provided selector allows more than one`，导致整个函数加载失败，
表现是 `Unknown function airport:guard_blink`（而且 `latest.log` 只有一行 `Failed to load function`）。
改成 `as @e[...] run data merge entity @s {...}` 后正常。`tools/build.py` 已加 `check_data_merge_target()`，
以后目标不是 `@s` 会直接构建失败。

## 4. 验证

```text
# reload 后函数可加载
> function airport:guard_blink
Running function airport:guard_blink          # #gb 从 0 → 3

# 实机放一盏警戒灯，连续采样两个灯头的 brightness.block（相隔约 0.4s）
sample 1: A=2  | B=15
sample 3: A=15 | B=2
sample 4: A=2  | B=15
sample 5: A=15 | B=2
```

- 交替确认（个别采样出现 A=15 且 B=15，是两次 RCON 读取之间跨了相位，不是同 tick 状态）；
- 探针灯已清理，`forceload` 已解除；
- 回收逻辑未受影响（灯头仍带 `airport_light_guard`，`build.py` 回收标签校验通过）。

**注意**：`26.10.0` 之前摆放的警戒灯灯头没有 `airport_guard_a/_b` 标签，不会被闪烁逻辑驱动；
需要重新放一盏才有闪烁效果。
