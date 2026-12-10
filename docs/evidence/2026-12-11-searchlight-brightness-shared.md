# 2026-12-11 探照灯光束亮度全服共享（数据包 26.30.0 + 客户端 26.12.20，D63）

## 1. 需求

用户："这个探照灯的亮度可变吗，或者说能更暗一些吗，现在挺亮的" → 追问"光束亮度能无极调整吗" →
最后定："**A 方案**（每盏灯一份，和射程/张角一样全服共享），范围 **10–150%**，**无极**滑条"。

在此之前亮度是写死的：三层灯口 alpha `0.10 / 0.11 / 0.12`（叠加约 0.29），顶点写全亮 lightmap
`0xF000F0`；开光影时走 `entityTranslucentEmissive`（自发光 + bloom），比原版更亮。

## 2. 方案：第二条共享总线

亮度是**每盏灯的全服参数**，但**不能往现有 `mcoo_beam` 字符串里加第三个数**——旧客户端（26.12.18/19）
的解析要求"正好两个数，否则整条作废"，加字段会让旧客户端连射程/张角一起失效。

所以**再加一个 0 尺寸 interaction**，两条通道完全独立：

| 实体（同格，都是 0 尺寸、无碰撞盒、不进渲染） | CustomName | 内容 |
| :--- | :--- | :--- |
| `airport_search_bus` | `mcoo_beam <射程> <张角>` | D61 |
| `airport_search_bus_light` | `mcoo_beam_light <百分比>` | **D63（本次）** |

```text
面板拖「亮度」滑条
   │ 停手 10 tick（独立防抖，与射程/张角互不干扰）
   ▼
/trigger airport.beamlight set 36
   ▼ 下一 tick（只按 airport.beamlight=10.. 轮询）
ui_beam_light_apply → search_beam_light_publish
   │ search_beam_light_bus_ensure：同格没有亮度总线就 summon
   │ storage {percent} → 宏 search_beam_light_name
   ▼
亮度总线 CustomName = {text:"mcoo_beam_light 36"}
   ▼ 原版实体元数据同步
所有客户端 BeamConfigStore：把同格两条总线合并成一份 BeamConfig(range, angle, brightness)
   ▼
SearchlightCone.emitCone：apexAlpha = LAYERS[i].alpha × 亮度/100
```

要点：

- **兼容**：旧客户端只认第一条总线 → 完全不受影响；旧数据包没有 `airport.beamlight` 目标 → 新客户端的
  亮度滑条不生效（保持 100%），与 D61 的配套规则一致。
- **合并**：同格两条总线谁先到都行，缺哪条用哪条的默认值（100 格 / 45° / 100%）；回收时两条一起删。
- **回收**：`gen_searchlight.py` 的 `pickup_at_lines` 加了一行删亮度总线（半径同样 0.9）。
- **性能**：每次改值多一条 `/trigger` + 一条宏 + 1 个元数据包；常驻 tick 多 2 行（enable + 玩家选择器），
  与 D61 同量级（见 `2026-12-11-searchlight-beam-sync.md` §3.7 的测量方式）。

## 3. 实机验证

测试服 25566（数据包 **26.30.0**，109 文件）/ 客户端 **26.12.20** + HiOre 26.52.60；
吊装灯 `(579,-39,272)`，玩家在底座箱前 `(579.5,-40,274.5)`；观测机位 `(596.5,-44,278.5)` 视角 `108.4/-16`。

### 3.1 面板第七行：亮度（无极）

面板从六行 320×156 变成 **七行 320×180**，新增「亮度：100%」+ 无极滑条（10–150%，100 = 原效果）：

![面板新增亮度行（100%）](2026-12-11-searchlight-brightness-panel-100.png)

拖到 36%（面板即时显示、光柱即时变暗）：

![拖到 36%](2026-12-11-searchlight-brightness-panel-36.png)

```text
execute as @e[type=interaction,tag=airport_search_bus_light,limit=1] run data get entity @s CustomName
  → "mcoo_beam_light 36"
execute as @e[type=interaction,tag=airport_search_bus,limit=1] run data get entity @s CustomName
  → （空，射程/张角那条总线没被碰过，证明两条通道独立）
```

