# 2026-12-11 25 号改名「光束灯」（数据包 26.31.0 + 客户端 26.12.21，D64）

## 1. 需求

用户："到现在这个程度我觉得这个灯已经不能叫探照灯了，功能已经接近舞台灯光了，你觉得叫什么好，束光灯？"
→ 讨论后定：**叫「光束灯」**（中文舞台灯光标准词；「摇头灯」=电机连续摇头、「追光灯」=跟人、
「投光灯」=宽角泛光，都不准确），**旧纸名「探照灯」不再兼容**。

## 2. 改了什么（只改外部可见名）

| 位置 | 改动 |
| :--- | :--- |
| `convert_frame.mcfunction` | 地面框识别 `"探照灯"` → `"光束灯"`（**两种写法都改**：纯字符串 + `{text:"..."}`） |
| `convert_frame_ceiling.mcfunction` | 天花板框（吊装）识别同上 |
| `take_lamp_corner.mcfunction` | 回收返还的纸名 → `光束灯` |
| 客户端 `SearchlightPanelScreen` | 面板标题「探照灯控制」→「光束灯控制」 |
| 客户端 `ClientRenderPanelScreen` | L 面板分节标题 + 开关标签「探照灯」→「光束灯」 |
| 客户端 `SearchlightUi` | HiOre 版本提示文案 |
| 两个 README | 玩家可见的灯名 → 光束灯（首次出现标注"原探照灯"） |

**没改**：内部 tag（`airport_search_*`）、函数名（`search_*`）、脚本名（`gen_searchlight.py`）、
文档路径（`SEARCHLIGHT-*.md`）、历史决策记录（D41–D63 里的"探照灯"是内部类型名）。
原因：玩家看不到，改了只会让 39 个文件 / 70 处注释漂移。

## 3. 实机验证

测试服 25566（数据包 **26.31.0**）/ 客户端 **26.12.21**，用 RCON 造框验证（不依赖玩家手速）：

### 3.1 旧纸名不再转换（框和纸都保持原样）

```text
summon minecraft:item_frame 578.5 -48.0 276.5 {Facing:1b,Item:{id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"探照灯"}}}
→ Summoned new Item Frame
# 2 秒后：
execute as @e[type=item_frame,x=578,y=-48,z=276,distance=..1] run data get entity @s Item
→ {components: {"minecraft:custom_name": "探照灯"}, count: 1, id: "minecraft:paper"}   ← 原样
execute as @e[type=block_display,x=578,y=-48,z=276,distance=..1] run data get entity @s Pos
→ （空，没有生成任何灯体）
```

### 3.2 新纸名正常转换（5 展示 + 1 交互箱）

```text
summon minecraft:item_frame 579.5 -48.0 276.5 {Facing:1b,Item:{id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"光束灯"}}}
→ 框消失；同格出现 5 个 block_display（airport_search_head / rear / rot / box / body …）
  + 1 个 interaction（airport_search_power），共 6 件
```

### 3.3 回收返还新纸名

```text
execute as RSDPolarbear at @e[type=block_display,tag=airport_search_head,limit=1] run function airport:take_lamp_corner
clear RSDPolarbear minecraft:paper[minecraft:custom_name="光束灯"] 0
→ Found 1 matching item(s) on player RSDPolarbear
clear RSDPolarbear minecraft:paper[minecraft:custom_name="探照灯"] 0
→ Found 7 matching item(s)          ← 背包里历史遗留的旧纸，现在是废纸（按需求不兼容）
```

### 3.4 客户端文案

L 面板「客户端渲染」下的开关和「光束灯」分节都已改名：

![L 面板显示「光束灯」](2026-12-11-searchlight-rename-lpanel.png)

## 4. 构建

```text
python tools/build.py
  Mcoo-Lights-addition-26.31.0-datapack.zip  (109 文件, 95461 字节)
  datapack SHA-1: 3c52506b9fbcf6e665f2c8f9c03b8b4afbc38c8f

gradle -p client build
  client/build/libs/mcoo-lights-client-26.12.21+mc26.2.jar  (86856 bytes)
```

## 5. 注意事项

- **已摆放的灯不受影响**：改名只影响"纸 → 灯"的识别和回收返还的纸名；灯实体完全没动。
- **旧纸作废**：`探照灯` 纸放进展示框保持原样（不转换、不吞纸、不删框），回收也不会再产生它。
  玩家需要用铁砧把纸改成 `光束灯`。
- **发布说明要写清楚**改名和不兼容——这是外部契约变化，比功能更新更容易被忽略。
- 内部命名保持 `search` / `SEARCHLIGHT-*`，以后改灯时别按名字去全局替换。
