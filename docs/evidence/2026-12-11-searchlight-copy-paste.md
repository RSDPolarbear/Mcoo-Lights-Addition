# 2026-12-11 「灯光参数复制器」实机验证（数据包 26.32.0 + 客户端 26.12.22，D65）

## 1. 需求与拍板

用户 2026-12-11：左键空闲，拿指定工具**蹲下左键 = 复制**一盏灯的数据、**左键另一盏 = 粘贴**。
四项拍板：

| # | 决策 |
| :--- | :--- |
| 1 | 工具 = **紫水晶碎片 + 铁砧改名「灯光参数复制器」**（客户端判 `custom_name`） |
| 2 | 复制范围 = 张角 / 射程 / 亮度 / **绝对朝向** / 俯仰 / 开关 |
| 3 | 粘贴 = **覆盖全部字段**（只对与目标不同的字段发 trigger） |
| 4 | 剪贴板 = **只存内存** |

## 2. 实现清单

| 位置 | 改动 |
| :--- | :--- |
| `client/.../client/SearchlightCopyTool.java` | 新文件：工具识别、认灯、复制/粘贴、动作条、按住去抖 |
| `client/.../mixin/SearchlightCopyMixin.java` | 新文件：`MultiPlayerGameMode.attack` HEAD，工具 + 命中灯 → cancel |
| `client/.../mixin/MinecraftTickMixin.java` | 每 tick 调 `SearchlightCopyTool.tick`（松开攻击键重置“本次按下已处理”） |
| `client/.../resources/mcoo_lights.mixins.json` | 注册 `SearchlightCopyMixin` |
| 数据包 `load.mcfunction` | 新增 `airport.dir` / `airport.power` trigger objective |
| 数据包 `tick.mcfunction` | enable + 轮询两条新 trigger |
| 数据包 `ui_dir_apply.mcfunction` | 新增：1..16 → 0..15 档，定位交互箱 → 灯罩 |
| 数据包 `ui_power_apply.mcfunction` | 新增：1 开 / 2 关 |
| 数据包 `search_power_on_at/off_at.mcfunction` | 新增：绝对电源（含红石锁） |
| 数据包 `search_toggle_at.mcfunction` | 改为复用上述两个绝对电源函数（行为不变） |
| 数据包 `search_set_dir_<0..15>_lens.mcfunction` | 生成器新增 16 个：保留当前俯仰、设 target 朝向、落姿态 |
| `tools/gen_searchlight.py` | 新增 `set_dir_lines` / `set_dir_path` 并写入 16 个函数 |

## 3. 实机环境

- 测试服 `E:\Minecraft\PCL\airport-test-server`（25566 / RCON 25575），数据包 **26.32.0**（sync 129 文件）。
- 客户端实例 `E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3`，客户端 **26.12.22** + HiOre 26.52.60。
- 测试灯（RCON 造框，光束灯纸名`光束灯`）：
  - 地面 A `(504,100,340)`、B `(500,100,340)`、C `(508,100,340)`；
  - 吊装 D `(476,101,340)`（天花板支撑 `(476,102,340)`）；
  - 旧测试灯 `(470/472/474,100,340)` 用于补充电源/按住测试。
- 操作：`tp` 定位 + 潜行/左键由 `_launch` 脚本注入；左键瞄准底座交互箱（0.5×0.25，F3+B 可见）。

## 4. 结果

### 4.1 复制（A 灯六参数）

A 灯先经 RCON 调成 **60°/180 格/40%、方向 135°（dir_6）、俯仰 −30°（ptilt_m30）、关**：

```text
execute positioned 504.5 100 340.5 as @e[type=minecraft:block_display,tag=airport_search_head,distance=..1] run data get entity @s Tags
→ ["airport_search_head","airport_lamp","airport_search_rot","airport_lens","airport_ptilt_m30",
   "airport_search_off","airport_light_search","airport_dir_6"]
execute ... as @e[type=minecraft:interaction,tag=airport_search_bus,distance=..1] run data get entity @s CustomName
→ "mcoo_beam 180 60"
execute ... tag=airport_search_bus_light ... → "mcoo_beam_light 40"
```

