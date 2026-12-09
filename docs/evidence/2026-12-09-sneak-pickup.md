# 2026-12-09 全灯统一「潜行 + 右键」回收（26.25.0，D43）

## 需求

用户：探照灯的「潜行 + 右键回收」能防止误触，**所有灯**都改成这样。

## 实现

`take_lamp_step.mcfunction` 是唯一回收入口（由 advancement `airport:pickup_lamp` → `take_lamp` → `take_lamp_ray` 进来），
在它里面给三条回收路径统一加 `predicate airport:is_sneaking`：

| 路径 | 改动 |
| :--- | :--- |
| 信号灯（`airport_signal_interact`） | `take_signal` + 删交互箱都加 `if predicate airport:is_sneaking` |
| 普通灯（含 PAPI / 机场灯 / 警戒 / 道口等） | `take_lamp_floor` 加 `if predicate airport:is_sneaking` |
| 探照灯 | 普通右键仍是开关/转向（`unless predicate`）；潜行右键才 `search_pickup`；旧版单箱也潜行可收 |

普通右键点普通灯现在**什么都不发生**（advancement 仍会触发函数，但函数在 predicate 处直接跳过）。

## 验证（测试服 25566）

1. **非潜行调用不回收**：在 city 一盏灯旁（`29.5,-60,30.5`）把 `take_lamp_step` 直接跑一遍（RCON 无实体 → predicate false），
   前后 3 格内 `airport_lamp` 实体数 **43 → 43**，灯完好。
2. **predicate 对真人判定**：玩家在线且未潜行时 `execute as RSDPolarbear if predicate airport:is_sneaking` → 不命中（`#sneak = 0`）；
   潜行时的命中由用户在游戏内实测（探照灯 v2 已用同一 predicate 验证可用）。
3. `/reload` 无 `Failed to load function`；`build.py` 五道校验通过。

## 兼容

- 旧版本摆下的灯**不需要重放**：回收只是入口多一个潜行条件，实体和标签都没变；
- 只有旧版**探照灯**（v1 单箱）仍需重放才能有开关/转向，但潜行右键可以正常收走（已加兜底）。
