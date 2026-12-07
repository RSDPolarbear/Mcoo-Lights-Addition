# 2026-12-08 PAPI 灯头回归：纸放 PAPI 只有灯体、没有灯头（26.8.1 修复）

> 版本：26.8.1（问题由 26.8.0 引入）；目标 MC 26.2。
> 关联：`PLAN.md` T1、`docs/evidence/2026-12-08-papi-block.md`、`tools/gen_papi.py`。

---

## 1. 现象

在测试服（`world-clean`，端口 25566）用纸 `PAPI灯` 放进朝上的展示框，下一秒框消失、原地只出现
**7 块灰色混凝土灯体**，**4 个灯头一个都没有**（`@e[tag=airport_papi_head]` 计数 0）。
展示台上 26.7.0 时期就摆着的旧 PAPI 仍有 4 个灯头，所以肉眼对比时容易以为"PAPI 没问题"。

探针（修复前，位置 `300 100 300`）：

```text
#body 7   #head 0   #int 1   #frame 0
```

## 2. 根因

`convert_now.mcfunction` 的 16 条灯头 summon 由 `tools/gen_papi.py` 生成，谓词写成了：

```text
execute if entity @s[tag=airport_kind_papi,tag=airport_papi_rot_0,tag=airport_papi_i0] ...
```

但 `airport_papi_i0..i3` 是**召唤出来的灯头自己**带的标签（`papi_head_update` 靠它算 4 个灯头的阈值），
展示框上只有 `airport_kind_papi`、`airport_papi_rot_*`、`airport_src_*`，**永远不会**有 `i0..i3`。
于是 4 条 summon 的条件全部不成立 → 0 灯头。

对照 26.7.0 的 `convert_now`：灯头谓词只有 `airport_kind_papi + airport_papi_rot_* + airport_src_*`，
`i0..i3` 只写进召唤出来的 `Tags`。26.8.0 重写生成器时把索引标签误挪进了谓词，属于**生成器回归**。

## 3. 修复

`tools/gen_papi.py` `head_lines()`：谓词去掉 `tag=airport_papi_i{i}`，`Tags` 里的 `airport_papi_i{i}` 保留 →
`python tools/gen_papi.py --write` 重生成 16 条（4 朝向 × 4 灯头）。
数值（`translation` / `left_rotation` / `scale 0.6,0.6,0.075` / 灯头偏移 / 中心 y+1.5）**一律没动**，
`git diff` 只有这 16 行的谓词变化。

顺带修的两个生成器问题（不影响外观）：

| 问题 | 影响 | 修法 |
| :--- | :--- | :--- |
| `gen_papi.py` / `gen_end_lamp.py` 的 `--write` 只清 summon 行、不清自己的注释 | 每跑一次多 1–3 行重复注释（26.8.0 收尾时 `convert_now` 里已堆了 7 行） | 写回时按注释块整体清理，空行归一 |
| `gen_airport_lamps.py` 的写回区间横跨端灯/PAPI 段 | 单独跑一次会删掉 PAPI 段前的 4 条 `data merge`（旧版遗留，指向当时还不存在的灯体，早已是死命令） | 只替换自己负责的两段，端灯/PAPI 段原样保留 |

修复后三个生成器**任意顺序重复执行都是 no-op**（同一份文件 SHA-256 不变），后续调外观可以放心反复 `--write`。

## 4. 验证

测试服探针（`forceload` + 远端 `300,100,300`，测完已清理，`forceload` 已解除）：

```text
# 修复前（26.8.0）：12 个框 → 34 block_display + 12 interaction，PAPI #head = 0
# 修复后（26.8.1）：
#   PAPI 单灯：body 7  head 4  interaction 1  frame 0
#   12 灯全量：12 个框全部转换，block_display 38（1–10 号 23 + 11 号 4 + 12 号 11）+ interaction 12
#   灯头 Tags 抽查：["airport_lamp","airport_lens","airport_papi_head","airport_papi_i3","airport_papi_rot_0"]
```

逐灯件数（与件表一致）：立式 3 件×3、扁平 2 件×7、端灯 4 件、PAPI 7 体 + 4 头。

**注意（踩坑记录）**：测试服 `server.properties` 有 `pause-when-empty-seconds=60`，空服 60 秒后整个世界
停止 tick——此时 `@e` 能看到框，但 `#minecraft:tick` 不跑，纸永远不转换。无人在线时做探针要么先让玩家进服，
要么手动 `function airport:tick` 触发一次。

**未覆盖**：右键回收 / 相邻隔离 / 天花板保护仍按 `REQUIREMENTS.md` §8 留给 T1 实机验收（本轮只验证了转换与件数）。
