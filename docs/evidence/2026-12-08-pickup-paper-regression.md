# 2026-12-08 回收不还纸：端灯 / PAPI 灯罩漏打回收标签（26.9.1 修复）

> 版本：26.9.1（问题由 26.7.0 / 26.8.0 的生成器重写引入）；目标 MC 26.2。
> 关联：`tools/gen_end_lamp.py`、`tools/gen_papi.py`、`tools/build.py`、`take_lamp_corner.mcfunction`。

---

## 1. 现象

用户报「端灯交互不还纸了」：右键收走跑道端灯时，框正常返还，但**背包里没有 `跑道端灯` 纸**。
同一次排查发现 **PAPI 也一样**（只还框、不还 `PAPI灯` 纸）。

灯本身收拾得干净（4 件 / 12 件都删掉了），只是"还纸"这一步没触发 —— 属于**吞纸**（违反铁律六）。

## 2. 根因

`take_lamp_corner.mcfunction` 是"按**灯罩实体身上的标签**决定还哪张纸"：

```text
execute if entity @e[type=minecraft:block_display,tag=airport_lens,tag=airport_light_red_end,distance=..0.2] run give @s minecraft:paper[...跑道端灯] 1
execute if entity @e[type=minecraft:block_display,tag=airport_lens,tag=airport_light_papi,distance=..4.6]   run give @s minecraft:paper[...PAPI灯] 1
```

而 26.7.0 的 `gen_end_lamp.py`、26.8.0 的 `gen_papi.py` 把这两个标签只写进了 **summon 的谓词**（`if entity @s[tag=...]`，那是展示框身上的标签），
**没写进召唤出来的灯罩实体 `Tags`**：

| 灯 | 谓词里的标签 | 实体 `Tags`（修复前） | 结果 |
| :--- | :--- | :--- | :--- |
| 端灯（11） | `airport_light_red_end` | `["airport_lamp","airport_lens","airport_rot_N"]` | 回收只还框 |
| PAPI（12） | `airport_light_papi` | `["airport_lamp","airport_lens","airport_papi_head","airport_papi_iN","airport_papi_rot_N"]` | 回收只还框 |

和 26.8.1 修的 PAPI 灯头回归是**同一类错误**：标签该打在"被召唤的实体"上，却打在了"触发条件的框"上。

离线对账脚本（`take_lamp_corner` 认的标签 → `convert_now` 里有没有实体真的带）：

```text
airport_light_red_end    0 次   <-- 缺失
airport_light_papi       0 次   <-- 缺失
其余 11 个标签正常，召唤里出现但回收没认的：无
```

## 3. 修复

| 文件 | 改动 |
| :--- | :--- |
| `tools/gen_end_lamp.py` | 灯罩 `Tags` 补 `airport_light_red_end`（4 朝向 × 3 片 = 12 条） |
| `tools/gen_papi.py` | 灯头 `Tags` 补 `airport_light_papi`（4 朝向 × 4 灯头 = 16 条） |
| `tools/build.py` | 新增 `check_pickup_tags()`：解析 `take_lamp_corner` 认的 `airport_light_*`，逐个检查 `convert_now` 的 summon `Tags` 里有没有实体带上，缺了直接构建失败 |

几何数值一字未动（`git diff` 只有这 28 行的 `Tags`）。加进构建校验是为了**这类 bug 不再静默上线**：
漏标签不会报命令错误，只表现为"灯收走了、纸没了"，只能靠实机发现。

## 4. 验证

先证明校验能抓到问题（修复前跑 `python tools/build.py --check`）：

```text
ERROR take_lamp_corner 认 airport_light_papi，但 convert_now 没有任何 summon 带上它（灯罩漏标签 → 回收不还纸）
ERROR take_lamp_corner 认 airport_light_red_end，但 convert_now 没有任何 summon 带上它（灯罩漏标签 → 回收不还纸）
```

修复后：`校验通过：JSON / pack.mcmeta / 函数引用 / 回收标签`；离线对账 13 个标签全部命中（red_end 12 条、papi 16 条）。

实机（测试服，走真实入口 `take_lamp_floor`，玩家 = `@s`）：

```text
基线：跑道端灯纸 0 / PAPI 纸 0
收端灯：纸 1   ✓（灯实体 0）
收 PAPI：纸 1  ✓（灯实体 0）
```

探针现场已清理，`forceload` 已解除，探针给玩家的 2 纸 + 2 框已收回（只动探针产生的部分）。

## 5. 已摆放旧灯的迁移（测试服一次性）

修复只保证**新转换**的灯有标签；世界里 26.9.0 及以前放的旧灯实体仍然没有标签，回收照样不给纸。
测试服上做了一次就地补标签（`cmds_agent_migrate_tags.txt`，不属于仓库）：

```text
# PAPI 灯头本来就有 airport_papi_head，直接补灯罩标签
execute as @e[type=block_display,tag=airport_papi_head,tag=!airport_light_papi] run tag @s add airport_light_papi
# 端灯：用"长条灯体的独有 scale"定位灯体，再给同一角上的薄片灯罩补标签
execute as @e[type=block_display,tag=airport_body,nbt={transformation:{scale:[0.75f,0.25f,0.1875f]}}] at @s run tag @e[type=block_display,tag=airport_lens,distance=..0.2] add airport_light_red_end
execute as @e[type=block_display,tag=airport_body,nbt={transformation:{scale:[0.1875f,0.25f,0.75f]}}] at @s run tag @e[type=block_display,tag=airport_lens,distance=..0.2] add airport_light_red_end
```

结果：PAPI 灯头 0 个漏标；端灯薄片 12 个全部补上（世界里的端灯灯罩总数即 12）。

**仍不覆盖**：展示台上 10 个**手工命令摆出来的旧灯罩**（只带 `airport_showcase` / `airport_lens`，没有种类标签）。
它们不是转换逻辑产生的、也认不出该还哪张纸，回收只会还框；建议直接收掉重放。

