# 2026-12-24 — 26 号激光灯外观改版（D75，数据包 26.41.0 + 客户端 26.12.30）

## 1. 需求与迭代

- 用户最初“增加激光灯”；26.39.0 本地初版是 6 件红激光、仅地面、固定水平、无面板。
- 用户第一次反馈后，26.40.0 改为大光束灯 17 件移动头共用外观 + 白石英灯罩 + 地面/吊装 +
  16 向×13 俯仰 + 面板隐藏张角；客户端 26.12.29 画 1 像素白色平行光束。
- 用户看过 26.40.0 后再次反馈（本次 D75）：**灯箱没有这么大，一般是扁的长方体盒子；
  灯罩不是一大个的，只是一个小孔；灯弓也可以细一点。**
- 最终 26.41.0：激光灯拆成**独立 13 件移动头外观**（扁黑灯箱、细灯弓、小白石英灯孔），
  仍保留 26.40.0 的白色平行光/地面+吊装/13 档俯仰/面板无张角/共享总线/回收/复制器。
  **26.39.0 的红激光和 26.40.0 的大灯共用外观均废弃**（二者都只本地构建、未发布）。

## 2. 实现

### 2.1 数据包（`tools/gen_searchlight.py`）

- `VARIANTS` 增加第 4 个纸名变体 `laser`（`airport_kind_search_laser(_ceiling)`，仍带
  `airport_search_size_large`，复用大灯 13 档/0.65×0.325 箱/面板/拾取）；`LASER_PIECES` 共 13 件：
  - 沿用大灯：`base`、`base_trim`、`handle_l/r`（mount）；枢轴仍 `(0.5,0.57,0.5)`。
  - 细灯弓（pan）：`yoke` 0.566×0.05×0.42（横梁高 0.085→0.05、深度 0.5→0.42）；
    `arm_l/r` 0.018×0.55×0.42（臂厚 0.03→0.018）；`axle_l/r` 0.02×0.10×0.14。
  - 扁灯箱（head）：`body` 0.46×0.22×0.38（原 0.5×0.5×0.54）；`rear_panel` 0.40×0.16×0.02；
    小 `front_plate` 0.20×0.18×0.02；`lens` 是 **`quartz_block` 0.125×0.125×0.0625**（原 0.40625²×0.08125）。
    不再有前框四件和白色衬板。
- 转换 `convert_search_laser(_ceiling)` 打 `airport_kind_search_laser(_ceiling)` +
  `airport_search_size_large` + `airport_laser`；所有零件带 `airport_laser`，
  姿态走独立 `search_apply_pose_laser_{floor,ceiling}`；`search_apply_pose` 先按 `airport_laser` 分派，
  再走小/大/旧。大灯区域恢复普通 17 件，不再按 `airport_laser` 切灯罩。
- 面板/红石/共享总线/复制器/拾取仍按 `airport_search_size_large` 复用大灯；回收仍按
  `take_lamp_corner` 的 `airport_light_laser` → `激光灯` 纸，大灯纸名行保留 `tag=!airport_light_laser`。
- `--check` 自带 4 变体全姿态包围盒检查：激光地面/吊装最大 0.875×0.842×0.697 /
  0.912×0.842×0.912，地面最大高 0.8418，全部在 0..1 格内。

### 2.2 客户端（26.12.30）

- `SearchlightCone` 识别 `quartz_block` + scale `(0.125, 0.125, 0.0625)`；
  `BeamState.modelScale` 对激光灯固定 `1.3`（供 13 档面板/复制器），`laser=true`。
- `effectiveConfig`：射程/亮度读共享总线，张角强制 0°；`emitLaser`：1/16 格宽白色平行方柱，
  沿小灯孔前表面局部 −Z 射出，长 = 共享射程，alpha `0.85×亮度`。
- `BeamOcclusion` 激光分支只沿轴 1 条射线；`SearchlightPanelScreen` 隐藏张角行（6 行、480×156）；
  `SearchlightUi.panelTitle` 同格识别「激光灯控制」；复制器按大灯 13 档处理。

## 3. 离线校验

```text
python tools/gen_searchlight.py --check
朝向档数 16 × 22.5°；安装方式：地面 + 吊装；尺寸变体：
光束灯=1×（classic，7 档，5 件）、小光束灯=0.5×（classic，7 档，5 件）、
大光束灯=1.3×（moving，13 档，17 件）、激光灯=1.3×（laser，13 档，13 件）
件表自检通过：4 个尺寸变体 × 地面/吊装 × 16 朝向 × 各自俯仰档 × 各自件数；
地面贴地、吊装贴天花板、全部在 0..1 格内

python tools/build.py
Mcoo-Lights-addition v26.41.0
  Mcoo-Lights-addition-26.41.0-datapack.zip  (158 文件, 253772 字节)
  datapack SHA-1: 2e381f4fbcef0a8833c2c6977452aac3181dcc3e

gradle -p client build
BUILD SUCCESSFUL
  mcoo-lights-client-26.12.30+mc26.2.jar  (101483 字节)
  SHA-1: 2c67ceb0ba78d45283a72ed85acd35d7521d3b74
```

