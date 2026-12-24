# 2026-12-24 — 26 号激光灯（D74，数据包 26.39.0 + 客户端 26.12.28）

## 1. 需求与规格

用户 2026-12-24：**“增加激光灯”**。这是新增灯型的开放需求，本会话按既有灯型流程定下规格（记录为 D74，
用户如另有想法可按 D74 调整）：**地面展示框、16 方向、固定水平的红色激光发射器**；6 件原版方块灯体 +
普通灯 0.5×0.5 交互箱；**光束完全在客户端绘制**（与 25 号光束灯同一套渲染/遮挡/玻璃/光影），固定
0.8° 全角 / 100 格；**不做**面板、开关、张角/射程/亮度/俯仰、红石或共享总线。

## 2. 实现

### 2.1 数据包（`tools/gen_laser.py`，新增）

- 纸名 `激光灯` → `convert_laser`（`Facing:1` 才匹配；墙面/天花板框不在任何转换表里）。
- 件表（规范布局灯面朝 −Z；16 档只绕竖直中轴 `(0.5, 0.5)` 转）：

| 件 | 方块 | 尺寸 S | 规范件心 C |
| :--- | :--- | :--- | :--- |
| 底座（来源框件） | `gray_concrete` | (0.5, 0.0625, 0.5) | (0.5, 0.03125, 0.5) |
| 灯体 | `black_concrete` | (0.375, 0.25, 0.375) | (0.5, 0.1875, 0.5) |
| 顶盖 | `light_gray_concrete` | (0.25, 0.03125, 0.25) | (0.5, 0.328125, 0.5) |
| 镜筒 | `iron_block` | (0.25, 0.25, 0.125) | (0.5, 0.1875, 0.25) |
| 红衬板 | `red_concrete` | (0.1875, 0.1875, 0.01) | (0.5, 0.1875, 0.1825) |
| 灯罩 | `red_stained_glass` | (0.1875, 0.1875, 0.06) | (0.5, 0.1875, 0.1475) |

- 变换：`T = C' − R·(S/2)`（`q_i = qy(180° − i·22.5°)`，`left_rotation = q_i`）；每个朝向 7 条 summon
  （底座按来源框 glow/plain 两路，实际只命中一路），16 朝向共 112 条。交互箱沿用 `convert_now` 末尾的
  普通灯全局 0.5×0.5 箱，没有本灯专属箱。
- 回收：`take_lamp_corner` 新增 `airport_light_laser` → 返还 `激光灯` 纸；框按 `airport_src_*` 返还。
- `convert_frame.mcfunction` 增加 `激光灯` 两种 NBT 写法的匹配；不改 `convert_frame_wall/ceiling`。

### 2.2 客户端（26.12.28）

- `SearchlightCone` 新增激光灯识别：`red_stained_glass` + scale `(0.1875, 0.1875, 0.06)`，
  返回 `BeamState(..., laser=true)`；`effectiveConfig` 对激光灯返回固定的
  `BeamConfig(100 格, 0.8°, 100%)`，不读共享总线。
- 复用同一锥面管线：3 层 alpha `0.45/0.60/0.80`、颜色 `0xFF3030`、顶点从灯罩中心直射（后缩量 0）；
  遮挡/玻璃透光染色由 `BeamOcclusion` 用同一份 `effectiveConfig` 计算。
- `SearchlightUi.hasSearchlightLampInBlock`、`SearchlightCopyTool`、`SearchlightPanelScreen`
  都显式排除 `beam.laser()`：激光灯普通右键不弹光束灯面板、不被复制器当成光束灯。
- L 面板「光束灯」开关（`RenderSettings.isSearchlightEnabled`）同时控制激光光束（共用渲染器）。

## 3. 离线校验

