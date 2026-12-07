# 原版灯光扩展 (Mcoo-Lights-addition) — 地面展示框 → 灯具

纯原版客户端（不需要装 mod）：**资源包**（模型/贴图）+ **数据包**（把展示框换成灯具）。

目前包含**机场灯光**一套（11 种，含 PAPI）+ **墙面信号灯** 1 种（公路-机动车灯红），后续会继续扩展其它类型的灯光（室内、道路、景观等），命名空间仍为 irport（历史原因，不影响使用）。

## 机场灯光（第一批，10 种）

把普通纸用铁砧改名成下面任意一种，放进**放在地面上**的物品展示框即可。

| 名字 | 外形 | 灯罩 |
|---|---|---|
| `白色跑道边线灯` | 立式（4×4 底盘桩 + 2×2 灯体 + 4×4 顶盖） | 4×2 白 |
| `黄色跑道边线灯` | 立式 | 4×2 黄 |
| `蓝色滑行道边线灯` | 立式 | 4×2 蓝 |
| `白色跑道中线灯` | 扁平（8×8 底座 + 6×6 压边） | 2×2 白 |
| `红色跑道中线灯` | 扁平 | 2×2 红 |
| `绿色滑行道中线灯` | 扁平 | 4×4 绿 |
| `快速出口滑行道指示灯` | 扁平 | 2×2 黄 |
| `跑道接地带灯` | 扁平 | 4×4 白 |
| `侧边短排灯` | 扁平 | 4×4 红 |
| `跑道端灯` | 长条（柱脚 + 立柱 + 横条 + 盖顶） | 北侧 2 绿 / 南侧 1 红 |
| `公路-机动车灯红` | 墙面横向三灯罩 | 红灯亮（自发光） |

端灯会**自动朝向**放下的玩家：绿灯面朝你（四个朝向各有一套预旋转模型）。

`公路-机动车灯红` 只能贴在**墙上**（Facing 2/3/4/5），灯面自动朝外；贴在**天花板朝下**的框里不转换。渲染用 `item_display` + 物品模型，不占方块模型档位，实现细节见 `docs/SIGNAL-LAMP.md`。

> 灯罩尺寸约定：**进近灯光**用大灯罩（4×4，从天上看得清）；**跑道面/地面灯具**用小灯罩（2×2，够用不抢眼）。

## 使用

1. 纸改名（名字必须完全一致）。
2. 把纸放进**朝上**的展示框（`Facing=1`，即平放在地面）。
3. 下一个游戏刻：框消失，原地出现灯具。
4. 对着灯**右键**：灯消失，纸 + 原来那个展示框一起回到背包（普通框还普通框、发光框还发光框）。
5. 贴在**墙上 / 天花板**上的框：普通机场灯不转换，仍然是框 + 纸；只有 `公路-机动车灯红` 会在墙面框里转成信号灯（天花板朝下的框仍不转换）。
6. 纸本身在任何地方都是普通纸，没有特殊模型。

## 渲染实现

每盏灯 = **两个 `block_display`**（灯体 + 灯罩）+ 一个 `interaction`（点击箱）。

### 载体方块（关键）

展示实体自身没有模型，要用 `block_state` 借一个方块来渲染。这个"载体方块"本身在世界里必须看不见，并且**不能自发光**（自发光会被算进展示实体的亮度，导致底座发亮）。

| 用途 | 载体方块 | 说明 |
|---|---|---|
| 立式灯体 | `minecraft:barrier[waterlogged=false]` | barrier 世界内不可见 |
| 中线灯体 | `minecraft:barrier[waterlogged=true]` | 同上，两个状态各一个模型 |
| 端灯灯体（r0/r180） | `minecraft:structure_void` | 不可见 |
| 端灯灯体（r90/r270） | `minecraft:light[level=0]` | level 0 不发光 |
| 所有灯罩 | `minecraft:light[level=N]` | 灯罩本来就全亮，发光等级无所谓 |

### 亮度

