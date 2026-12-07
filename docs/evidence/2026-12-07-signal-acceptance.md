# 2026-12-07 T1 混合信号灯实机验收单（26.5.0）

> 状态：**待执行**（离线部分已通过，见 §2 与 `2026-12-07-hybrid-signal-check.md`；实机部分由玩家执行后回填）。
> 关联：`PLAN.md` T1、`docs/HYBRID-LAMP.md`、`REQUIREMENTS.md` §8 第 4–6 条、`docs/DISPLAY-RENDERING.md` §4 / §7。
> 填写规则：每项在「结果」列写 `通过` / `失败`，失败写现象一句话；截图存本目录，命名 `2026-12-07-hybrid-<朝向|场景>.png`；最后改顶部状态。

---

## 1. 环境

| 项 | 值 |
| :--- | :--- |
| Minecraft 版本 | 26.2 |
| 数据包 / 资源包版本 | 26.5.0（`VERSION`） |
| 模组 | 无（纯原版） |
| 单人 / 服务器 | |
| 测试坐标 | |
| 测试时间 | |

> 资源包**必须**是 26.5.0：26.5.0 整灯全用原版方块（`red_concrete` 等），**不需要资源包**；只有配置里的形状/颜色会变，不会有空白。

---

## 2. 离线预检（2026-12-07 已通过）

| 检查 | 命令 / 依据 | 结果 |
| :--- | :--- | :--- |
| JSON / `pack.mcmeta` / 函数引用 | `python tools/build.py --check` | 通过 |
| 16 条信号灯 summon 与公式一致（亮灯罩 red_concrete + brightness 全亮） | `python tools/check_transforms.py` | 通过 |
| 四朝向包围盒 1.1 × 0.45 × 0.2925、距墙 0.020、灯面朝外 | 同上 + `python tools/proto_signal_block.py --check` | 通过 |
| `pack_format` | 107（数据包）/ 88（资源包） | 一致 |
| `dist/` 两个 zip | `Mcoo-Lights-addition-26.5.0-{datapack,resourcepack}.zip` | 同版本、同一次构建 |
| 资源包 SHA-1 vs `docs/DEPLOY.md` | `e8c0f9db1542d084a165beaa229853e7ba38e8ad` | 一致 |
| 产物内容 | zip 内信号灯段 = 16 条 / 全 block_display / 无 item_display | 一致 |

> 离线只能证明数值自洽，**证明不了**贴图观感、4 件是否都渲染出来、回收返还、隔离行为——这些只能实机看。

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
summon minecraft:item_frame ~2 ~ ~ {Facing:4b}
summon minecraft:item_frame ~4 ~ ~ {Facing:5b}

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
| 1 | 北（Facing 2） | 4 件齐全（外壳 + 2 灰灯罩 + 1 红灯罩）；贴柱北面、灯面朝北、红灯全亮、水平不歪 | | 截图 |
| 2 | 南（Facing 3） | 同上，朝南 | | 截图 |
| 3 | 西（Facing 4） | 同上，朝西（东/西是最易拼错的一对） | | 截图 |
| 4 | 东（Facing 5） | 同上，朝东 | | 截图 |
| 5 | 右键回收 | **4 件全部消失**；拿回纸（名字不变）+ **对应类型**的框（发光框还发光框、普通框还普通框）；灯还在的格子里不该多出纸 | | 截图 / 聊天栏 |
| 6 | 相邻隔离 | 相邻两格各一盏，回收其中一盏 → 另一盏 4 件完好，纸/框不多不少 | | 截图 |
| 7 | 同格隔离 | 同一格再放一盏普通机场灯（地面框）：回收普通灯 → 信号灯不少件；再回收信号灯 → 普通灯不消失 | | 截图 |
| 8 | 天花板框 | 朝下框放同名纸：**不转换**，框和纸都在 | | 截图 |
| 9 | 反向保护 | 框里放**别的名字**的纸：不转换、不吞纸 | | 文字 |

> 通过标准：0–9 全绿。任一项失败即 T1 失败，按 §6 诊断后按 `docs/HYBRID-LAMP.md` §3.1.1 修，**不要手调 `translation`**。

---

## 5. 失败时的诊断命令

```mcfunction
# 当前有几盏灯、几个实体（kill 会报数量；先数再决定要不要清理）
kill @e[type=minecraft:block_display,tag=airport_signal_v1]
kill @e[type=minecraft:item_display,tag=airport_signal_v1]

# 看某一盏的实际变换 / 部件 / 朝向标签
data get entity @e[tag=airport_signal_v1,tag=airport_sig_housing,limit=1] transformation
data get entity @e[tag=airport_signal_v1,limit=1] Tags

# 看点击箱（灯心、来源框类型）
data get entity @e[type=minecraft:interaction,tag=airport_signal_interact,limit=1]
```

- **整灯空白 / 红灯罩不见** → 资源包不是 26.5.0，或 `paper.json` 的 CMD 30 没生效。
- **只有外壳、没有灯罩** → 灯罩的 `translation` 被推到壳里/墙里，查 §4 的件心表。
- **灯位置整体偏 0.5 格** → 把 `item_display` 的 `T` 套给了 `block_display`（`DISPLAY-RENDERING.md` §2.2 / §9）。
- **东、西拼不成形（三件各转各的）** → 用了「各自绕自己中心」的旧式，必须用枢轴式（§3.1.1）。
- **回收后隔壁灯少件 / 同格普通灯被删** → 检查结构件是不是被标了 `airport_lamp`（`HYBRID-LAMP.md` §5 第 3 条）。
- **回收拿错框类型** → 交互箱缺 `airport_src_glow/plain`（`take_signal` 现在从交互箱读）。
- **转换后地上多出纸** → 框内物品没清掉就 `kill`（`convert_now.mcfunction` 末两行），记录现象再决定是否改。

> 已知退化场景（不算失败）：**同一格的两面墙**各挂一盏信号灯时，两盏的实体都在同一个方块角，回收会整组删除并只返还一份纸/框。26.3.0 起既有，见 `docs/HYBRID-LAMP.md` §8。

---

## 6. 结论

- 结果：**待填**
- 截图清单：待填
- 下一步：T2 发布 / 修 T1 失败项
