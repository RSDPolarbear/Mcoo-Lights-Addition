# 2026-12-09 道口信号灯（24 号，26.24.0）

## 1. 需求与决策

用户 2026-12-09 指定：

- **有车才闪**，**不用探测铁轨**，直接按距离检测；
- 道口灯是给**机动车**看的，所以**只检测左右**（沿灯板长边），不检测灯面前后；
- **大板**（1.0 格宽），**要铃**。

讨论结论（D37）：**四显示自动闭塞不做**——四显示 = 绿 / 绿黄 / 黄 / 红（绿黄是绿+黄同亮），
游戏里矿车不读灯、也不会减速，多一档预告没有实际收益；道口灯反而对得上"灯读车"这个已有能力。

## 2. 实现

| 文件 | 变更 |
| :--- | :--- |
| `tools/gen_crossing.py` | 新增：3 件 × 4 朝向件表，几何全部复用 `proto_signal_block` 的 `K / C0 / H / LENS_CZ / placement`；`--check` 自检四边距/灯距/包围盒/贴墙/朝向 |
| `datapack/.../convert_crossing.mcfunction` | 新增：打 `airport_kind_crossing` → `convert_now` |
| `datapack/.../convert_now.mcfunction` | 生成器写入道口灯区域 26 行；全局 0.5 高小箱加 `unless tag=airport_kind_crossing` |
| `datapack/.../convert_frame_wall.mcfunction` | 新增纸名 `道口信号灯`（字符串 / `{text:...}` 两种形态）→ `convert_crossing` |
| `datapack/.../crossing_update.mcfunction` | 新增：每 5 tick `as @e[tag=airport_cross_house] at @s` |
| `datapack/.../crossing_state.mcfunction` | 新增：左右距离检测 + 分数同步 + 警铃 |
| `datapack/.../crossing_blink.mcfunction` | 新增：`#cb` 4 拍 + 3 条 merge 完成交替闪 |
| `datapack/.../tick.mcfunction` | 新增 2 行：5 tick 节拍调 `crossing_update` / `crossing_blink`（都有 `limit=1` 预过滤） |
| `datapack/.../load.mcfunction` | 新增 `#cx` / `#cb` 初始化（复用已有 `airport.warn` objective，不新建） |
| `datapack/.../take_lamp_corner.mcfunction` | 新增 `airport_light_crossing` → 返还 `道口信号灯` 纸 |
| `tools/check_transforms.py` | 新增 `parse_crossing` / `check_crossing`：16 条 summon 独立重算 + 4 个交互箱 + 包围盒 |
| `REQUIREMENTS.md` / `PLAN.md` / `README.md` / `docs/NEW-SESSION.md` / `docs/DISPLAY-RENDERING.md` / `AGENTS.md` / `docs/DEPLOY.md` | 规格 §3.13、FR-15、D37、§4.12、版本历史、SHA-1 |

几何（南向规范布局）：

| 件 | `C_p` | `S` |
| :--- | :--- | :--- |
| 外壳 `netherite_block` | (0.5, 0.5, 0.11375) | 1.0 × 0.375 × 0.1875 |
| 左红灯罩 | (0.1875, 0.5, 0.255) | 0.25 × 0.25 × 0.115 |
| 右红灯罩 | (0.8125, 0.5, 0.255) | 0.25 × 0.25 × 0.115 |

四边距 4 × 0.0625；左右灯距 0.375；包围盒 1.0 × 0.375 × 0.2925，贴墙 0.02。

检测盒（`dx/dy/dz` 是尺寸，不是区间）：Facing 2/3 → `positioned ~-48 ~-2 ~-4` + `dx=96,dy=4,dz=8`；
Facing 4/5 → `positioned ~-4 ~-2 ~-48` + `dx=8,dy=4,dz=96`。

## 3. 验证

### 3.1 静态校验

