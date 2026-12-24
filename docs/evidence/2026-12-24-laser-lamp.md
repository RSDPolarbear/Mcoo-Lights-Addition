# 2026-12-24 — 26 号激光灯定稿（D74，数据包 26.40.0 + 客户端 26.12.29）

## 1. 需求与迭代

- 用户 2026-12-24 最初：“增加激光灯”。本会话先做了 26.39.0 本地初版：6 件独立红激光、仅地面、
  固定水平、无面板。
- 用户随后反馈：**默认白色光；不存在张角，是粗一个像素的平行光；形式和大光束灯类似；俯仰和旋转
  都和大光束灯一样；支持地面安装和吊装**。
- 最终 26.40.0 规格（D74）：`激光灯` **复用 25 号大光束灯 17 件移动头模型**（唯一差异：白石英灯罩），
  地面/吊装 × 16 朝向 × 13 俯仰，共用大灯面板/红石/共享总线/复制器；客户端白色 **1 像素（0.0625 格）
  无张角平行光束**；面板隐藏张角行。**26.39.0 的独立 6 件红激光初版废弃**（本地、未发布）。

## 2. 实现

### 2.1 数据包（`tools/gen_searchlight.py`）

- 大灯区域新增白石英灯罩行：`block_state: quartz_block`，tags 带 `airport_light_laser` +
  `airport_light_search` + `airport_search_head` + `airport_search_rot` + `airport_search_size_large` +
  `airport_ptilt_*`（吊装再带 `airport_search_ceiling`）；scale 与大灯灯罩相同
  `(0.40625, 0.40625, 0.08125)`。普通大灯的 `white_stained_glass` 灯罩行加 `tag=!airport_laser`。
- 新增转换函数 `convert_search_laser.mcfunction` / `convert_search_laser_ceiling.mcfunction`：
  打 `airport_kind_search_large(_ceiling)` + `airport_search_size_large` + `airport_laser`，其余 yaw 分档
  与大灯相同；`convert_frame` / `convert_frame_ceiling` 匹配 `激光灯`。
- 回收：`take_lamp_corner` 增加 `airport_light_laser` → `激光灯` 纸；大灯纸名行加
  `tag=!airport_light_laser`，避免同一灯罩同时触发两种纸。`search_pickup` 仍靠 `airport_light_search`
  找灯罩；`search_pickup_at` / `search_repair_at` / 红石 / UI 动作按大灯 `airport_search_size_large` 全部复用。
- 删除 `tools/gen_laser.py`、旧 `convert_laser.mcfunction` 与 `convert_now` 旧 6 件激光区域。

### 2.2 客户端（26.12.29）

- `SearchlightCone.extract` 识别 `quartz_block` + 大灯灯罩 scale，返回
  `BeamState(..., modelScale=1.3, laser=true)`；普通大灯仍识别白玻璃（兼容旧白混凝土）+ 1.3×。
- `effectiveConfig`：激光灯读同格共享总线的射程/亮度，张角强制 0°。
- `emitLaser`：不画锥面；用 4 个侧面拼成横截面 **0.0625×0.0625 格（1 像素）的白色平行方柱**，
  从灯罩前表面沿 `left_rotation` 局部 −Z 延伸到共享射程；alpha `0.85×亮度`，颜色白 `0xFFFFFF`。
- `BeamOcclusion` 激光灯分支：只沿轴打 1 条零径向射线，所有扇区填同一条结果；玻璃交界面/染色沿用。
- `SearchlightPanelScreen`：识别 `beam.laser()` 后隐藏张角行，面板 480×156、6 行；
  `SearchlightUi.panelTitle` 对同格石英灯罩返回「激光灯控制」。
- 复制器按大灯 1.3× 13 档处理激光灯；L 面板「光束灯」开关同时控制激光光束。

## 3. 离线校验

```text
python tools/gen_searchlight.py --check
朝向档数 16 × 22.5°；安装方式：地面 + 吊装；尺寸变体：光束灯=1×（classic，7 档俯仰，5 件）、
小光束灯=0.5×（classic，7 档俯仰，5 件）、大光束灯=1.3×（moving，13 档俯仰，17 件）
件表自检通过：3 个尺寸变体 × 地面/吊装 × 16 朝向 × 各自俯仰档 × 各自件数；
地面贴地、吊装贴天花板、全部在 0..1 格内；俯仰标签两安装方式世界角度一致
（新增检查：激光灯石英灯罩 32 行、普通大灯白玻璃灯罩 32 行均排除 airport_laser、激光灯转换函数带 airport_laser）

python tools/build.py
Mcoo-Lights-addition v26.40.0
  Mcoo-Lights-addition-26.40.0-datapack.zip  (156 文件, 212163 字节)
  datapack SHA-1: 17f61cfb0c32dae62e3880e6f5f12ed1fc353e30

gradle -p client build
BUILD SUCCESSFUL
  mcoo-lights-client-26.12.29+mc26.2.jar  (101486 字节)
  SHA-1: 4f7b9cffbe7fcf38deb5dedbe7e027104d894cbc
```

`python tools/check_transforms.py` 仍通过（既有灯型回归）。

## 4. 数据包实机（测试服 26.40.0）

### 4.1 地面 / 吊装转换