- **灯体**：不设置 `brightness` → 跟随环境光（晚上会暗）。
- **灯罩**：`brightness:{block:15, sky:15}` → 强制全亮，看起来是发光的。

### 其他

- 灯体模型元素带 `"shade": false`（端灯）以避免面朝向阴影造成四个朝向亮度不一致。
- 贴图 64×64，金属有拉丝/接缝/螺栓，灯罩有径向渐变。
- 位置：`block_display` 模型原点在方块角，实体必须落在整数坐标（`align xyz` / 召唤时写 `x.0`）。
- 视距：所有灯具展示实体带 `view_range:4.0f`（默认 1.0 ≈ 64 格），约 256 格内可见；
  实际上限还受服务端实体跟踪距离与客户端视距/实体距离设置限制。

## 模型档位表

`assets/minecraft/blockstates/light.json`（灯罩）：

| level | 模型 |
|---|---|
| 1 / 2 / 7 / 15 | `end_lens_r2` / `_r1` / `_r0` / `_r3`（端灯四朝向） |
| 3 | `retil_lens_yellow`（快速出口指示灯） |
| 4 | `retil_lens_white`（白色跑道中线灯） |
| 6 | `centerline_lens_red`（侧边短排灯） |
| 9 | `centerline_lens_green`（绿色滑行道中线灯） |
| 10 | `centerline_lens_white`（跑道接地带灯） |
| 11 | `retil_lens_red`（红色跑道中线灯） |
| 12 / 13 / 14 | `edge_light_lens_blue` / `_yellow` / （无后缀，白） |
| 0 | `end_body_r1`（端灯灯体 r90/r270） |
| 5 / 8 | 空闲 |

`assets/minecraft/blockstates/barrier.json`：`waterlogged=false` → 立式灯体，`waterlogged=true` → 中线灯体。
`assets/minecraft/blockstates/structure_void.json`：→ 端灯灯体 r0。

## 数据包逻辑

```
tick
 ├ convert_frame            # 地面框：读纸名字（字符串/文本组件两种写法都兼容）
 │  └ convert_<light>       # 打标签：种类 + 灯型 + 端灯的朝向
 │     └ convert_now        # 生成灯体 + 灯罩 + interaction，清空物品，删掉展示框
 └ convert_frame_wall       # 墙面框（Facing 2/3/4/5）：只认「公路-机动车灯红」
    └ convert_sig1          # 打 airport_signal_v1 标签
       └ convert_now        # 生成 1 个 item_display + 1 个 interaction

take_lamp                   # 右键实体时触发（advancement 过滤 entity_type=interaction）
 └ take_lamp_ray            # 从视线点找最近的 interaction
    └ take_lamp_step        # 按交互箱上的 airport_signal_interact 分流
       ├ take_signal        # 信号灯：align 到方块角，按 0.1 精确还纸/还框/删除
       └ take_lamp_floor    # 普通灯：删交互箱 → align → take_lamp_corner
          └ take_lamp_corner   # 按标签还纸/还框，删掉该格 0.2 内的灯体灯罩
```

## 目录

```
resourcepack/
  pack.mcmeta                                       pack_format 88
  assets/airport/models/block/*.json                灯体/灯罩模型（方块）
  assets/airport/models/item/*.json                 物品模型（信号灯、灯罩）
  assets/airport/textures/block/*.png               64×64 贴图
  assets/minecraft/blockstates/{light,barrier,structure_void}.json
  assets/minecraft/items/paper.json                 paper 的 CMD 分派（20 = 信号灯）
datapack/
  pack.mcmeta                                       pack_format 107 / [107,1]
  data/minecraft/tags/function/tick.json
  data/airport/function/*.mcfunction                转换 / 回收逻辑
  data/airport/advancement/pickup_lamp.json         右键 interaction 触发回收
dist/Mcoo-Lights-addition-<版本>-{resourcepack,datapack}.zip
```

## 仓库

仓库地址：https://github.com/RSDPolarbear/Mcoo-Lights-Addition

