# 2026-12-11 探照灯张角/射程全服共享（数据包 26.29.0 + 客户端 26.12.18，D61）

## 1. 需求

用户："一位玩家对探照灯张角和距离的调节有没有办法同步给所有玩家"。

原来的实现（26.26.0–26.28.0）把射程/张角存在**每个客户端**的 `config/mcoo_lights_beam.txt`，
只影响本机画面；同一个灯，不同玩家可以调出不同光柱。用户要的是**全服一份**。

**硬约束**（不能违反）：

- 数据包是唯一必需发布物，纯原版可玩；**不能要求安装服务端模组**；
- 客户端模组是纯客户端，**不能自定义网络包**；
- 原版数据包**不能写文件**，也**没有"下发文件"通道**（服务器资源包只能登录时下载 + 要玩家确认，做不了实时配置）。

能用的只有**原版协议本来就会同步的实体元数据**（`Tags` / 自定义 NBT / 计分板 / storage 都不同步）。

## 2. 方案

```text
右键面板改张角/射程
        │  停手 10 tick（防抖）后发两条命令：先 fov 后 range
        ▼
/trigger airport.fov set <15|30|45|60>
/trigger airport.range set <10..200>
        ▼  （tick 每 tick enable；只按 airport.range=10.. 轮询）
ui_beam_apply（执行者=玩家，位置=玩家）
        │  取 4.5 格内最近的 airport_search_power 交互箱
        ▼
search_beam_publish（位置=底座箱）
        │  function search_beam_bus_ensure：同格没有总线就 summon 一个
        │  execute store result storage airport:beam args.{range,fov}
        ▼
search_beam_name（宏，单行，必须带 $(变量)）
        │  data modify … CustomName set value {text:"mcoo_beam $(range) $(fov)"}
        ▼
0 尺寸“数据交互箱” airport_search_bus 的 CustomName
        ▼  （实体元数据原版自动同步给所有追踪到它的客户端）
所有客户端：BeamConfigStore 每 20 tick 扫玩家 208 格内 interaction →
            解析 CustomName → 内存缓存 → 光束长度/张角 + 遮挡射线都用它
```

### 2.1 为什么是 0 尺寸 interaction

| 载体 | 问题 |
| :--- | :--- |
| 可点击底座箱的 `CustomName` | **Jade 会把 CustomName 当实体名显示**（实测 `CustomNameVisible:0b` 照样显示），玩家瞄准底座就能看到 `mcoo_beam 137 60` 这种内部串 |
| marker | 原版 `marker` 的客户端追踪范围是 0，**不会发给客户端**（而且没有碰撞盒也没法验证） |
| 0 尺寸 interaction | 有碰撞盒尺寸（0×0）→ 原版不渲染、Jade 指不到；但 `interaction` 是必须同步给客户端的实体类型 → **元数据照样下发** |

实测：`summon minecraft:interaction ~ ~ ~ {width:0.0f,height:0.0f,response:0b,Tags:["airport_search_bus"]}`
之后，客户端能读到它的 `CustomName`（面板读回共享值就是证据）。

### 2.2 协议细节（踩过的三个坑）

1. **字符串不是组件**：`CustomName` 写成 `'{"text":"mcoo_beam 100 45"}'` 会被原版当**字面文本**
   （Jade 显示一整串 JSON、客户端 `getString()` 拿到的也是带大括号的串，前缀匹配失败 → 永远回退默认值）。
   必须写文本组件 `{text:"mcoo_beam 100 45"}`（`data get` 会归一化成 `"mcoo_beam 100 45"`）。
2. **宏函数每行都必须带 `$(变量)`**：第一版把"没有总线就 summon"也写进宏文件，原版直接拒绝加载
   （`Failed to load function airport:search_beam_name … No variables in macro`），整条链路静默失败。
   现在拆成普通函数 `search_beam_bus_ensure` + 单行宏 `search_beam_name`。
3. **两条 trigger 的 tick 边界**：数据包只按 `airport.range` 轮询。如果先发 range 再发 fov、且两条命令
   恰好跨 tick，range 会带着 `fov=0` 被消费（回退 45°），随后的 fov 永远不会发布。改成**先发 fov 再发 range**：
   fov 单独到达时不被消费（range 还是 0），等 range 到了两个值都在。

### 2.3 清理与默认值

- `tick` 只在有玩家改值时才工作；平时零开销（两条 `enable` + 一条按分数预过滤的 `execute`）。
- 回收：`search_pickup_at` 末尾加一行删总线（`positioned ~0.5 ~ ~0.5`、半径 **0.9**：
  吊装箱在 y+0.75 也够，相邻灯 ≥1 格不会误删）。
