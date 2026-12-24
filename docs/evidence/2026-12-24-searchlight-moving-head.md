# 2026-12-24 — 大光束灯移动头模型 + 俯仰 ±90°（D70，数据包 26.36.0 + 客户端 26.12.25）

## 1. 需求与拍板

用户：把大光束灯的外壳改黑色、灯罩改白色，模型做成类似舞台摇头灯（底座 + U 型支架 + 大灯头），
俯仰可调 **−90°..+90°**。首版实机反馈后四次修订：

1. 灯罩前面四个黑色小方块去掉；灯罩往里面嵌一点，改透明玻璃材质；灯弓窄一点、贴着灯体。
2. **灯体加长**：原来灯箱太短，背面能看见光束光源；灯体下方与底座之间缝隙也不要留太大。
3. **灯箱前面也要加长**：不能只往后加长；真实摇头灯灯箱顶高于灯弓，且灯头应前伸到灯弓前沿之外。
4. **去掉一侧突出块**：不要独立后盖/单侧台阶；灯箱前面再前伸约 1 像素，后面与前面同长；
   必要时抬高灯箱。

实现约定：

- **只改大光束灯**（`大光束灯`，1.3×）；旧 `光束灯` 1.0×、`小光束灯` 0.5× 的旧 5 件模型与 −45°..+45°
  俯仰不动，避免改变已摆放的旧灯。
- 大灯俯仰 **7 档 −90/−60/−30/0/+30/+60/+90°（每 30°）**；面板保持 7 个分段按钮、动作号仍
  `airport.ui 10..16`，数据包按 `airport_search_size_large` 把同一动作号解释成 30°/15° 档。
- 灯罩保持 1.3× 基准 scale `[0.40625, 0.40625, 0.08125]`；材质 = **`white_stained_glass`**
  （白染色玻璃，半透明），客户端识别 = **白染色玻璃 + 1.3×**（同时兼容旧白混凝土 + 1.3×）。
- 大灯默认俯仰 **0°（持平）**；吊装仍为地面姿态绕灯的水平朝向轴转 180°，俯仰取补档。
- 无四角黑块；黑色前框四条围住灯罩，灯罩前沿比前框前沿缩进 **0.05 格**；
  支架两臂内侧面贴到灯箱两侧（间隙 **0.003 格**，臂厚 0.03）。
- 灯箱体 y 0.32..0.82（高 0.50，与前后框同高，**无独立后盖/无单侧高度台阶**）、z 0.29..0.85；
  前框前沿 z=0.15、灯箱后缘 z=0.85，分别比灯弓前沿 z=0.25 / 后缘 z=0.75 各突出 **0.10 格**
  （前后对称；单侧突出块已去掉）。灯体下方与支架横梁的间隙为 **0.11**（俯仰 0 时）。
- 灯弓臂顶 y=0.70（灯箱顶 y=0.82，高出灯弓 0.12）；为让加长后的灯箱在 ±90° 转动时不碰横梁，
  灯箱整体抬高 0.02（枢轴 y 0.55→0.57），横梁顶从 0.15625 抬到 0.21（y 0.125..0.21）。
- 前框 z 0.15..0.29，灯罩前沿 z=0.20、内缩 0.05，灯罩中心 y=0.57。
- 客户端大灯锥面顶点后缩量从 `0.5×1.3 = 0.65` 改为 `0.32×1.3 = 0.416`，锥面顶点落在灯箱体内部
  （z≈0.657，灯箱 z 0.29..0.85），从背面不再露出光源；旧/小灯仍为 0.5×模型缩放。

## 2. 实现