潜行 + 左键 A，客户端日志：

```text
[02:37:42] [Render thread/INFO]: 复制光束灯 BlockPos{x=504, y=100, z=340}：
  60°/180格/40% 朝向135° 俯仰-30° 关
```

动作条：`已复制 60°/180格/40% 朝向135° 俯仰-30° 关`（截图 `_launch/shots/copy-test-10.png`、`final-copy.png`）。

### 4.2 粘贴（B / C / 吊装 D）

普通左键 B（原默认 45°/100/100/0°/+15°/开）：

```text
[02:38:14] [Render thread/INFO]: 粘贴光束灯 BlockPos{x=500, y=100, z=340}：
  60°/180格/40% 朝向135° 俯仰-30° 关（发 6 条 trigger）
```

B 服务端 `data get` 与 A 完全一致：`airport_dir_6` / `airport_ptilt_m30` / `airport_search_off` /
`mcoo_beam 180 60` / `mcoo_beam_light 40`。聊天出现 6 条 trigger 反馈
（dir/ui/power/fov/range/beamlight），动作条 `已粘贴 60°/180格/40% 朝向135° 俯仰-30° 关`
（截图 `_launch/shots/paste-test-3-pasted.png`）。

C 未粘贴前保持默认（`airport_dir_0` / `ptilt_p15` / 无总线）；粘贴后与 A 一致
（`paste-test-7-C-pasted.png`）。吊装 D 粘贴后 `airport_dir_6` + `airport_ptilt_m30` +
`airport_search_off` + 两条总线，与地面灯完全一致（截图 `ceiling-test-3-close.png`）。

### 4.3 同值与部分差异

```text
[02:40:45] 粘贴 B：...（发 0 条 trigger）   ← 六字段全同
[02:42:01] 粘贴 (472,100,340)：45°/100格/100% 朝向0° 俯仰+15° 开（发 1 条 trigger）
            → 目标原为关，只补 airport.power=1；off 标签移除、brightness 15
```

### 4.4 空剪贴板 / 无工具 / 按住

- 客户端重启后剪贴板为空，普通左键 B：动作条 `剪贴板为空：潜行 + 左键复制一盏光束灯`，
  无命令、无日志（`empty-test-3.png`）。
- 切到非工具（纸）后左键吊装灯：无“调试/复制”日志、无动作条，走原版（放行）。
- 潜行 + 按住左键 2 秒：只产生 **1 条**复制日志（`02:42:16`）；期间 `attack` 每 tick 被调，
  由“本次按下已处理 + 松开重置”去抖（`_launch/holdclick.ps1`）。松开后再次按下可再次复制。

### 4.5 服务端动作

- `airport.dir` 直接调用（盔甲架 + `at @s`）验证 16 档落姿态：`search_set_dir_5_lens` 后
  `airport_dir_5`，俯仰标签不变；`ui_dir_apply` 在玩家位置调用同样生效。
- `airport.power` 1/2 直接调用：`airport_search_off` 与 `brightness {block:15/2}` 正确；
  `search_toggle_at` 复用后仍能正常翻转（off→on）。
- `/reload` 无 `Failed to load function`；`build.py` 五道校验通过。

## 5. 构建

```text
数据包 26.32.0：129 文件，105602 字节，SHA-1 e61b62a4a1bcd605c718229830f57cd01e58d907
客户端 26.12.22：96812 字节（mcoo-lights-client-26.12.22+mc26.2.jar）
```

客户端启动日志 `Mcoo Lights Client 已加载`，无 `InvalidInjection` / Mixin 报错。

## 6. 已知限制

- 红石锁定状态客户端读不到，不复制；目标被红石强锁时粘贴电源会被服务端拒绝，但动作条仍显示“已粘贴”。
- 每次粘贴 2–6 条 `/trigger` 聊天反馈（任务 2 的噪声问题，先接受）。
- 服务端按“玩家 4.5 格内最近底座箱”定位；粘贴瞬间被传送/走远可能落到另一盏灯（与右键面板同限制）。
- 复制器只存内存，重启客户端丢失。