- 修复：只补底座箱，不补总线；**下次有人改值时懒创建**。
- 没有总线的灯 = 默认 **100 格 / 45°**，新灯天然一致（不再有本地文件"同坐标继承旧值"的残留问题）。
- 客户端**删掉** `BeamConfigStore` 的本地文件读写与残留清理；旧文件可以手动删，不再读取。

## 3. 实机验证

环境：测试服 25566（数据包 **26.29.0**，105 文件）/ 客户端 **26.12.18** + HiOre 26.52.60；
测试灯：吊装探照灯 `(579,-39,272)`（`airport_search_ceiling`、`dir_1`、`ptilt_m30`），
玩家在底座箱前 `(579.5,-40,274.5)` 视角 `180 / -7.3`。

### 3.1 数据包侧（RCON）

```text
# 先 fov 后 range（模拟客户端两条命令）
scoreboard players set RSDPolarbear airport.fov 30
scoreboard players set RSDPolarbear airport.range 77
# 下一 tick：
execute as @e[type=interaction,tag=airport_search_bus,limit=1] run data get entity @s CustomName
  → "mcoo_beam 77 30"
scoreboard players get RSDPolarbear airport.range  → 0（已消费）
```

- fov 单独到达（range 还是 0）时总线**不变**、fov 分数保留 → 等 range 到达后一起发布；
- `/reload` 无 `Failed to load function`。

### 3.2 面板 → 服务端（客户端写入）

| 操作 | 总线值 |
| :--- | :--- |
| 面板点「张角 60°」（此时 77 格） | `mcoo_beam 77 60` |
| 拖射程滑条到 180 | `mcoo_beam 180 60` |

### 3.3 服务端 → 客户端（别人改，本机跟着变）

RCON 直接改总线（等价于另一个玩家发布）：

```text
data modify entity @e[type=interaction,tag=airport_search_bus,limit=1] \
  CustomName set value {text:"mcoo_beam 40 20"}
```

同机位 2 秒内光柱从 180 格/60° 变成 40 格/20°（客户端每 20 tick 扫一次总线，不需要开面板）。

`180 格 / 60°`：

![180 格 / 60° 光柱](2026-12-11-searchlight-beam-sync-180-60.png)

外部改成 `40 格 / 20°` 后同机位（未碰面板）：

![40 格 / 20° 光柱](2026-12-11-searchlight-beam-sync-40-20.png)

### 3.4 客户端重启后仍读同一份（没有本地文件）

先在面板上把值调成 `133 格 / 30°`（总线 `mcoo_beam 133 30`），然后杀掉客户端、装新 jar 重启、重新进服，
右键灯：

![重启后面板读回 133 格 / 30°](2026-12-11-searchlight-beam-sync-panel.png)

（旧版行为：值来自本机 `config/mcoo_lights_beam.txt`；26.12.18 起本地文件已删除，值只能来自服务端。）

拖动射程时的面板（180 格 / 60°，客户端乐观写 + 总线一致）：

![面板拖到 180 格 / 60°](2026-12-11-searchlight-beam-sync-panel-drag.png)

### 3.5 可见性（纯原版 / Jade）

瞄准底座箱、总线已存在（`mcoo_beam 91 30`）时，画面**没有任何名字牌**：

![瞄准底座无名字牌](2026-12-11-searchlight-beam-sync-noname.png)

> 对照：把值写在**可点击底座箱**上时，Jade 会把它当实体名显示（本次已改掉）。

### 3.6 回收/默认值

```text
# pickup 里新增的那一行（generator 生成）
execute as @e[type=block_display,tag=airport_search_head,limit=1] at @s \
  positioned ~0.5 ~0.75 ~0.5 run kill @e[type=interaction,tag=airport_search_bus,distance=..0.9]
  → Killed mcoo_beam 40 20
```

总线没了之后，面板回到默认 `100 格 / 45°`，光柱变长变宽（同机位对比 3.3 的 40/20）。

### 3.7 服务端开销实测（顺手）

环境：测试服 25566，1 名玩家在线；已加载区块内 **60 个 `interaction`**（每盏灯 1 个，`/execute if entity` 计数）
+ **188 个 `airport_lamp` 展示实体**；数据包 26.29.0，无其它玩家。