`python tools/check_transforms.py` 仍通过（既有灯型回归）。

## 4. 数据包实机（测试服 26.41.0）

### 4.1 转换与外观件数

- 地面 `Facing:1` 放 `激光灯` → **13 个 `block_display`** + 1 个 `airport_search_power` interaction：
  Pos `[x+0.5, y, z+0.5]`，width `0.65f`、height `0.325f`；灯罩 `block_state = quartz_block`、
  `scale = [0.125,0.125,0.0625]`、`brightness = {block:15,sky:15}`，Tags 包含
  `airport_light_laser / airport_laser / airport_light_search / airport_search_head /
  airport_search_size_large / airport_ptilt_0`。
- 天花板 `Facing:0` 放 `激光灯` → 13 展示 + 箱 Pos `[x+0.5, y+0.675, z+0.5]`；灯罩带
  `airport_search_ceiling`；其余同上。
- 墙面 `Facing:2` 放 `激光灯`：框和纸保持原样、`airport_light_laser` 展示实体为 0。
- `check` 已给出件表包围盒：扁灯箱/细灯弓/小灯孔都完整落在本格内，吊装与地面姿态对称。

### 4.2 朝向、俯仰与姿态

- 玩家 yaw 0°..337.5°（归一化为 -180..180）逐档重置展示框并 tick：**16/16 PASS**，
  `airport_dir_0..15` 与期望四元数误差 < 1e-3。
- `search_set_tilt_large_12_lens` → 灯罩 Tags 出现 `airport_ptilt_p90`；再调
  `search_set_dir_5_lens` → `airport_dir_5` 且保留 `p90`。
- 俯仰后同时读取灯罩（`airport_search_head`）与扁灯箱（`airport_search_box`）的
  `transformation.left_rotation`：两者均为 `[0.0, -0.7071068, 0.0, 0.7071068]`，
  证明独立 `search_apply_pose_laser_*` 会一起更新新灯体件。

### 4.3 回收

- 普通展示框：潜行 + 右键底座箱 → 13 展示 + 交互箱删除；背包得到 **普通框 + 1 张 `激光灯` 纸**
  （NBT 读取：`custom_name = "激光灯"`，没有 `大光束灯` 纸）。
- 发光展示框：同样得到 **发光框 + 1 张 `激光灯` 纸**。
- 源框标签仍在共用底座上：`airport_src_glow` 正常；普通/发光框来源都能还原。

## 5. 客户端实机（隔离 profile，26.12.30）

```text
- mcoo_lights 26.12.30+mc26.2
Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板
```

无 Mixin / mcoo_lights 报错。

### 5.1 外观与光束

- 近景确认：**扁长方体黑灯箱**、**更细的灯弓**、前脸小前板中的**小白石英灯孔**；
  白色 1 像素平行光束从小灯孔射出，在白墙处截断。
- 地面 +30° 与吊装 -30° 同时放入场景：两条白色平行光束分别斜上/斜下，吊装灯贴天花板，
  俯仰仍复用 13 档。

![激光灯近景：扁灯箱 + 细灯弓 + 小白石英灯孔](./2026-12-24-laser-lamp-hero.png)
![单盏地面激光灯：白色平行光束在白墙处截断](./2026-12-24-laser-lamp-single-wall.png)
![地面 +30° / 吊装 -30°：俯仰与吊装保持](./2026-12-24-laser-lamp-pitch-mount.png)

### 5.2 面板回归

- 激光灯普通右键：打开 `SearchlightPanelScreen`，**6 行、480×156、没有张角**；
  日志 `screen host attached to SearchlightPanelScreen`。
- 大光束灯普通右键：仍为 **7 行、480×180、保留张角 4 档**；大灯 17 件外观未受激光灯新件表影响。

![激光灯面板：6 行、无张角](./2026-12-24-laser-lamp-panel.png)
![大光束灯面板回归：7 行、保留张角](./2026-12-24-laser-lamp-large-panel-regression.png)

## 6. 产物、兼容与清理

- 数据包 **26.41.0**：`dist/Mcoo-Lights-addition-26.41.0-datapack.zip`（158 文件，253772 字节，
  SHA-1 `2e381f4fbcef0a8833c2c6977452aac3181dcc3e`）；客户端 **26.12.30**：
  `client/build/libs/mcoo-lights-client-26.12.30+mc26.2.jar`（101483 字节，
  SHA-1 `2c67ceb0ba78d45283a72ed85acd35d7521d3b74`）。
- 本地构建、**未发布、未推送**；最新 Release 仍为 `v26.38.0`。
- 旧客户端 <=26.12.29 不识别新小灯孔 scale，但会正常显示灯体（不会误画光束）。
- 26.39.0（红激光）与 26.40.0（大灯共用外观）均为本地中间版本，无已发布存档依赖。
- 测试场（x≈1400 / x≈1500 两处）已清理，forceload 已移除，玩家回出生点、物品清空；
  测试客户端退出，测试服 25566 已停；主客户端 mods 已替换为
  `[墨客小筑]mcoo-lights-client-26.12.30+mc26.2.jar`。
