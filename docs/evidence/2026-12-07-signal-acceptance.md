# 2026-12-07 T1 信号灯四朝向实机验收单

> 状态：**待执行**（离线预检已通过，见 §2；实机部分由玩家执行后回填）。
> 关联：`PLAN.md` T1、`REQUIREMENTS.md` §8 第 4–6 条、`docs/SIGNAL-LAMP.md`「测试清单」、`docs/DISPLAY-RENDERING.md` §4 / §7。
> 填写规则：每项在「结果」列写 `通过` / `失败`，失败写现象一句话；截图存本目录，命名 `2026-12-07-signal-acceptance-<朝向|场景>.png`；最后改顶部状态。

---

## 1. 环境

| 项 | 值 |
| :--- | :--- |
| Minecraft 版本 | 26.2 |
| 数据包 / 资源包版本 | 26.3.0（`VERSION`） |
| 模组 | 无（纯原版） |
| 单人 / 服务器 | |
| 测试坐标 | |
| 测试时间 | |

> 资源包**必须**是 26.3.0，否则 `airport:item/item_vehicle_red` 缺失，框消失原地空白（`REQUIREMENTS.md` §2 形态 C）。

---

## 2. 离线预检（2026-12-07 已通过，可复核）

| 检查 | 命令 / 依据 | 结果 |
| :--- | :--- | :--- |
| JSON / `pack.mcmeta` / 函数引用 | `python tools/build.py --check` | 通过 |
| 8 条信号灯 `summon` 与契约一致（CMD=20） | `python tools/check_transforms.py` | 通过 |
| 四朝向包围盒（灯面朝外、距墙 0.020 格、尺寸 1.1×0.45） | 同上 | 通过 |
| `pack_format` | 107（数据包）/ 88（资源包） | 一致 |
| `dist/` 两个 zip | `Mcoo-Lights-addition-26.3.0-{datapack,resourcepack}.zip` | 同版本、同一次构建 |
| 资源包 SHA-1 vs `docs/DEPLOY.md` | `39e2724834a8595ae09d8b6899690d225371a33e` | 一致 |

> 离线只能证明数值自洽，**证明不了**贴图朝向、`light_emission` 观感、回收与隔离行为——这些只能实机看。

---

## 3. 搭台命令（创造模式，站平地后一次性粘贴）

```mcfunction
# 纸（名字必须完全一致）+ 两种框
give @s minecraft:paper[minecraft:custom_name="公路-机动车灯红"] 8
give @s minecraft:glow_item_frame 4
give @s minecraft:item_frame 4

# 四面柱子：柱 = ~3 ~ ~，每面各挂一个空框（Facing 2/3/4/5）
setblock ~3 ~ ~ minecraft:stone
summon minecraft:glow_item_frame ~3 ~ ~-1 {Facing:2b}
summon minecraft:glow_item_frame ~3 ~ ~1 {Facing:3b}
summon minecraft:glow_item_frame ~2 ~ ~ {Facing:4b}
summon minecraft:glow_item_frame ~4 ~ ~ {Facing:5b}

# 天花板（朝下）框：不转换、不吞纸
setblock ~3 ~2 ~ minecraft:stone
summon minecraft:item_frame ~3 ~1 ~ {Facing:0b}

# 相邻两格（回收隔离用）：2 格宽墙 + 两个朝南框
fill ~6 ~ ~ ~7 ~ ~ minecraft:stone
summon minecraft:item_frame ~6 ~ ~1 {Facing:3b}
summon minecraft:item_frame ~7 ~ ~1 {Facing:3b}
```

然后用纸右键每个框放进去（这才是玩家真实路径；`tick` 只在**下一个 tick** 转换）。若 `/give` 的自定义名语法在本版本报错，改用铁砧改名。

---

## 4. 验收项

| # | 检查项 | 判定标准 | 结果 | 证据 |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `/reload` | 聊天栏无 `Failed to load function`；`latest.log` 无相关报错 | | 日志行 |
| 1 | 北（Facing 2） | 灯贴在柱北面、灯面朝北、红灯亮、水平不歪 | | 截图 |
| 2 | 南（Facing 3） | 同上，朝南 | | 截图 |
| 3 | 西（Facing 4） | 同上，朝西（东/西是最易写反的一对） | | 截图 |
| 4 | 东（Facing 5） | 同上，朝东 | | 截图 |
| 5 | 右键回收 | 灯整体消失；拿回纸（名字不变）+ **对应类型**的框（发光框还发光框、普通框还普通框） | | 截图 / 聊天栏 |
| 6 | 相邻隔离 | 相邻两格各一盏，回收其中一盏 → 另一盏完好；纸/框不多不少 | | 截图 |
| 7 | 天花板框 | 朝下框放同名纸：**不转换**，框和纸都在 | | 截图 |
| 8 | 反向保护 | 框里放**别的名字**的纸：不转换、不吞纸 | | 文字 |

> 通过标准：0–8 全绿。任一项失败即 T1 失败，按 §6 诊断后按 `docs/DISPLAY-RENDERING.md` 修公式，**不要手调 `translation`**。

---

## 5. 失败时的诊断命令

```mcfunction
# 本次转换生成了几条信号灯（应等于你放了几盏）
kill @e[type=minecraft:item_display,tag=airport_signal_v1]

# 看某一盏的实际变换 / 标签（先别 kill 的时候查）
data get entity @e[type=minecraft:item_display,tag=airport_signal_v1,limit=1] transformation
data get entity @e[type=minecraft:item_display,tag=airport_signal_v1,limit=1] Tags

# 看点击箱
data get entity @e[type=minecraft:interaction,tag=airport_signal_interact,limit=1]
```

- **灯在但看不见 / 空白** → 资源包不是 26.3.0，或 `paper.json` 的 CMD 20 没生效。
- **灯位置整体偏 0.5 格** → 把 `block_display` 的 `T` 套给了 `item_display`（`DISPLAY-RENDERING.md` §2.2 / §9）。
- **东、西背对玩家** → `+90°` / `−90°` 写反（§2.3）。
- **回收后隔壁没了** → 用了大半径，回到 `distance=..0.1` + `align xyz`（§7，铁律五）。
- **转换后地上多出纸** → 框内物品没清掉就 `kill`，记录现象，再决定是否改 `convert_now.mcfunction` 末两行。

---

## 6. 结论

- 结果：**待填**
- 截图清单：待填
- 下一步：T2 发布 / 修 T1 失败项