- 生成器 `tools/gen_searchlight.py` 大灯 `MOVING_PIECES`（**12 件**，无独立后盖），旋转组：
  - `mount`：底座 0.75×0.125×0.5 + 左右提手；地面不转、吊装随整个安装翻转（不是正方形，不能只镜像件心）。
  - `pan`：U 型支架横梁 0.566×0.085×0.5（y 0.125..0.21）+ 左右臂 0.03×0.49×0.5（y 0.21..0.70）；
    只随水平转向。
  - `head`：灯箱体 0.5×0.50×0.56 + 前框上/下/左/右四条 + 白染色玻璃灯罩；随水平 + 俯仰，
    枢轴 `(0.5, 0.57, 0.5)`。
- 大灯 `LARGE_PITCHES` 7 档每 30°；`search_apply_pose_large_*` 更新支架（按朝向一次）与灯头（16×7）；
  `search_rotate_at` / `search_rotate_rev_at` / `search_set_dir_*` 按尺寸复制当前俯仰目标；
  `search_migrate_pitch` 按尺寸补默认（大灯 0° / 其余 +15°）；`search_set_tilt_*` 仍是第 0..6 档。
- 客户端：
  - `SearchlightCone`：灯罩识别改为「黄混凝土 1.0×/0.5×」或「白染色玻璃（兼容旧白混凝土）1.3×」；
    `BEAM_BACK_LARGE=0.32`（大灯顶点后缩 0.32×1.3），旧/小灯保持 `BEAM_BACK=0.50`。
  - `SearchlightUi` 新增 `isLargeBox`（底座箱 0.65×0.325）；`SearchlightPanelScreen` 按尺寸切换俯仰 7 档文案
    （大灯 −90..+90，旧/小 −45..+45）与初始档位换算步长。
  - `SearchlightCopyTool`：剪贴板存俯仰**角度**，粘贴时按目标尺寸量化并夹到目标 7 档范围，再发动作号。
- `VERSION` 26.35.0→**26.36.0**；`client/VERSION` 26.12.24→**26.12.25**（同一轮微调沿用同一版本号）。

## 3. 构建 / 离线校验

```text
python tools/gen_searchlight.py --check
  朝向档数 16 × 22.5°；安装方式：地面 + 吊装；尺寸变体：光束灯=1×（classic，7 档俯仰，5 件）、
  小光束灯=0.5×（classic，7 档俯仰，5 件）、大光束灯=1.3×（moving，7 档俯仰，12 件）
  [大光束灯/地面] 最大高度 0.9981，最大尺寸 0.982×0.998×0.982，交互箱 0.650×0.325 @ y=0.000
  [大光束灯/吊装] 最大高度 1.0000，最大尺寸 0.982×0.998×0.982，交互箱 0.650×0.325 @ y=0.675
  件表自检通过：3 个尺寸变体 × 地面/吊装 × 16 朝向 × 各自俯仰档 × 各自件数；...
python tools/build.py
  校验通过：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标
  Mcoo-Lights-addition-26.36.0-datapack.zip  (141 文件, 163852 字节)
  datapack SHA-1: 8d3f6b5eaeea46e6d5ee24cea0ffa76d793ee833
客户端 Gradle build 通过：
  mcoo-lights-client-26.12.25+mc26.2.jar  (98262 字节)
  SHA-1: 3e1b4aef24b22bfeda0670a287e21190d33d576d
```

`check_transforms.py` 通过（其它灯型未受影响）。

## 4. 数据包实机（测试服 26.36.0，RCON）

测试脚本 `verify_searchlight_moving_head.py`（临时，不在仓库）放 1 盏地面大灯、1 盏吊装大灯、
1 盏旧 `光束灯` 对照，跑 `function airport:tick` 后查询：

- 地面/吊装大灯各有 **12 个 `block_display`**（+1 个底座 `interaction`）；
- 灯罩 `block_state = minecraft:white_stained_glass`，scale `[0.4062f, 0.4062f, 0.0813f]`，
  标签含 `airport_search_size_large` / `airport_ptilt_0`；U 型支架横梁与前框为 `black_concrete`；