| 分支 | 内容 |
|---|---|
| main | 说明文档 + 资源包/数据包两套源码 |
| esourcepack | 只有资源包源码（pack.mcmeta + ssets/） |
| datapack | 只有数据包源码（pack.mcmeta + data/） |
| Releases | 打包好的两个 zip |

## 下载

到 [Releases](https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases) 下载：

- `Mcoo-Lights-addition-<版本>-resourcepack.zip` —— 资源包（客户端）
- `Mcoo-Lights-addition-<版本>-datapack.zip` —— 数据包（服务端）

## 安装

- 资源包：客户端启用，或作为服务端资源包下发（建议 `require-resource-pack=true`，
  否则没装包的玩家会看到"框消失、原地什么都没有"）。
- 数据包：放进 `world/datapacks/`，重启或 `/reload`。
- 两者缺一不可。

## 已知限制

- 灯是展示实体，不是方块：不能挖、没有碰撞、不提供真实照明。
- 同一格只能有一盏灯（回收按格子处理）。
- 端灯朝向在转换瞬间由最近的玩家决定，放下后转不了。
- 载体方块档位有限：`light` 16 个 level（已用 14 个，剩 5、8）+ barrier 2 个 + structure_void 1 个。
  再加灯要先用掉剩余档位，或再找一个不可见方块当载体。
- 信号灯走 item 模型（CMD 20），**不占档位**；但只能装在墙面，灯宽 1.1 格会伸出所在方块。

## 扩展方式（加灯型/颜色）

**A. 方块模型（占档位，适合地面/机场灯）**

1. 加贴图（`lens_<color>_top/side.png`，64×64）。
2. 加模型（灯体 + 灯罩，灯罩必须单独一个模型）。
3. 在对应 blockstate 里占一个空闲档位。
4. 数据包：`convert_frame` 加名字判断 → 新建 `convert_<name>` 打标签 → `convert_now` 加对应的灯体/灯罩 summon
   → `take_lamp_corner` 加对应的还纸分支。

**B. 物品模型（不占档位，适合任意朝向/墙面灯）**

1. 在 `assets/airport/models/item/` 建模型，像素坐标 ×16（1 格 = 16）。
2. `assets/minecraft/items/paper.json` 里加一个 `range_dispatch` 阈值（如 CMD 20）。
3. 数据包：`item_display` 的 item 写 `custom_model_data {floats:[阈值]}`，变换按 `docs/SIGNAL-LAMP.md` 的公式算。
4. 回收时该 `item_display` 的实体位置在方块角，按 0.1 格删除即可。

## 版本规则

版本号格式 `YY.F.B`：

| 段 | 含义 | 示例 |
|---|---|---|
| `YY` | 年份后两位 | `26` = 2026 年 |
| `F` | 可感知的功能更新，累计计数 | 新增灯具类型、改模型、改材质 = +1 |
| `B` | BUG 修复，累计计数 | 只修问题、不改外观 = +1 |

**F 和 B 都是累计值，彼此不重置**；只有跨年（`YY` 变化）时两者一起归零。

示例：

```
26.1.0   第一版功能：11 种机场灯光
26.2.0   新增 PAPI 灯（动态红白、四向朝向、正面检测、客户端联动）
26.2.1   PAPI 外观调整（灯罩缩小、横梁变薄、无缝贴图、灯头贴边）+ 无玩家/背面全白 + 回收修复
26.1.1   修了一个 bug
26.2.1   又加了一种灯（F 累加，B 保持）
26.2.2   又修了一个 bug
26.3.0   新增公路-机动车灯红（墙面信号灯，item 模型 + 四朝向）
27.0.0   2027 年第一版（F、B 归零）
```

26.2.2   修复灯体被统一放大 1.6667 倍的问题（该缩放只应作用于 PAPI）
26.3.0   新增公路-机动车灯红（墙挂信号灯，item_display + CMD 模型，不占方块档位）

当前版本：**26.3.0**。