- 地面 `Facing:1` 放 `激光灯` → **17 个 `block_display`** + 1 个 `airport_search_power` interaction：
  Pos `[x+0.5, y, z+0.5]`，width `0.65f`、height `0.325f`；灯罩 `block_state = quartz_block`、
  `scale = [0.4062, 0.4062, 0.0813]`、`brightness = {block:15,sky:15}`，Tags 包含
  `airport_light_laser / airport_light_search / airport_search_head / airport_search_size_large / airport_ptilt_0`。
- 天花板 `Facing:0` 放 `激光灯` → 17 展示 + 箱 Pos `[x+0.5, y+0.675, z+0.5]`；灯罩带
  `airport_search_ceiling`；其余同上。
- 墙面 `Facing:2` 放 `激光灯`：框和纸都还在、`airport_light_laser` 展示实体为 0（铁律六）。

### 4.2 朝向与俯仰

- 玩家 yaw 0°..337.5°（归一化为 -180..180）逐档重置展示框并 tick：**16/16 PASS**，
  `airport_dir_0..15` 与大灯同一套 yaw 映射；灯罩 `left_rotation` 与期望四元数误差 < 1e-3
  （例如 yaw 0→`[0,1,0,0]`、yaw 90→`[0,0.70711,0,0.70711]`、yaw 180→`[0,0,0,1]`、
  yaw -90→`[0,-0.70711,0,0.70711]`）。
- 调用 `search_set_tilt_large_12_lens`：灯罩 Tags 出现 `airport_ptilt_p90`；
  再调用 `search_set_dir_5_lens`：Tags 出现 `airport_dir_5` 且 `p90` 保持；与 25 号大灯共用 13 档姿态表。

### 4.3 回收（真实潜行 + 右键 / 发光框）

- 普通展示框：潜行 + 右键激光灯底座箱 → 17 展示 + 交互箱删除；背包得到
  **1 个普通展示框 + 1 张 `激光灯` 纸**（NBT 读取：`custom_name = "激光灯"`，**没有** `大光束灯` 纸）。
- 发光展示框同样测试：得到 **1 个发光展示框 + 1 张 `激光灯` 纸**。
- `search_pickup` 的灯罩查找（`airport_light_search`）与 `take_lamp_corner` 的纸名（`airport_light_laser`）
  两条标签都命中；大灯纸名行被 `tag=!airport_light_laser` 排除。

## 5. 客户端实机（隔离 profile，26.12.29）

日志：

```text
- mcoo_lights 26.12.29+mc26.2
Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板
探照灯自建无雾管线已登记（mcoo_lights:core/searchlight_beam + MATRICES_PROJECTION）
```

无 Mixin / mcoo_lights 报错（日志里的 401 是离线测试账号的 Realms/认证噪声）。

### 5.1 光束与安装/俯仰

- 单盏地面激光灯朝东、水平、东侧白墙：**白色平行细光束**从白色石英灯罩射出，在白墙处截断；
  光束横截面恒定（1/16 格）、无张角。
- 地面激光灯 `+30°`（大灯 13 档 index 8）与吊装激光灯 `-30°`（index 4）同时放入场景：
  两条光束分别斜向上/斜向下、均为细白线，吊装灯由天花板框转换，俯仰与大灯 13 档一致。

![激光灯近景：大光束灯同款摇头灯体 + 白色石英灯罩 + 白色平行细光束](./2026-12-24-laser-lamp-hero.png)
![单盏地面激光灯：白色平行光束在白墙处截断](./2026-12-24-laser-lamp-single-wall.png)
![地面 +30° / 吊装 -30°：俯仰复用大灯 13 档姿态](./2026-12-24-laser-lamp-pitch-mount.png)

### 5.2 面板

- 激光灯普通右键底座箱：打开 `SearchlightPanelScreen`，日志
  `screen host attached to SearchlightPanelScreen`；面板 **6 行、480×156**：
  电源 / 转向 / 俯仰（−90..+90 每 15°、13 段）/ 射程 / 亮度 / 完成，**没有「张角」一行**。
- 对照：`大光束灯` 普通右键仍打开 **7 行、480×180**，保留张角 4 档（15/30/45/60°）；
  两盏灯都按大灯 13 档俯仰动作（`airport.ui 17..29`）。

![激光灯面板：6 行、无张角](./2026-12-24-laser-lamp-panel.png)
![大光束灯面板回归：7 行、保留张角](./2026-12-24-laser-lamp-large-panel-regression.png)

## 6. 产物、兼容与清理

- 数据包 **26.40.0**：`dist/Mcoo-Lights-addition-26.40.0-datapack.zip`（156 文件，212163 字节，
  SHA-1 `17f61cfb0c32dae62e3880e6f5f12ed1fc353e30`）；客户端 **26.12.29**：
  `client/build/libs/mcoo-lights-client-26.12.29+mc26.2.jar`（101486 字节，
  SHA-1 `4f7b9cffbe7fcf38deb5dedbe7e027104d894cbc`）。
- 本地构建、**未发布、未推送**；最新 Release 仍为 `v26.38.0`。
- 旧客户端 <=26.12.28：看到激光灯灯体/白色石英灯罩，但不会画平行光束（不会把石英误认为白玻璃灯罩）。
- 26.39.0 的 `airport_kind_laser` / `airport_laser_dir_*` / red_stained_glass 灯罩是本地初版，已废弃；
  没有已发布存档依赖。
- 测试场（x≈1400 / x≈1500 两处）已清理，forceload 已移除，玩家回出生点、物品清空；测试客户端退出，
  测试服 25566 已停；主客户端 mods 已替换为 `[墨客小筑]mcoo-lights-client-26.12.29+mc26.2.jar`。