```text
python tools/gen_crossing.py --check
  四边边距（左/右/下/上）= 0.0625 / 0.0625 / 0.0625 / 0.0625（等宽）；左右灯距 = 0.3750
  Facing 2 (北): 距墙=0.0200 尺寸=1.000×0.375×0.292 灯面·朝向=1.000
  Facing 3 (南): 距墙=0.0200 尺寸=1.000×0.375×0.292 灯面·朝向=1.000
  Facing 4 (西): 距墙=0.0200 尺寸=0.293×0.375×1.000 灯面·朝向=1.000
  Facing 5 (东): 距墙=0.0200 尺寸=0.293×0.375×1.000 灯面·朝向=1.000
  件表自检通过：3 件 × 4 朝向，1.0×0.375×0.2925，四边距 0.0625、灯距 0.375

python tools/check_transforms.py
  道口灯 Facing 2..5 包围盒 1.000×0.375×0.292 / 距墙 0.0200 / 灯面·朝向 1.000
  道口灯 16 条 summon 与公式一致（外壳 glow/plain + 左/右红灯罩）× 4 朝向；包围盒 1.0×0.375×0.2925；4 个 1.0×1.0 交互箱

python tools/build.py
  校验通过：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标
  Mcoo-Lights-addition-26.24.0-datapack.zip (55 文件, 35155 字节)
  datapack SHA-1: 9f7008bf39a2cfbb1ffc7ec9e66e9d3e63d4183e
```

### 3.2 测试服自动化（`acceptance_crossing.py`，空服手动 `function airport:tick`）

```text
== 四朝向：件数 / 交互箱 / 待机亮度 ==
Facing 2/3/4/5: 展示 3/3  灯罩 2/2  外壳 1/1  交互 1/1  多余箱 0/0  待机亮度 2/2  PASS

== 检测（左右 ±48；Facing 2 灯沿 X）==
右侧 47 格 (567,100,340): 有车 PASS     右侧 49 格 (569,100,340): 待机 PASS
左侧 47 格 (473,100,340): 有车 PASS     前后偏 5 格 (522,100,345): 待机 PASS
正下方 1 格 (520,99,340): 有车 PASS     正下方 3 格 (520,97,340): 待机 PASS
正上方 1 格 (522,101,340): 有车 PASS

== 检测：Facing 4（西向，灯板长边沿 Z）==
右侧 47 格: 有车 PASS   右侧 49 格: 待机 PASS   x 偏 5 格: 待机 PASS

== 非矿车实体不触发 ==
盔甲架在右侧 10 格：左灯 2/2 PASS

== 闪烁相位（有车：#cb 0..3 → 左右交替）==
#cb 0 -> 1: 左 15 右 2 PASS     #cb 1 -> 2: 左 2 右 15 PASS
#cb 2 -> 3: 左 2 右 15 PASS     #cb 3 -> 0: 左 15 右 2 PASS

== 车走远回到待机 ==  无车：左 2 右 2 PASS
== tick 集成（#pt=5）==  #cb=1/1 左灯 15/15 PASS
== 回收（控制台执行 take_lamp_floor）== 回收前 3/3 → 回收后 0/0，交互 0/0，邻灯 3/3 PASS
== 相邻隔离（542 / 543）== 542 灯 0/0；543 灯 3/3 PASS
== 边界：天花板 / 地面不转换 == 框 1/1 灯 0/0（两侧）PASS

总计: 全部 PASS
```

补充：`playsound ... @a` 在 0 人时会报 `No player was found`（实测 rcon 返回），
所以 `crossing_state` 的铃先用 `if entity @a[distance=..16]` 挡了一层，空服不再报错。

### 3.3 警铃频率：1 次/秒 → 2 次/秒（用户反馈"有点慢"）

**现象**：用户实机试听，模型与判定一次成功，但觉得警铃 1 次/秒偏慢。

**现实数据**（查阅后）：