### 3.2 同机位亮度对比

RCON 直接改亮度总线（等价于"别人改的"），客户端 1 秒内跟着变：

| 亮度总线 | 画面 |
| :--- | :--- |
| `mcoo_beam_light 36` | ![36%](2026-12-11-searchlight-brightness-beam-36.png) |
| `mcoo_beam_light 100` | ![100%](2026-12-11-searchlight-brightness-beam-100.png) |
| `mcoo_beam_light 150` | ![150%](2026-12-11-searchlight-brightness-beam-150.png) |

（36% 已接近“看不见”，100% 是原效果，150% 明显更亮、灯口泛光更强。）

### 3.3 面板读回共享值

RCON 把亮度总线改成 `mcoo_beam_light 60`，再右键开面板 → **亮度：60%**、滑条位置对应：

![面板读回 60%](2026-12-11-searchlight-brightness-panel-60.png)

### 3.4 回收清理

```text
# pickup 里新增的那一行（generator 生成）
execute as @e[type=block_display,tag=airport_search_head,limit=1] at @s \
  positioned ~0.5 ~0.75 ~0.5 run kill @e[type=interaction,tag=airport_search_bus_light,distance=..0.9]
  → Killed mcoo_beam_light 60
# 再查：亮度总线与射程总线都不存在 → 灯回到默认 100 格 / 45° / 100%
```

## 4. 改动文件

| 侧 | 文件 | 作用 |
| :--- | :--- | :--- |
| 数据包 | `load.mcfunction` | 新增 `airport.beamlight` trigger |
| 数据包 | `tick.mcfunction` | enable + 按 `airport.beamlight=10..` 轮询 `ui_beam_light_apply` |
| 数据包 | `ui_beam_light_apply.mcfunction` | 取最近底座箱 → 发布亮度 → 清分 |
| 数据包 | `search_beam_light_publish.mcfunction` | 确保总线 + 装 storage + 调宏 |
| 数据包 | `search_beam_light_bus_ensure.mcfunction` | 同格 summon 0 尺寸 `airport_search_bus_light` |
| 数据包 | `search_beam_light_name.mcfunction` | 单行宏，写 `mcoo_beam_light <百分比>` |
| 数据包 | `tools/gen_searchlight.py` | `pickup_at_lines` 加删亮度总线 |
| 客户端 | `BeamConfigStore.java` | `BeamConfig` 加 `brightness`；两条总线按方块坐标**合并**解析；`setLocal` 带亮度 |
| 客户端 | `SearchlightCone.java` | `apexAlpha × 亮度/100` |
| 客户端 | `ui/SearchlightPanelScreen.java` | 第七行「亮度」无极滑条 + 独立 10 tick 防抖 + `airport.beamlight` |
| 文档 | `REQUIREMENTS.md` / `PLAN.md` / `NEW-SESSION.md` / `DEPLOY.md` / `AGENTS.md` / `client/AGENTS.md` / `client/docs/SEARCHLIGHT-{BEAM,PANEL}.md` / 两个 README | 契约与版本 |

## 5. 构建

```text
python tools/build.py
  Mcoo-Lights-addition-26.30.0-datapack.zip  (109 文件, 95426 字节)
  datapack SHA-1: bf8760b2da7306278c010b96289c6a65d2b98f26

gradle -p client build
  client/build/libs/mcoo-lights-client-26.12.20+mc26.2.jar  (86848 bytes)
```

## 6. 注意事项 / 已知行为

- 亮度只影响**装了客户端模组的玩家**看到的锥面；原版客户端本来就看不到光柱。
- 亮度**不改变遮挡**（几何裁剪和 alpha 无关），也不影响灯体（黄灯罩）本身的自发光。
- 面板滑条 10–150%，**无极**；100% = 之前写死的效果，所以老存档/旧总线不会突然变样。
- 两条总线都只在"有人改过值"时才存在；没改过的灯 0 额外实体。
- 版本配套：客户端 26.12.20 需要数据包 **26.30.0+**（26.12.18+ 需要 26.29.0+ 的同理）。