```text
python tools/gen_laser.py --check
dir_ 0: x[0.2500,0.7500] y[0.0000,0.3438] z[0.2500,0.8825] ...
dir_ 4: x[0.1175,0.7500] ...
dir_ 8: x[0.2500,0.7500] z[0.1175,0.7500] ...
dir_12: x[0.2500,0.8825] ...
件表自检通过：6 件 × 16 朝向，7 条 summon/朝向（共 112 条），最大高度 0.3438，
最大尺寸 0.716×0.344×0.716，全部贴地且在 0..1 格内；灯面水平、16 档方向与 yaw 映射一致

python tools/build.py
Mcoo-Lights-addition v26.39.0
  校验通过：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标
  Mcoo-Lights-addition-26.39.0-datapack.zip  (155 文件, 213410 字节)
  datapack SHA-1: f7b972eeb7b7891f64c2b663d2c7e9409e3551a6

gradle -p client build
BUILD SUCCESSFUL
  mcoo-lights-client-26.12.28+mc26.2.jar  (100224 字节)
  SHA-1: 886d68c4ee2cb2520a2fd53cf9c6e0aa98d2c057
```

`python tools/check_transforms.py` 也通过（既有灯型回归）。

## 4. 数据包实机（测试服 26.39.0）

### 4.1 转换与几何

地面框放 3 张 `激光灯`，`function airport:tick` 后：

- 每盏 **6 个 `block_display`**（`airport_kind_laser`）+ **1 个 `interaction`**（0.5×0.5，Pos `[x+0.5, 200, 300.5]`，
  Tags 仅 `["airport_lamp"]`，无 `airport_kind_laser` / `airport_src_*`）；
- 灯罩：`block_state = red_stained_glass`，`scale = [0.1875, 0.1875, 0.06]`，
  `brightness = {block: 15, sky: 15}`，Tags = `airport_lamp / airport_kind_laser / airport_laser_dir_0 /
  airport_lens / airport_light_laser`；
- 底座带 `airport_body` + `airport_src_plain`；框与纸已删除；无玩家时默认 `dir_0`。

### 4.2 16 朝向（玩家 yaw 中心 i×22.5°）

逐档重建展示框并读取灯罩 `Tags` 与 `transformation.left_rotation`，**16/16 PASS**：

| yaw | 标签 | left_rotation |
| :--- | :--- | :--- |
| 0° | dir_0 | [0, 1, 0, 0] |
| 22.5° | dir_1 | [0, 0.98078, 0, 0.19510] |
| 45° | dir_2 | [0, 0.92388, 0, 0.38269] |
| 67.5° | dir_3 | [0, 0.83147, 0, 0.55558] |
| 90° | dir_4 | [0, 0.70711, 0, 0.70711] |
| 112.5° | dir_5 | [0, 0.55558, 0, 0.83147] |
| 135° | dir_6 | [0, 0.38269, 0, 0.92388] |
| 157.5° | dir_7 | [0, 0.19510, 0, 0.98078] |
| 180° | dir_8 | [0, 0, 0, 1] |
| -157.5° | dir_9 | [0, -0.19510, 0, 0.98078] |
| -135° | dir_10 | [0, -0.38269, 0, 0.92388] |
| -112.5° | dir_11 | [0, -0.55558, 0, 0.83147] |
| -90° | dir_12 | [0, -0.70711, 0, 0.70711] |
| -67.5° | dir_13 | [0, -0.83147, 0, 0.55558] |
| -45° | dir_14 | [0, -0.92388, 0, 0.38269] |
| -22.5° | dir_15 | [0, -0.98078, 0, 0.19510] |

（16/16 行均 PASS；四元数与 `tools/gen_laser.py` 的期望值误差均 < 1e-3。）

### 4.3 非地面框保护

墙面 `Facing:2` 与天花板 `Facing:0` 的框放 `激光灯`：`function airport:tick` 后 **框和纸都还在**，
`airport_kind_laser` 展示实体为 0。符合铁律六（不吞物品）。

### 4.4 回收（真实潜行 + 右键 / 函数级）

