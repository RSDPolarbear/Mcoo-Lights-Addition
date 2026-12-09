# docs/NEW-SESSION.md — 新会话交接（一页版）

> **用法**：新会话**只读本文件 §0–§3**，再运行 `python tools/brief.py`；**不要通读** PLAN / REQUIREMENTS / evidence，按 §3 的表选读。
> **维护**：每次会话收尾原地覆写；历史过程看 `PLAN.md` §5 与 `docs/evidence/`。
> **最后更新**：2026-12-09 深夜（**26.26.0：探照灯俯仰三档 + HiOre 客户端控制面板实机可用；自建无雾 position_color 管线已实机确认**）

---

## 0. 30 秒简报

- **项目**：MC Java **26.2** 纯原版灯光包（**数据包**；资源包自 26.22.0 冻结，只服务旧存档）；纸用铁砧改名 → 放进展示框 → 变成**展示实体灯**；**潜行 + 右键**回收纸 + 原框（普通右键不回收）。不注册任何 registry。
- **规模**：**24 种灯**，全部原版方块、**数据包零资源包引用**；namespace 固定 `airport`；`pack_format` 107（资源包 88 冻结）。
- **当前版本**：**26.26.0**（`VERSION` 唯一事实源；未发布，dist 已出）。
- **13 号机动车信号灯**：1.0 × 0.375，三色横排，**20s 两轴交替**（Z 绿 7s+黄闪 3s / X 红 10s，反之）。
- **19 号人行横道灯**：0.375 × 0.6875，上红下绿，**与同朝向机动车灯同相**（车绿人绿、车红行人红），共用 20s 时钟。
- **20 号黄闪警示灯**：0.375 × 0.375，黑外壳 + 单黄灯头，**1 秒一闪**（0.5s 亮 / 0.5s 灭），全场同相；墙面四朝向。
- **21 号A型区段信号机**（铁路/地铁）：下界合金块外壳 + 0.375 × 0.6875，上红下绿；**矿车占用自动闭塞**——灯面朝来车，灯背面 48 格 = 3 区块内有矿车就红、空就绿，每 5 tick；紧贴探测铁轨时优先读它。
- **22 号B型区段信号机**（铁路/地铁）：下界合金块外壳 + 0.375 × 1.0，上红中黄下绿；**两段式**——本区段 0–48 有车红 / 预告段 48–96 有车黄 / 都空绿，每 5 tick；紧贴探测铁轨时优先读它（探测模式：前 3s 红 / 后 3s 黄 / 绿）。
- **信号系材质区分（D31，26.22.0）**：铁路 21/22 外壳 `netherite_block`（深黑金属），公路 13/19/20 保持 `black_concrete`；旧灯回收重放才换材质。
- **信号机读探测铁轨（D33/D34/D35，26.23.0 / 26.23.1 / 26.23.3）**：21/22 周围一格内有 `detector_rail` 时优先读 `powered`；压轨红并重置 **120 tick（6s）** 倒计时；离轨后区间机红到归零，**进站机前 3s 红、后 3s 黄、归零绿**（倒计时期间再压轨重计）；没有才回退 48 格矿车扫描。
- **24 号道口信号灯（D37，26.24.0）**：0.375 高横向大板（1.0 × 0.375，`netherite_block` 外壳 + 左右红色灯罩 0.25，灯距 0.375）；**灯面朝机动车、只检测左右**（±48 格 × 前后 ±4 × 上下 ±2）；有车 → 双红交替闪（1s 周期，每侧 0.5s）+ 每秒 2 次 `block.note_block.chime`（pitch 0.5，最低音）警铃；没车 → 两灯暗（brightness 2）；**不用探测铁轨**。
- **25 号探照灯（D41/D42/D44/D45/D46/D47，26.26.0 v3）**：**地面**灯，5 件全原版方块（灰底座/黑立柱/**铁块**灯箱+后盖/黄灯罩），16 档水平朝向（每 22.5°）× **7 档俯仰（±45°/±30°/±15°/0°，按角度标签 `airport_ptilt_*`）**；新灯**只生成 1 个底座交互箱**；**交互（新灯 1 个底座箱，26.26.0 面板版起）**：底座箱右键开面板（装了客户端）/ 开关（原版），**潜行+右键回收**；灯头转向箱、后盖俯仰箱已删（老灯仍保留 3 个箱，客户端三种尺寸都认）。姿态共 112 套，转向/俯仰都走「记 target → `search_apply_pose` 落变换 → 换标签」；26.26.0 及更早的老灯由 `search_migrate_pitch` 把旧 `airport_pitch_0/1/2` 映射到 `airport_tilt_3/2/1`，26.25.0 老灯无标签按上仰 15° 补，但**没有俯仰箱**（回收重放才有）。**光束改为纯客户端**：`client/SearchlightCone` 在展示实体 `submit` 阶段画 3 层锥面（顶点在灯罩内 −0.5、alpha 0.10/0.12/0.14、圆周 0、30 格），方向取灯罩 `left_rotation` 的局部 −Z → **俯仰改了光束自动跟随，客户端零改动**；**自建无雾 `position_color` 管线**（自带 shader + `MATRICES_PROJECTION`，启动时 `@Invoker("register")` 登记），纯白不发灰，失败回退 `entityTranslucent`；`DisplayCullingMixin` 扩大剔除盒保证灯在身后光仍在；**数据包粒子已删**（没装模组只看灯体）。生成器 `tools/gen_searchlight.py`（唯一事实源）。
- **25 号控制面板（D48，26.26.0）**：**右键探照灯 → 弹 HiOre 面板**（320×100 四行：电源开关、转向 ±22.5° 并排、**俯仰滑条 7 档 −45°..+45°（角度写在滑条左侧，实时刷新）**、完成）。客户端 `SearchlightPanelMixin`（`MultiPlayerGameMode.interact` HEAD：潜行放行、普通右键开面板并取消交互包）+ `SearchlightUi`（反射打开，HiOre 可选）+ `SearchlightPanelScreen`（HiOre `SceneBuilder`）；按钮发 `/trigger airport.ui set N`，数据包 `tick` 每 tick enable + 轮询 `ui_apply`（免 OP）。**HiOre 是可选依赖**（`suggests >=26.52.57`，Java 25/class 69，编译期 `compileOnly`；面板用低层 `OreBox`+`OreButton` 才能一排两个按钮，DSL 的 button 在 row 里宽度塌 0）。约定见 `client/docs/SEARCHLIGHT-PANEL.md`。
- **墙面灯点击箱（D38→D39，26.24.1 / 26.24.2）**：26.24.1 从整格 1.0×1.0 收紧成贴合箱；26.24.2 发现 **`interaction` 的 bbox 以位置为底面中心**（不是箱心），所以把 y 改成**箱底**、整箱下移半个箱高，并贴灯体收紧：13 = 0.5×0.395（长边减半，底 0.3025）、19 = 0.395×0.7075（0.14625）、20 = 0.395×0.395（0.3025）、21 = 0.395×0.7075（0.14625）、22 = 0.395×0.875（底 0.0625，不撑满一格高）、24 = 0.5×0.395（长边减半，底 0.3025）。普通机场灯 0.5×0.5 贴地本来就以 0 为底，不动；PAPI 不动。`check_transforms` 会校验「尺寸 / 位置=箱底 / 完整包住灯体」。
- **四显示自动闭塞不做（26.24.0 讨论结论）**：四显示=绿/绿黄/黄/红，绿黄是两个灯同亮；游戏里矿车不读灯，多一档预告没有收益，D37 记「不做」。
- **公路灯光一期收口**：13 机动车 / 19 行人 / 20 黄闪，共 **3 种**（D28）。铁路体系：21 区间 + 22 进站已落地，23 号蓝白调车不做。
- **资源包冻结（D32，26.22.0）**：从 26.22.0 起资源包停止更新；`build.py` 只出数据包、Release 只附数据包，资源包留作旧存档 26.8.0 前旧灯兼容。
- **客户端模组（D40，2026-12-09 并入）**：仓库新增 `client/` 子项目（mod id `mcoo_lights`，Fabric 26.2 / Java 25，纯客户端；核心功能不依赖 Fabric API，UI 面板用可选的 HiOre）。第一个功能是 PAPI 灯头**每帧按本地玩家着色**（从 MFS 26.4.0 复制规则，MFS 未改动）；服务端不装，没装模组的玩家走数据包兜底。`gradle build` 通过；启动/Mixin/画面（冻结法）已验证，**多人各自颜色待验**。
- **仓库**：`main` 干净（26.26.0 已本地提交、**未推送**）；最新 tag 仍是 **`v26.24.2`** + GitHub Release（只附数据包）：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.24.2 ；dist 只出数据包，SHA-1 见 `docs/DEPLOY.md`。
- **测试服**：25566 运行中，数据包已同步到 26.26.0；21 号 `(470/474/478/482, 100, 340)`（470 前方矿车 → 红），22 号 `(500/504/508/512, 100, 340)`（500 预告段矿车 → 黄、508 本区段矿车 → 红，504/512 绿），黄闪灯 `(440/444/448/452, 100, 340)`；用户自建的城市（y≈-59）里 13/19/20/21/22/24 一排 `387–392, -59, 382`，道口/铁路灯另有 `353,-60,381`（21）与 `401,-60,381`（22）。PAPI 在城市 `27.66,-60,33.5~37.5`（灯面朝东）与出生点 `-1.5,100,-2.66`（朝北）。探照灯测试灯：`(530,101,341)` 新灯（dir_0 朝南、默认上仰，可试俯仰箱）、`(542,101,341)` 老灯（26.25.0 摆的，只有开关/转向箱，要试俯仰得回收重放）。
- **下一步**：26.26.0 待用户实机点一遍（右键开 **HiOre 面板** 调开关/转向/俯仰；潜行回收；老灯要回收重放才有俯仰箱），观感（白色/透明度、下压角度）定稿后发布；**范围（锥面粗细）档位未做**；多人 PAPI 各自颜色仍未验。

## 1. 现在在哪

| 项 | 值 |
| :--- | :--- |
| 版本 / 分支 | `26.26.0` / `main`（**已本地提交、未推送**；最新 tag 仍是 `v26.24.2`） |
| 工作区 | 干净（自建无雾管线已合回 `main`，分支 `exp/searchlight-custom-pipeline` 可删） |
| 产物 | `dist/Mcoo-Lights-addition-26.26.0-datapack.zip`（只出数据包；资源包冻结在 26.22.0）；客户端 jar `client/build/libs/mcoo-lights-client-26.26.0+mc26.2.jar`（可选，未发布） |
| 灯具 | 1–25 号（23 空）；实体数：立式 4 / 扁平 3 / 端灯 5 / PAPI 12 / 机动车灯 5 / 警戒 6 / 翼排 4 / 障碍 4 / 坪灯 3 / 行人灯 4 / 黄闪灯 3 / A型区段信号机 4 / B型区段信号机 5 / 道口信号灯 4 / **探照灯 6** |
| 已完成 | T1 全绿（自动化 + 人眼，20 种灯）、公路灯一期收口、21 区间 + 22 进站、26.22.1 检测盒收紧、26.23.0/26.23.1 探测铁轨 + 离轨计时、26.23.4 改名并发布、26.24.0 道口信号灯、26.24.1/26.24.2 点击箱收紧 + 底面锚定（已发布）、26.25.0 探照灯 v3：客户端锥形光束 + **自建无雾 position_color 管线实机确认**、数据包粒子移除、测试服同步；26.26.0 探照灯俯仰三档（后盖箱循环，48 姿态）+ **HiOre 客户端控制面板**（右键开 UI，trigger 协议，免 OP）实机、测试服同步 |
| 未做 | 夜间/雨天自动亮灯（deferred）、四显示自动闭塞（D37 不做）、客户端模组多人验证、探照灯观感最终定稿（alpha/粗细、下压角） |

## 2. 下一步（优先级）

1. **26.26.0 探照灯实机点一遍**：**右键灯 → HiOre 面板**（开关 / 转向± / 俯仰三档）；潜行回收仍走数据包。面板见 `client/docs/SEARCHLIGHT-PANEL.md`、证据 `docs/evidence/2026-12-09-searchlight-panel.md`。旧探照灯（26.25.0 摆的）没有俯仰箱，**要回收重放**才有下压档（转向仍可用）。
2. **探照灯 v3 客户端光束（已实机确认，D45/D46）**：`client/SearchlightCone` 用**自建无雾 `position_color` 管线**画 3 层锥面；纯白、有 alpha 渐变；`DisplayCullingMixin` 修复"灯在身后光消失"；数据包粒子已删。管线/着色器/登记三处都要动（`SearchlightCone` + `mcoo_lights:core/searchlight_beam` shader + `RenderPipelinesInvoker`），**26.2 深度是 reverse-Z**，见 `docs/evidence/2026-12-09-searchlight-custom-pipeline.md`。**待用户定观感**：alpha 0.10/0.12/0.14、远端半径 4.20、长度 30 是否合适。
3. **客户端模组**：启动/Mixin + 画面均已验（冻结法证明客户端每帧覆盖，见 `docs/evidence/2026-12-09-client-papi-mixin.md`）；**多人各自颜色未验**（需第二个玩家）。MFS 需用 **26.5.0+**（26.4.0 旧 jar 仍带 PAPI 覆盖，会重复注入）。
4. **发布流程**：`python tools/build.py` → 核对 `VERSION` / `pack.mcmeta` / dist 文件名 / `docs/DEPLOY.md` SHA-1 → （改了 `client/` 时另跑 Gradle 构建）→ commit → 推 `main` → 打 tag → GitHub Release **数据包 zip 必需、客户端 jar 可选**（gh 未装，用 `git credential fill` 拿 token 走 REST API，见 `PLAN.md` 2026-12-09 记录）。
5. **其他灯型/行为**：等用户给新方向；沿用「件表 → `gen_*.py` → `--write` → `check_transforms.py` / `build.py` → 测试服 → 文档 + `F+1`」。
6. **不做**：四显示自动闭塞（D37）、23 号蓝白调车、夜间/雨天自动亮灯（deferred）。

## 3. 按任务选读（不要通读）

| 任务 | 只读 |
| :--- | :--- |
| 任何任务 | 本文件 §0–§3 + `AGENTS.md`（已自动注入）+ `python tools/brief.py` |
| 改某盏灯几何 | `REQUIREMENTS.md` §3 对应小节 + `docs/DISPLAY-RENDERING.md` §4 对应案例 + 该灯生成器 |
| 改信号灯行为/闪烁 | `vehicle_signal_cycle` / `pedestrian_signal_cycle` / `warning_blink` / `signal_clock` / `tick` + DISPLAY-RENDERING §4、§4.8、§4.9 |
| 改A型区段信号机 / 矿车检测 | `block_signal_update` / `block_signal_state` + `data/airport/tags/entity_type/trains.json` + DISPLAY-RENDERING §4.10 |
| 改B型区段信号机 / 两段式 | `entry_signal_update` / `entry_signal_state` + DISPLAY-RENDERING §4.11（本区段 0..48、预告段 48..96） |
| 改回收 | `take_lamp_*.mcfunction` + REQUIREMENTS §3.4/§3.9/§3.10/§3.11/§3.12；`build.py` 会校验回收标签 |
| 改点击箱 / 交互箱 | `tools/proto_signal_block.py` 的 `interaction_center` / 各 `gen_*.py` 的 `interaction()` + `check_transforms.py check_interaction_boxes`（REQUIREMENTS D38/D39：**y 给箱底**，不是箱心） |
| 改道口灯 / 警铃 | `crossing_update` / `crossing_state` / `crossing_blink` + DISPLAY-RENDERING §4.12 |
| 新增灯型 | AGENTS 铁律三/四/八 + `gen_pedestrian.py` / `gen_warning.py` / `gen_block_signal.py` / `gen_entry_signal.py` / `gen_crossing.py` / `gen_extra_lamps.py` / `gen_searchlight.py` 模板 + REQUIREMENTS §3/§7 + DISPLAY-RENDERING §2 |
| 改探照灯（25 号） | `tools/gen_searchlight.py` + `convert_search` / `search_rotate*` / **`search_pitch*` / `search_apply_pose` / `search_pickup_at`** / `search_toggle*` / 回收；**光束**看 `client/src/main/java/dev/mcoo/lights/client/SearchlightCone.java` + `assets/mcoo_lights/shaders/core/searchlight_beam.*` + `RenderPipelinesInvoker` / `RenderTypeInvoker` + `DisplayCullingMixin` + `docs/evidence/2026-12-09-client-searchlight-cone.md`、`-custom-pipeline.md`、`-searchlight-pitch.md`；**控制面板**看 `client/.../ui/Searchlight{PanelScreen,Ui}.java` + `SearchlightPanelMixin` + 数据包 `ui_*.mcfunction` + `client/docs/SEARCHLIGHT-PANEL.md`、`docs/evidence/2026-12-09-searchlight-panel.md`；DISPLAY-RENDERING §4.13 |
| 改客户端模组 / PAPI 覆盖 | `client/AGENTS.md` + `client/docs/PAPI-OVERRIDE.md` + `docs/PAPI-MOD-CONTRACT.md` + `client/src/main/java/dev/mcoo/lights/mixin/PapiDisplayMixin.java` |
| 发布 | `docs/DEPLOY.md` + `tools/build.py`；版本四处一致 |
| 查历史 | `PLAN.md` §5/§6 + `docs/evidence/` 对应文件；**不要全读** |

## 4. 一条命令看状态

```powershell
python tools\brief.py
```

输出：VERSION、git 分支/干净度/领先提交数、灯数、dist 与 SHA、最近提交、下一步提示。
（这就是新会话唯一需要的“状态读取”，比让人读一堆文档便宜。）

## 5. 常用命令

```powershell
python tools\build.py                 # 五道校验 + 出包 + 打印 SHA-1
python tools\gen_entry_signal.py --check   # B型区段信号机几何/四边距自检
python tools\gen_crossing.py --check   # 道口信号灯几何/四边距/灯距自检
python tools\gen_searchlight.py --check   # 探照灯 16 朝向几何 / 灯面方向 / 光束起点自检
python tools\gen_block_signal.py --check   # A型区段信号机几何/四边距自检
python tools\gen_warning.py --check   # 黄闪灯几何/四边距自检
python tools\gen_pedestrian.py --check   # 行人灯几何/四边距自检
python tools\proto_signal_block.py --check   # 机动车灯几何/四边距自检
python tools\check_transforms.py      # 机动车 16 + 黄闪 12 + 区间 16 + 进站 20 条 summon 独立重算
```

客户端模组（可选，`client/`，D40）：

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
# 产物 client\build\libs\mcoo-lights-client-<VERSION>+mc26.2.jar（版本自动跟随根 VERSION）
```

测试服（独立进程，保持运行）：

```powershell
cd E:\Minecraft\PCL\airport-test-server
python sync_pack.py          # 仓库 datapack/ → 服务器
python rcon.py "reload"      # 热重载
python rcon.py "list"        # 玩家/RCON 探活
```

| 项 | 值 |
| :--- | :--- |
| 目录 | `E:\Minecraft\PCL\airport-test-server` |
| Java | `C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe` |
| 端口 / RCON | 25566 / 25575，密码 `test` |
| 世界 | `world-clean`；数据包解包在 `world-clean\datapacks\Mcoo-Lights-addition` |
| 重启 | `Start-Process -FilePath <java> -ArgumentList '-Xmx2G','-jar','fabric-server-launch.jar','nogui' -WorkingDirectory <目录> -WindowStyle Hidden` |

可复用测试脚本（在测试服目录，不属于仓库）：`acceptance_crossing.py`（道口灯四朝向/左右检测/边界/闪烁/回收删除/天花板地面）、`acceptance_entry_signal.py`（进站三显示/两段边界/回收）、`acceptance_block_signal.py`（区间四朝向/占用/边界/回收）、`acceptance_warning.py`（黄闪灯四朝向/1 Hz 相位/回收/相邻/边界）、`acceptance_pedestrian.py`（行人灯双相位/同轴同色/回收）、`acceptance_signal_width.py`（机动车四朝向/回收/边界）、`acceptance_t1.py`（18 种灯件数）。

## 6. 关键坑（精简版，详细的看 git 历史和 evidence）

1. **几何只改生成器件表**，然后 `--write` 重写 `convert_now`；绝不手改数据包数值。
2. 所有灯具实体召唤在**方块角**；回收半径普通 **0.2**、机动车信号 **0.1**；行人灯 / 黄闪灯走普通 0.2。
3. 交互箱（26.24.2 起）：**`interaction` 的命中盒以实体位置为“底面中心”**（y 要给箱底，不是箱心；给错整箱会高半个箱高）。墙面灯全部贴灯体收紧：机动车信号 0.5×0.395（长边减半，底 0.3025）+ `airport_signal_interact`；行人 0.395×0.7075（0.14625）、黄闪 0.395×0.395（0.3025）、A型 0.395×0.7075（0.14625）、B型 0.395×0.875（底 0.0625）、道口 0.5×0.395（长边减半，底 0.3025）；普通机场灯 0.5×0.5 贴地（位置 y=0 正好是箱底，不动）。水平方向：width 同时作用于 x/z（方柱），中心贴灯体深度 `BODY_CZ≈0.166`。普通小箱已用 `unless tag=airport_kind_*` 跳过；`check_transforms` 校验「尺寸 / 位置=箱底 / 完整包住灯体」。
4. **`#vs` 只由 `signal_clock` 自增**；`vehicle_signal_cycle` / `pedestrian_signal_cycle` 都只读；tick 每 5 tick 先调 clock 再调两个循环。
5. **行人灯与同朝向机动车灯同相**（车绿人绿、车红行人红）；反相是 26.17.0 的错误，26.17.1 已修，别再改回去。
6. **纸名是外部契约**：旧名不再转换；改尺寸/材质后已摆放的旧灯要**回收重放**才更新。
7. `build.py` 五道校验：JSON/BOM、pack_format、函数引用、回收标签、data merge 目标；提交前必跑。
8. RCON 带引号命令写 `.txt` 用 `rcon.py --file`；**UTF-8 文件不要用 PowerShell Get/Set-Content**（会加 BOM/吃引号）。
9. `execute positioned <整数>` 会做块中心校正（`420`→`420.5`）；测试精确点要写小数。
10. `data merge entity` 只接受单个实体：必须 `as @e[...] run data merge entity @s`。
11. 空服 60 秒暂停 tick；无人在线时手动 `function airport:tick`。
12. 测相位：`tick freeze` → `scoreboard players set #vs airport.signal N` → `function airport:...(cycle)` → 读对应灯罩 `brightness`（0..79，1 格 = 0.25s）。黄闪灯同理用 `#wb airport.warn` 0..3 → `function airport:warning_blink`。
13. **测试服上 `tick step` 在冻结态不推进 tick 函数**（实测 gametime 不变、`#pt` 不动）；验相位用「`function airport:tick` 调 N 次」而不是 `tick step`。
14. 黄闪灯**全场同相**（共用 `#wb`）；要各灯错相得改成按实体记相位，目前不做。
15. **选择器 `dx/dy/dz` 是盒子尺寸（单个 double），不是区间**：写 `dx=-1..1` 会让整个函数加载失败（日志 `Invalid double '-1..1'`）。要横向 ±1 就先 `positioned ~-1 ~-1 ~` 再 `dx=2,dy=2`；26.22.1 起纵向只取下 1 上 1（避免误吃下方轨道的车）。
16. **A型区段信号机检测的是灯背面**（列车前进方向）48 格，不是灯面方向；装的时候灯面朝来车。
17. **B型区段信号机是两段盒子**：本区段从灯背面 0 开始（`positioned ~-1 ~-2 ~`），预告段从 48 开始（`~-1 ~-2 ~48` 等）；两段都用 `dx=2,dy=4,dz=48` 的尺寸写法，别忘了第二段的起点偏移。红优先：本区段有车时不再判黄。
18. **客户端 gamma 覆写 / 全亮 / 部分光影会吃掉 display 的 `brightness`**：玩家反馈闪烁灯“常亮”先查这个（2026-12-08 一次真实反馈就是 gamma 覆写），不是数据包 bug；服务端先 `data get entity @e[tag=airport_warn_lens,limit=1] brightness` 确认 15↔2 在翻。
19. **空服（0 人）会暂停 tick，矿车/探测铁轨都不更新**：验探测铁轨时若没有玩家在线，用 `setblock <x> <y> <z> minecraft:detector_rail[powered=true]` 强制状态来验读取逻辑；真实的“过车变红”要等有人在线再测。
20. **信号机探测铁轨是“点占用”**：车压在紧贴的铁轨上触发，离开后由 **120 tick（6s）倒计时**维持红，不是即时绿；进站机在探测模式下没有预告黄。
21. **本测试服 `/reload` 不会重跑 `#minecraft:load`**（实测：删掉 objective 再 reload 不会重建）；新增 objective 必须重启服务器或手动 `function airport:load`。所以新功能尽量复用已有 objective——26.23.1 的倒计时就记在 `airport.block` 上。
22. **`playsound ... @a` 在 0 人时会报 `No player was found`**：函数里响铃/提示音先用 `if entity @a[distance=..N]` 挡一层（26.24.0 道口警铃就这么写）。
23. **道口灯检测盒是"左右 ±48、前后 ±4、上下 ±2"**（`dx/dy/dz` 尺寸写法 `96/4/8` 或 `8/4/96`），方向由外壳的 `airport_cross_axis_x/z` 决定；不是 21/22 那套"灯背面 48 格"。
24. **空服验收靠手动 `function airport:tick`**：0 人时 tick 暂停；道口灯的检测/闪烁都在 5 tick 节拍里，验收脚本先 `scoreboard players set #pt airport.papi 5` 再 `function airport:tick`。
25. **`interaction` 的命中盒以实体位置为“底面中心”**（y 要给**箱底**）：按箱心写会整箱高半个箱高，F3+B 里能看到箱子飘在灯上方（26.24.1 的坑，26.24.2 已修）。改尺寸后跑 `check_transforms.py`，它按“位置 = 箱底”校验。
26. **`execute ... store result score` 条件不成立时不会归零**：探测体积/实体时必须每次先 `scoreboard players set #x obj 0`，否则会得到“覆盖范围越扫越大”的假象（2026-12-09 排查点击箱时踩过）。
27. **已摆放的灯不会自动换点击箱**：`interaction` 是放置时生成的实体；改箱尺寸/位置后旧灯要回收重放，或在测试服用脚本原地升级（重启/换版本都不行）。
28. **客户端模组（`client/`）与 MFS 同装会重复覆盖 `blockRenderState()`**：MFS 的 PAPI 功能还没删，测试本仓库客户端模组时要先禁用 MFS 那个 jar。客户端只能读**同步得到**的数据：`Tags` / 自定义 NBT / 计分板都拿不到（PAPI 用 `block_state` + `scale` 识别就是这个原因）。
29. **探照灯 16 档是 `y_rotation` 分档 + 标签 `airport_dir_*`**：桶区间右端要减 0.01（`-11.25..11.24`），跨 ±180 的桶拆两段；否则边界处会同时命中两档、召唤两套几何（16 档变 17 套）。
30. **边判断边改标签会级联**：`search_rotate_at` 若写成“删旧档→加新档”，后面的分支立刻命中新标签，16 个分支一路转回原档（看起来完全没转）。必须“记 target → 落变换 → 换标签”三步。另外 `execute at @e[...]` 只改位置、**不改 `@s`**，要用 `as @e[...] at @s`。
31. **全灯回收统一为「潜行 + 右键」**（26.25.0 起，D43）：`take_lamp_step` 里信号/普通/探照灯三条路径都加了 `predicate airport:is_sneaking`；普通右键点普通灯**什么都不做**（探照灯普通右键是开关/转向）。改回收逻辑时别把 predicate 漏掉。
32. **26.2 的深度是 reverse-Z**：`DepthStencilState.DEFAULT` = `GREATER_THAN_OR_EQUAL` + 写深度。自建管线里写 `LESS_THAN_OR_EQUAL` 会让整个几何被深度测试丢掉（探照灯"只有灯内可见"的真正原因，2026-12-09 踩了 4 轮）。
33. **自建 `RenderPipeline` 必须登记**：`ShaderManager` 只给 `RenderPipelines.getStaticPipelines()`（即 `PIPELINES_BY_LOCATION`）里的管线 `precompilePipeline`；运行时 `build()` 不 `register()` 的管线没有 program，`submitCustomGeometry` 照常提交但屏幕空白。在客户端 init 用 `@Invoker("register")` 登记，且要早于首次资源重载。同理 `RenderType.create` 是包私有，用 `@Invoker` 打开。
34. **探照灯姿态要按「档位 × 俯仰」成对处理**（26.26.0，D47）：`airport_dir_*` 和 `airport_tilt_*` 是两个独立标签，落变换集中在 `search_apply_pose`（48 分支），`search_rotate_at` / `search_pitch_at` 只写 target；**别在旋转/俯仰函数里各写一份变换表**，否则两份会漂移。俯仰箱位置随姿态变（后盖会转），必须在 `search_apply_pose` 里 `tp`；**选箱半径要 ≥1.1**——箱子离方块角最远 ~0.996，用 0.95 会在 dir_7/11 这类姿态找不到箱子（箱子停在原地、之后回收也删不掉）；回收用 `search_pickup_at` 按姿态偏移精确删 + `distance=..1.1` 兜底。老灯没有 `airport_pitch_*`，转向前先补 `airport_pitch_0`。
35. **HiOre 面板（26.26.0，D48）**：HiOre 是 **Java 25（class 69）**、本模组编译到 **21**（Mixin 上限）——只能 `compileOnly` + **反射实例化屏幕**，别直接 `new`。HiOre 是可选依赖（`suggests`），没装时 `isModLoaded("hiore")` 为 false，右键放行回数据包原生交互。客户端读不到实体 Tag，交互箱靠**碰撞盒尺寸**识别（0.5×0.25 / 0.5×0.5 / 0.375×0.25），改箱子尺寸要同步 `SearchlightUi.isSearchlightBox`。动作走 `/trigger airport.ui`（数据包 tick 里 enable + 轮询），**不用 OP**；面板按钮点击后**不会关闭**，状态标签要重开才刷新。数据包**dialog 注册表只在服务器启动时加载**，`/reload` 不生效（玩原版 dialog 时踩过，已放弃 dialog 改 HiOre）。

## 7. 近期改动（26.13 → 26.24）

| 版本 | 内容 |
| :--- | :--- |
| 26.13.0 | 13 号改名机动车信号灯，整灯 1.1→1.0 宽 |
| 26.14.0 | 机动车灯三色循环（绿 10s/黄闪 3s/红 5s，18s） |
| 26.15.0 | 两轴交替 20s：Z 绿 7+黄 3 / X 红 10，反之 |
| 26.16.0 | 机动车灯四边等距：1.0×0.375，四边距/间隙 0.0625 |
| 26.17.0 | 新增 19 号行人灯（竖向双灯、3 件 + 1 全高交互） |
| 26.17.1 | 行人灯相位修正：与同朝向机动车灯同相（原反相错误） |
| 26.18.0 | 行人灯缩小：0.375×0.6875，灯罩 0.25（与机动车灯罩同大） |
| 26.19.0 | 新增 20 号黄闪警示灯：0.375×0.375 墙面单灯头，1 Hz 常闪 |
| 26.20.0 | 新增 21 号A型区段信号机：矿车占用自动闭塞（背面 48 格），红/绿 |
| 26.21.0 | 新增 22 号B型区段信号机：三显示（红/黄/绿），本区段红 / 预告段黄 |
| 26.22.0 | 信号系材质区分：21/22 外壳改下界合金块，公路灯保持黑色（D31）；资源包冻结，只发数据包（D32） |
| 26.22.1 | 信号机检测盒收紧：纵向下 1 上 1、横向左右各 1 格 |
| 26.23.0 | 信号机优先读探测铁轨：紧贴 detector_rail 有车红/无车绿，无铁轨回退扫描 |
| 26.23.1 | 探测铁轨离轨计时：压轨重置 130 tick（6.5s），离轨倒计时，期间再压轨重计 |
| 26.23.2 | 倒计时改为 6s（120 tick），按用户要求去掉余量 |
| 26.23.3 | B型区段信号机探测模式两段：前 3s 红、后 3s 黄、归零绿 |
| 26.23.4 | 两盏信号机改名：区间信号机 → A型区段信号机、进站信号机 → B型区段信号机；旧名兼容 |
| 26.24.0 | 新增 24 号道口信号灯：横向双红大板（1.0×0.375）、只检测左右 ±48 格、有车交替闪 + 每秒 2 次警铃；四显示不做（D37） |
| 26.24.1 | 墙面灯点击箱收紧：整格 1.0×1.0 → 贴合箱 + 灯体深度中心（D38）；普通灯/PAPI 不动 |
| 26.24.2 | 点击箱改底面锚定：实体 bbox 以位置为底面中心，整箱下移半个箱高并贴灯体收紧（D39） |
| 26.25.0 | 新增 25 号探照灯 v1：地面 16 档朝向 + 15° 仰角，5 件全原版方块，服务端 dust 粒子光束（11.2 格）；后续 v2 交互（开关/转向/潜行回收）+ v3 客户端锥形光束 + 自建无雾 position_color 管线（D41–D46） |
| 26.26.0 | 探照灯俯仰七档：后盖箱右键循环 −45→…→+45；姿态 16×7=112 套（角度标签 `airport_ptilt_*`），`search_apply_pose` 集中落变换；旧 3 档标签由 `search_migrate_pitch` 迁移；客户端光束跟随灯罩方向（D47）。**HiOre 控制面板**：右键灯开 UI（开关/转向±/俯仰），按钮走 `trigger airport.ui` → 数据包轮询，免 OP；HiOre 可选（D48） |

## 8. 新会话开场提示（可直接粘）

> 先只读 `docs/NEW-SESSION.md` 的 §0–§3，再运行 `python tools/brief.py`；不要通读 PLAN/REQUIREMENTS/evidence，按 §3 的表在需要时再读。当前需求：<把你这次要做的事写在这里>。

## 9. 工作偏好

- 中文回复、结论先行、直接动手；视觉参数会反复迭代，改完列「当前数值 + 可调旋钮」。
- 每轮：跑校验 → 同步测试服 + `reload` → 更新文档（PLAN/REQUIREMENTS/DISPLAY-RENDERING）→ 本地 commit（**不推送**）。
- 同一轮微调共用同一个版本号，定稿再重出 dist。