- 底座箱 `0.65×0.325`；吊装箱 `Pos = [1308.5, 205.675, 400.5]`；
- `search_set_tilt_6_lens` → 标签 `airport_ptilt_p90`、灯面方向 `(0, 1, 0)`；
  `search_set_tilt_0_lens` → `airport_ptilt_m90`、方向 `(0, -1, 0)`；
  吊装同样：−90° 方向 `(0,-1,0)`、+90° 方向 `(0,1,0)`（同一标签两种安装世界俯仰角一致）；
- `search_set_tilt_3` + `search_set_dir_5` → `airport_dir_5` + `airport_ptilt_0`；
- 玩家站在大灯旁执行 `/trigger airport.ui set 16`（`ui_set_tilt_6` 路径）→ 灯罩标签落到 `airport_ptilt_p90`；
- 吊装大灯 `search_pickup_at` 后底座箱消失（数量 0），`search_repair_at` 补回 `0.65×0.325 @ 205.675`；
- 旧 `光束灯` 对照仍为 `yellow_concrete`、`airport_ptilt_p15`。

输出节选：

```text
floor large block_display count: #n has 12 [mhcheck]
ceiling large block_display count: #n has 12 [mhcheck]
floor lens block: "minecraft:white_stained_glass"
floor lens scale: [0.4062f, 0.4062f, 0.0813f]
yoke/frame block: "minecraft:black_concrete" / "minecraft:black_concrete"
floor box: 0.65f 0.325f
floor +90 tags: ... "airport_ptilt_p90"
floor +90 direction: (0.0, 1.0, 0.0)
floor -90 direction: (0.0, -1.0, 0.0)
ceiling -90 direction: (0.0, -1.0, 0.0)
ceiling +90 direction: (0.0, 1.0, 0.0)
floor large dir_5 tags: ... "airport_dir_5" ... "airport_ptilt_0"
ceiling box after repair: 0.65f / [1308.5d, 205.675d, 400.5d]
legacy lens block/tags: "minecraft:yellow_concrete" / ... "airport_ptilt_p15"
TOTAL: PASS
```

## 5. 客户端（26.12.25）

装入 `mcoo-lights-client-26.12.25+mc26.2.jar` 启动，日志：

```text
- mcoo_lights 26.12.25+mc26.2
[Render thread/INFO]: Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板
[Render thread/INFO]: 探照灯锥形光束已绘制（自建无雾 position_color 管线）
```

日志中没有 mcoo_lights 的 Mixin/加载报错。下面的截图是前几版（灯体加长/前伸迭代）的
7 档/正面/背面核对，**不是**本轮 12 件对称前/后突出、无后盖、灯箱与前后框同高的最终版；
本轮最终几何已通过 `gen_searchlight.py --check` 与 RCON（12 件、±90°/转向/回收）校验，
最终视觉以用户实机为准。

![大光束灯 7 档俯仰（上一版）](./2026-12-24-searchlight-moving-head-row.png)

![大光束灯正面近景（上一版）](./2026-12-24-searchlight-moving-head-single.png)

![大光束灯背面近景（上一版）](./2026-12-24-searchlight-moving-head-back.png)

## 6. 备注

- 旧 `光束灯` 1.0× / `小光束灯` 0.5× 的转换输出与姿态表**未改**；已有旧灯不受影响。
- **26.35.0 本地构建里的旧 5 件大灯**、**26.36.0 首版 14 件大灯**、**后续 13 件大灯**（含加长/前伸迭代）
  都不是最终模型；这些大灯需潜行 + 右键回收后重放（26.35.0 未发布，旧/小灯不受影响）。
- 大灯地面最大高度约 `0.9981`、最大包围盒约 `0.982×0.998×0.982`（吊装最大同尺寸，顶部贴格顶），全部在 0..1 格内；
  `gen_searchlight.py --check` 同时校验地面贴地、吊装贴顶、光束起点与方向。
- 测试后已清理地面/吊装测试实体与视觉场墙体/平台；测试服保持运行（25566）供用户人工测试。