| 场景 | tick 平均 | P50 / P95 / P99 |
| :--- | :--- | :--- |
| 空转（玩家在灯附近，机制常驻；无改值） | **6.0–6.1 ms** | 5.5 / 8.9 / 14.9 ms |
| 压测（玩家在灯前，8.0 s 写 138 次射程 → ≈17 次发布/秒） | **6.9 ms** | 6.2 / 9.8 / 20.5 ms |

- 一次完整发布（`/trigger` 消费 → 最近底座箱选择器 → storage → 宏 → `data modify` → 实体元数据广播）
  约 **0.05 ms**（差值 0.8 ms ÷ 17 次/秒；总量在 ±0.8 ms 的测量噪声内，只有量级可信）。
  真实交互有 10 tick 防抖，最多约 2 次/秒，即 ≈0.1 ms/s。
- 常驻部分（每 tick 3 条只针对玩家的选择器）分辨不出来，属于噪声级：没有实体扫描、没有区块加载。
- 唯一随规模增长的是发布时的 `@e[type=interaction,tag=airport_search_power,distance=..4.5]`——
  原版选择器没有空间索引，会过滤已加载实体；只在改值瞬间发生，且与原有「开关/转向」用的是同一种写法。
- 每个"被调过"的灯只多 **1 个 0 尺寸 `interaction`**（不 tick、不渲染、不碰撞）；没调过的灯没有。
- 广播本身是原版实体元数据同步（每次改值 1 个包，几十字节），不是自定义协议。

## 4. 改动文件

| 侧 | 文件 | 作用 |
| :--- | :--- | :--- |
| 数据包 | `load.mcfunction` | 新增 `airport.range` / `airport.fov` 两个 trigger 目标 |
| 数据包 | `tick.mcfunction` | 每 tick enable + 按 `airport.range=10..` 轮询 `ui_beam_apply` |
| 数据包 | `ui_beam_apply.mcfunction` | 取最近底座箱、调发布、清分（fov 兜底 45） |
| 数据包 | `search_beam_publish.mcfunction` | 确保总线 + 装 storage 参数 + 调宏 |
| 数据包 | `search_beam_bus_ensure.mcfunction` | 同格没有 `airport_search_bus` 就 summon 0 尺寸 interaction |
| 数据包 | `search_beam_name.mcfunction` | 单行宏，写 `CustomName` 文本组件 |
| 数据包 | `tools/gen_searchlight.py` → `search_pickup_at.mcfunction` | 回收时连带删总线 |
| 客户端 | `client/BeamConfigStore.java` | 本地文件 → 服务端总线缓存（每 20 tick 扫 208 格）；`setLocal` 乐观写；`refreshAt` 面板即时读 |
| 客户端 | `SearchlightCone.java` / `McooLightsClient.java` | 去掉 `loadConfigs()`；`setConfig` = `setLocal` |
| 客户端 | `ui/SearchlightPanelScreen.java` | 注释改「全服共享」；改值走防抖 + `/trigger`（fov 先发）；关面板补发 |
| 文档 | `client/AGENTS.md` 铁律二 | 明确允许读实体 `CustomName`（同步元数据） |
| 文档 | `client/docs/SEARCHLIGHT-BEAM.md` §2.1 / `SEARCHLIGHT-PANEL.md` / `CLIENT-SETTINGS-PANEL.md` | 新语义 |

## 5. 构建

```text
python tools/build.py
  Mcoo-Lights-addition-26.29.0-datapack.zip  (105 文件, 93009 字节)
  datapack SHA-1: 91497ddd24c97e30435abc06e119cb8969c6d68a

gradle -p client build
  client/build/libs/mcoo-lights-client-26.12.18+mc26.2.jar  (85791 bytes)
```

## 6. 注意事项 / 已知行为

- **需要双方都升级**：数据包 26.29.0 负责写总线；客户端 26.12.18 负责读。旧客户端（≤26.12.17）
  仍按自己的本地文件画，不会崩、也不会跟随全服值。
- 共享的是**张角/射程**；**开关/转向/俯仰**仍是原来的 `/trigger airport.ui`（本来就是服务端状态，所有人一致）。
- 每次改值会在玩家聊天里留一条 `/trigger` 反馈（原版行为，见 NEW-SESSION §2 任务 2）；面板已做 10 tick 防抖，
  拖滑条时只在停手后发一次。
- 总线是实体，跟灯同格；`/kill @e[type=interaction]` 之类的粗暴清理会把它一起删掉，灯回到默认值（无害，
  下次改值自动重建）。
- 同一盏灯多人同时改 = 后发者覆盖；总线只有一份，语义就是"全服一份"。
- 无总线的旧灯（老存档）默认 100/45，第一次有人在面板上改值时才创建总线。
