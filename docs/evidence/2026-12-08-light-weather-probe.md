# 2026-12-08 光照/天气自动亮灯：可行性实测（暂缓，未实现）

> 状态：**仅调研，未实现**。用户决定灯具保持常亮，此功能"以后再说"。
> 关联：`PLAN.md` 待办、`REQUIREMENTS.md` §3 / §4（若将来实现需补 FR）。

---

## 1. 问题

能不能让灯"天黑才亮、白天灭、下雨也亮"？关键是数据包能否读到**天空光照**和**天气**。

## 2. 实测方法

在测试服临时装一个探针数据包（`world-clean/datapacks/probe_light`，测完已删），用
`location_check` 的 `light` 谓词和 `weather_check` 谓词，配合计分板记录命中结果。
测点：`(10, 120, 10)`（出生点平台上方，露天）。

```json
{ "condition": "minecraft:location_check",
  "predicate": { "light": { "light": { "max": 7 } } } }

{ "condition": "minecraft:weather_check", "raining": true }
```

## 3. 实测结果

| 场景 | `light ≥ 12` | `light ≤ 7` | `light ≤ 11` | `raining` | `thundering` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 白天、晴天、露天 | ✅ | ✗ | – | ✗ | – |
| 午夜、露天（`time set midnight`） | ✗ | ✅ | – | – | – |
| 午夜、头顶有方块遮挡（y=99） | ✗ | ✅ | – | – | – |
| 白天、**普通下雨** | **✅（没变暗）** | ✗ | – | ✅ | ✗ |
| 白天、**雷雨** | ✗ | ✗ | **✅（8–11）** | ✅ | ✅ |

结论：

1. **服务端光照值**：夜晚/遮挡会降；**普通下雨不降**；**雷雨降约 4 档**（15 → 11 左右）。
   （客户端光照贴图在下雨/雷雨时都会变暗，所以"看起来暗"和"服务端数值"不是一回事。）
2. **`minecraft:weather_check` 可用**，`raining` / `thundering` 两个字段都实测命中。
3. `light` 是**综合亮度**（含方块光），不是纯天空光；灯位附近有人造光源会被判"亮"。

## 4. 将来若要实现（方案备忘）

组合谓词 `airport:lamp_lit` = 暗 **或** 下雨：

```json
{
  "condition": "minecraft:alternative",
  "terms": [
    { "condition": "minecraft:location_check",
      "predicate": { "light": { "light": { "max": 7 } } } },
    { "condition": "minecraft:weather_check", "raining": true }
  ]
}
```

- 每 20 tick 驱动一次，灯打 `airport_night` 标签才参与（PAPI/信号灯/警戒灯不参与）；
- 逐灯 `at @s if predicate` 判定；只在状态翻转时 `data merge brightness`（稳态零写入）；
- **必须同时改 `guard_blink` / `obstruction_blink`**：让闪烁只在"lit"状态下改亮度，否则两套 merge 会互相覆盖；
- 变体：`thundering` 代替 `raining`（只有雷雨才亮）；沙漠等无降雨群系可再加 `light ≤ 11` 兜底。

## 5. 现场

- 探针数据包已删除，`datapack list` 回到 3 个；
- 天气恢复 `clear`；测试期间把时间设为过 `midnight`，结束时回到白天（`time set 2697`，时钟绝对值因此重置，时刻正常）；
- 未改仓库任何数据包文件。