| 来源 | 参数 |
| :--- | :--- |
| DX 型道口警报机技术特性（[使用说明书](http://hczhawa.com/Data/2357.html)） | 闪光频率 **40–60 次/分**；**音响频率 90–120 次/分**（=1.5–2 Hz） |
| GB 6389-86 / GB 4387-2008 道口信号 | 闪光频率 **60±10 次/分**，亮灭比 1:1；音响用户外电铃 |
| 北美道口机械铃（[Home Machinist 讨论](https://www.chaski.org/homemachinist/viewtopic.php?t=105504)） | 约 **2 次/秒**（0.5s 一响），占空比约 25/75 |

结论：灯光 1 Hz（每侧 0.5s 亮/0.5s 灭 = 60 次/分）**正好在标准范围内，不动**；
警铃原来 1 次/秒（60 次/分）**低于**真实的 90–120 次/分，改 **2 次/秒（120 次/分）**。

**修复**：`crossing_state.mcfunction` 的警铃从"`#cb` = 0 时响一次"改为"`#cb` = 0 和 2 两拍各响一次"
（每拍 5 tick = 0.25s，两拍相隔 0.5s），与左右灯每次交换同拍。仍是同一个 `block.bell.use`（pitch 0.8、半径 16）。

**验证**：函数加载 / 检测 / 相位自动化全过；**声音本身要玩家在线听**（空服没有 `@a`，playsound 被 guard 跳过）。

### 3.4 玩家在线实机补验（RSDPolarbear 上线后）

`live_crossing_reclaim.py`（临时脚本，不入仓库）：

```text
== 布置（北向墙面框 + 发光框）==
转换后：展示 3/3  交互 1/1

== 回收（走真实入口：交互箱位置 → take_lamp_floor）==
灯 0/0  交互 0/0  纸 +1/1  发光框 +1/1  PASS

== 警铃 playsound 实跑（玩家在线，不应报 No player）==
返回值: Played sound minecraft:block.bell.use to RSDPolarbear  PASS
```

- 回收返还 **`道口信号灯` 纸 + 发光框**（测试用的发光框，说明 `airport_src_*` 分流正确）；
  灯体（3 个展示）与 1.0×1.0 交互箱都被清掉。
- `playsound` 在有人时正常执行，不再出现 `No player was found`。
- 坑：`execute positioned <整数>` 会做块中心校正（`520`→`520.5`），
  验收脚本里数件必须写小数（`520.0`），否则 0.5 半径数不到灯体——这次脚本第一版就踩了。

### 3.5 音源：`bell.use` 的随机变体 → 最后定 `note_block.chime` pitch 0.5

**现象**：用户听出警铃"音高好像是随机的，有好几种"，问能不能固定用最高的那个。

**根因**：`block.bell.use` 在 `sounds.json` 里是**多个音效文件**（`bell_use01` / `bell_use02`，
音高"varies"，见 [Minecraft Wiki · Bell](https://minecraft.wiki/w/Bell)、缺陷单
[MC-146301](https://bugs-legacy.mojang.com/browse/MC-146301)）。
`playsound` 只能给一个整体 `pitch` 倍率，**无法指定用哪个变体**，所以随机感去不掉。

**本机 26.2 客户端 `sounds.json` 实测**（`assets/objects` 里的 `minecraft/sounds.json`，共 1968 个事件）：

| 事件 | 条目数 | 不同文件 | 结论 |
| :--- | :--- | :--- | :--- |
| `block.bell.use` | 6 | **2**（`bell_use01/02`） | 随机两种音色 → 就是"忽高忽低"的原因，无法固定 |
| `block.bell.resonate` | 3 | 1 | 钟家族里唯一单文件 |
| `block.note_block.*` | 26 个事件 | 各 1 | 音符盒 26 种音色全部单文件、pitch 完全可控 |

**试听过程**（玩家在线，rcon 逐个播）：`note_block.bell` 2.0（最高音）→ 用户觉得不对 →
放 `bell.resonate` / `iron_xylophone` / `cow_bell` / `anvil.land` 四个候选 →
最后用户指定**浮冰音色、最低音**，即音符盒放在浮冰上的 "chime" 乐器（文件 `note/icechime`），
**pitch 0.5 = 最低音**（对应音符盒最低的 F#3）。

**最终**：`block.note_block.chime`，`pitch 0.5`，音量 1.0、半径 16，2 次/秒（`#cb` 的 0 / 2 两拍）。
单文件 + 固定 pitch，所以每次都是同一个音，不再随机。

**可调**：`pitch` 0.5 / 0.6 / 0.75 / 1.0；节奏 1~4 次/秒。

## 4. 遗留

- **整体试听**：音色/音高已按用户指定定稿（chime 0.5），待用户在实际道口场景再听一次。
- **人眼验收**：用户 2026-12-09 已确认"模型和判定一次成功，感觉没啥问题"。