- 普通右键（无潜行）对着激光灯交互箱：**无变化、无面板**（见 §5 截图）。
- 按住 Shift + 右键（真实鼠标事件，站在交互箱前、准星落在白色碰撞箱内）：灯 6 件 + 交互箱全部删除；
  背包得到 **1 个普通展示框 + 1 张 `激光灯` 纸**（NBT 读取确认 `custom_name = "激光灯"`）。
- 发光展示框转换后同样回收：得到 **1 个发光展示框 + 1 张 `激光灯` 纸**（`src_glow` 分支）。
- 直接调用 `take_lamp_step`（潜行）与真实右键结果一致；`airport_light_laser` 回收标签通过 `build.py` 校验。

![激光灯交互箱与准星（F3+B）](./2026-12-24-laser-box-hitbox.png)
![普通右键激光灯不弹面板](./2026-12-24-laser-no-panel.png)

## 5. 客户端实机（隔离 profile，26.12.28）

临时 gameDir：Fabric API 0.160.0+26.2 + HiOre 26.56.79+26.2 + 本仓库 `mcoo-lights-client-26.12.28+mc26.2.jar`
（临时目录，不在仓库内）。日志确认：

```text
- mcoo_lights 26.12.28+mc26.2
Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板
探照灯自建无雾管线已登记（mcoo_lights:core/searchlight_beam + MATRICES_PROJECTION）
探照灯锥形光束已绘制（自建无雾 position_color 管线）
```

无 Mixin / mcoo_lights 报错（日志中的 401 是离线测试账号的 Realms/认证噪声，与本模组无关）。

### 5.1 光束

- 单盏激光灯朝东，东侧 40 格处白墙：红色细光束从红玻璃灯罩射出、**在白墙处被截断**，
  不穿墙；远看光束为一条亮红线。
- 三盏并排同向：三条光束方向一致、长度一致；白墙前齐平截止。
- 遮挡/玻璃透光沿用光束灯 `BeamOcclusion`（本轮未重复做玻璃专项，回归由既有客户端 26.12.27 逻辑承担）。

![激光灯近景（单盏朝东，白墙截断）](./2026-12-24-laser-lamp-hero.png)
![三盏激光灯并排（东侧白墙截断）](./2026-12-24-laser-lamp-row-wall.png)

### 5.2 面板 / 复制器排除

- 对着激光灯交互箱普通右键：**不弹光束灯面板**；准星在 0.5×0.5 交互箱内（见 §4.4 截图）。
- 回归：对着旁边的 `大光束灯` 底座普通右键，面板照常打开（日志
  `[hiore] screen host attached to SearchlightPanelScreen`，面板 13 段俯仰可见）。

![光束灯面板回归（同一个客户端 26.12.28）](./2026-12-24-laser-searchlight-panel-regression.png)

## 6. 兼容、清理与产物

- 数据包 26.39.0 / 客户端 26.12.28 均为**本地构建、未发布、未推送**；`main` 本地提交领先 `origin/main`。
- 旧客户端（<=26.12.27）看到 26 号灯体但不会画光束（不会误认成光束灯）；旧数据包（无激光灯）配新客户端不影响既有灯。
- 测试场（x≈1300 / x≈1400 两处）已清理，forceload 已移除，玩家回到出生点 `(0.5, 100, 2.5)`，物品清空；
  测试客户端退出；测试服 25566 已停（运行状态见 `NEW-SESSION`）。
- 主客户端 mods 目录已替换为 `[墨客小筑]mcoo-lights-client-26.12.28+mc26.2.jar`。
- 数据包：`dist/Mcoo-Lights-addition-26.39.0-datapack.zip`（155 文件，213410 字节，
  SHA-1 `f7b972eeb7b7891f64c2b663d2c7e9409e3551a6`）；客户端：
  `client/build/libs/mcoo-lights-client-26.12.28+mc26.2.jar`（100224 字节，
  SHA-1 `886d68c4ee2cb2520a2fd53cf9c6e0aa98d2c057`）。
