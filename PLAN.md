# PLAN.md — Mcoo-Lights-addition 进度与路线图

> 维护规则：
> 1. 本文件是**唯一活态进度事实源**，原地覆写；完成项只保留单行摘要，不写流水账。
> 2. 任意时刻仅展开 1 个 Active 阶段；其余保持单行概览。
> 3. 不重复粘贴决策表与灯具规格（见 `REQUIREMENTS.md` §7 / §3）。
> 4. 任何验证结论须附 `docs/evidence/` 可复核证据。
> 5. 旧 `STATUS.md` 已于 2026-12-07 并入本文件与 `REQUIREMENTS.md`，不再维护。

---

## 1. 当前状态

- **日期**：2026-12-08
- **版本**：`26.12.0`（唯一事实源 `VERSION`）
- **阶段**：**26.12.0 新增 18 号白色直升机坪灯（17 号改名绿色坪灯），转换与回收已实机验证；下一步：全量验收 → 发布**（Active）
- **仓库**：`E:\Harness\Mcoo-Lights-Addition`（`main` 本地领先 `origin/main` 27 个提交，**未推送**）
- **文档**：三件套 + `docs/HYBRID-LAMP.md`（混合方案）+ `tools/proto_signal_block.py`（生成/自检/原地预览）；`26.3.0` 单模型版推导保留在 `docs/SIGNAL-LAMP.md` 作历史基线。

---

## 2. 路线图

### 已完成

- [x] **26.1.0 — 首批机场灯光**：11 种（边线/中线/快速出口/接地带/侧边短排/进近/端灯），地面展示框转换 + 回收。
- [x] **26.2.0 — PAPI 灯**：动态红白、四向朝向、正面检测、客户端模组联动。
- [x] **26.2.1 — PAPI 外观与行为**：灯罩缩小、横梁变薄、无缝贴图、灯头贴边；无玩家/背面全白；回收修复。
- [x] **26.2.2 — 修复灯体全局放大**：1.6667 缩放仅作用于 PAPI。
- [x] **26.3.0 — 公路-机动车灯红（墙面信号灯）**：`item_display` + CMD 20，四朝向矩阵推导，精确回收分流，天花板框保护；离线几何自检通过。
- [x] **26.4.0 — 信号灯改混合方案**：3 个原版方块结构件（`block_display`）+ 1 个 CMD 灯罩（`item_display`）+ 交互箱；枢轴式变换（`HYBRID-LAMP.md` §3.1.1）由 `tools/proto_signal_block.py` 生成、`check_transforms.py` 校验。实机四朝向/回收/隔离/天花板通过。
- [x] **26.5.0 — 红灯罩改原版方块**：CMD 30 玻璃罩 → `red_concrete` + `brightness` 全亮，**整灯零资源包**（缺资源包不再出现白纸板）；几何 1.1 × 0.45 × 0.2925。
- [x] **26.6.0 — 1–10 号机场灯改原版方块**：立式 = 灰混凝土底座 + 柱 + 彩色灯罩（3 件）；扁平 = 灰混凝土底板 0.375²×0.03125 + 彩色灯罩 0.03125 高（2 件）。件表驱动（`tools/gen_airport_lamps.py`），释放 `light` 3/4/5/6/9/10/11/12/13/14 与两个 `barrier` 状态。

### 待办

- [x] **26.7.0 — 跑道端灯改原版方块**：`gray_concrete` 长条 0.75×0.25×0.1875 + 2 绿（0.1875²×0.0875）+ 1 红（0.25×0.1）灯罩，逐元素从原模型换算（`tools/gen_end_lamp.py`）；`light` 只剩 8（PAPI）。
- [x] **26.8.0 — PAPI 改原版方块**：灯体 7 块 `gray_concrete` + 4 个 `white/red_concrete` 灯头（0.6×0.6×0.075，中心 y+1.5）；`papi_head_update` 的每 5 tick merge 同步改；`light`/`cave_air` 不再使用。
- [x] **26.8.1 — 修 PAPI 灯头回归**：26.8.0 生成的 16 条灯头 summon 把 `airport_papi_i0..i3` 写进了谓词（框上没有这些标签），纸放 PAPI 只剩 7 块灯体。生成器谓词去掉索引标签后重生成，实测 7 体 + 4 头 + 1 交互箱；同时把三个生成器改成可反复 `--write`（不再堆注释/误删别段）。证据 `docs/evidence/2026-12-08-papi-heads-regression.md`。
- [x] **26.9.0 — 新增跑道警戒灯（14 号）**：黑/黄/黑警示条底座 + 红/黄灯头，全原版方块、5 件 + 1 交互箱；四朝向绕方块竖直中轴旋转（`tools/gen_guard.py` 生成，无 `left_rotation`）。实机探针：转换 5 件齐全、走 `take_lamp_floor` 回收返还 `跑道警戒灯` 纸 + 原框。证据 `docs/evidence/2026-12-08-guard-lamp.md`。
- [x] **26.9.1 — 修"回收不还纸"**：端灯（26.7.0 起）与 PAPI（26.8.0 起）的灯罩 `Tags` 漏了 `airport_light_red_end` / `airport_light_papi`，回收只还框不给纸。补标签重生成 28 行，`build.py` 新增回收标签校验（漏标签直接构建失败）。证据 `docs/evidence/2026-12-08-pickup-paper-regression.md`。
- [x] **26.10.0 — 警戒灯压扁 + 交替闪**：总高 0.25→**0.0625**（两轮压扁，底座/灯头各 0.03125）；红/黄双灯改为**两个黄灯头**，`guard_blink` 用 `brightness` 15↔2 错相闪（半周期 0.5s、整周期 1s），`tick` 每 5 tick 预过滤调用。修了 `data merge entity` 多目标导致函数加载失败的问题，`build.py` 增加对应 lint。证据 `docs/evidence/2026-12-08-guard-blink.md`。
- [x] **26.11.0 — 新增 15–17 号**：跑道入口翼排灯（3 件：复用端灯长条灯体 + 单侧 2 绿珠，四朝向）、障碍灯（3 件，杆顶红**正方体** 0.375³，**慢闪 30 闪/分钟**）、直升机坪灯（2 件，绿）；`gen_extra_lamps.py` 在 `convert_now` 里独占一段区域，五个生成器任意顺序 `--write` 都是 no-op。实机：三盏转换件数/几何正确、回收各还 1 纸。证据 `docs/evidence/2026-12-08-extra-lamps.md`、`docs/evidence/2026-12-08-obstruction-blink.md`。
- [x] **26.12.0 — 坪灯双色**：17 号改名 `绿色直升机坪灯`；新增 **18 号 `白色直升机坪灯`**（同几何、只换灯罩混凝土色，各自独立灯罩标签 → 回收还各自的纸）。实机：两盏转换各 2 件、回收各还 1 纸。证据 `docs/evidence/2026-12-08-helipad-white.md`。
- [ ] **26.12.0 实机全量验收**（Active，见 T1，18 种灯）
- [ ] **夜间/雨天自动亮灯**（`deferred`）—— 用户明确"先不做、保持常亮，以后再说"。可行性已实测：光照谓词 + `weather_check` 组合谓词可覆盖夜晚/遮挡/雨/雷雨；**普通下雨不降服务端光照**、雷雨降 4 档。方案与实测数据见 `docs/evidence/2026-12-08-light-weather-probe.md`。
- [ ] **跑道端灯全方块化**（T5）
- [ ] **26.12.0 发布**（T2：打 tag、GitHub Release、推送）
- [ ] **PAPI 模组侧更新**（T4：契约已交接给 Mcoo-Flight-Simulator，等对方改 `PapiDisplayMixin`）
- [ ] **跑道端灯比例**（T3：等用户给数字）
- [ ] **新灯型模板**（T4：item 模型路线，不占档位）
- [ ] 长期：更多灯光类型（室内/道路/景观）、可能的 PAPI 模组侧常量复核

---

## 3. Active 阶段任务卡

### T1 — 26.12.0 全量验收（`active`）

- **目标**：确认 1–12、14 号灯（全部原版方块）在游戏内转换/外观/回收/隔离正确；PAPI 行为不变。
- **前置**：`dist/Mcoo-Lights-addition-26.12.0-{datapack,resourcepack}.zip`。**18 种灯都不需要资源包**。
- **已完成（26.12.0，RCON 自动验收，见 `docs/evidence/2026-12-08-t1-acceptance.md`）**：18 种灯件数 18/18、天花板框保护、普通灯与信号灯相邻隔离、逐盏回收还纸（17 盏 + PAPI 干净环境 4 次）、四朝向 4/4、零资源包引用。
- **仍待人眼**：18 种灯外观观感、关资源包复看。
- **步骤**：
  1. `/reload`，`latest.log` 无 `Failed to load function`；
  2. 逐种放灯（补给箱 10 张纸 + 端灯 + PAPI + 警戒灯）：13 种外观确认（立式柱、扁平 0.375 底板、端灯长条 + 2 绿 1 红、PAPI 4 灯头随高度变红白、警戒灯黑黄黑底座 + 红/黄头）；
  3. 端灯/PAPI/警戒灯 **四朝向**：站不同方向放，绿面朝玩家、PAPI 面朝外、警戒灯长边随人转；
  4. 右键回收：每盏 2–12 件全部消失，返还纸 + 对应框；
  5. 相邻两格回收隔离 + 天花板框不转换；
  6. 关掉资源包看 14 种（应完全一致）。
- **通过标准**：以上 6 条通过。
- **失败时**：改 `tools/gen_airport_lamps.py` / `gen_end_lamp.py` / `gen_papi.py` / `gen_guard.py` 的件表 → `--write` → 重新构建。

### T2 — 26.12.0 发布（`pending`）

- `python tools/build.py` 重新出包；确认 `VERSION` / `pack.mcmeta` 描述 / dist 名 / `docs/DEPLOY.md` 的 SHA-1 一致。
- 更新 `README.md`；`git tag v26.12.0`。
- 推送 `main`（需用户明确指示），创建 GitHub Release 并附两个 zip。

### T3 — 跑道端灯比例（`done`，26.7.0 已按新件表落地，见 T1 复验）

- 待用户给出：底座长度/宽度、灯罩大小与间距。
- 改动边界：`end_body_r*.json` / `end_lens_r*.json` + `REQUIREMENTS.md` §3.2 参数表；四朝向与 `end_body_r0==r2` 的复用关系必须保持。
- **证据**：实机截图 + 更新后的参数表。

### T4 — PAPI 模组契约更新（`done`，Mcoo-Flight-Simulator 26.4.0）

- **已交付**：`docs/PAPI-HANDOFF-26.8.0.md`（新识别条件、逐段代码、双写坑、验证清单），并更新了 `docs/PAPI-MOD-CONTRACT.md`。
- **对方要改**：`client/src/main/java/dev/betterelytra/mixin/PapiDisplayMixin.java` —— `white_concrete`/`red_concrete` + `scale ≈ (0.6, 0.6, 0.075)`；建议模组版本 `26.3.13 → 26.4.0`。
- **已完成**：模组 `26.4.0`（`PAPI_SCALE (0.6,0.6,0.075)`、`white/red_concrete`），构建产物 `mcoo-flight-simulator-26.4.0+mc26.2.jar`；**用户进服实测通过**（2026-12-08）。
- **注意**：切换后**不再识别 ≤26.7.0 的旧灯头**（`light[8]`/`cave_air`），灯包与模组要配套升级。

### T5 — 灯体实体数优化（`pending`，可选）

- PAPI 11 件、端灯 4 件、信号灯 5 件；密集场景若嫌实体多，可考虑合并同材质相邻件（如 PAPI 4 块面板合并成 1 块）。
- 属于性能优化，不影响功能；优先级低于发布。

## 4. 里程碑记录

| 日期 | 里程碑 |
| :--- | :--- |
| 2026-12-06 | 26.1.0 首批 11 种机场灯完成；26.2.0 PAPI 落地 |
| 2026-12-06 | 26.2.1 PAPI 外观/行为调整；26.2.2 修复灯体全局放大 |
| 2026-12-07 | 26.3.0 墙面信号灯：四朝向矩阵推导（`T = C − R·(0.5,−0.5,0.5)`）、`item_display` + CMD 20、回收分流、天花板框保护 |
| 2026-12-07 | 26.4.0 信号灯改混合方案：原版方块结构件 + CMD 灯罩，枢轴式变换（`HYBRID-LAMP.md` §3.1.1），变换与自检改为脚本生成/校验 |
| 2026-12-08 | 26.5.0 红灯罩改原版方块（`red_concrete` + `brightness`），整灯零资源包；CMD 30 退回预留（D13） |
| 2026-12-08 | 26.6.0 1–10 号机场灯改原版方块（件表驱动），释放 10 个 `light` 档位 + 两个 `barrier` 状态（D14） |
| 2026-12-08 | 26.7.0 跑道端灯改原版方块（长条 + 2 绿 1 红灯罩，逐元素生成），`light` 只剩 8（PAPI） |
| 2026-12-08 | 26.8.0 PAPI 改原版方块（7 块灯体 + 4 个混凝土灯头）；**13/13 种灯零资源包**、档位全部释放；模组契约交接到飞行模拟项目 |
| 2026-12-08 | 26.8.1 修 PAPI 灯头回归（灯头 summon 谓词误含 `airport_papi_i0..i3`）；三个生成器改为可反复 `--write` |
| 2026-12-08 | 26.9.0 新增 14 号跑道警戒灯（黑黄黑警示条 + 红/黄灯头，5 件 + 交互箱，四朝向绕方块中轴推导） |
| 2026-12-08 | 26.9.1 修"回收不还纸"：端灯 / PAPI 灯罩补 `airport_light_*` 标签；`build.py` 增加回收标签校验 |
| 2026-12-08 | 26.10.0 警戒灯压扁（总高 0.0625）+ 两个黄灯头交替闪（`guard_blink`，半周期 0.5s） |
| 2026-12-08 | 26.11.0 新增 15–17 号：跑道入口翼排灯 / 障碍灯（杆顶红）/ 直升机坪灯，`gen_extra_lamps.py` 独占区域 |
| 2026-12-07 | 文档重构为 AGENTS / REQUIREMENTS / PLAN + `docs/DISPLAY-RENDERING.md`；新增 `tools/build.py` 可复现构建 |

---

## 5. 证据索引

| 日期 | 文件 | 内容 |
| :--- | :--- | :--- |
| 2026-12-07 | `docs/evidence/2026-12-07-signal-transform-check.md` | 26.3.0 信号灯四朝向包围盒自检 + 8 条 summon 参数校验（离线，单模型版） |
| 2026-12-07 | `docs/evidence/2026-12-07-hybrid-signal-check.md` | 26.4.0 混合方案离线校验：16 条 summon 与公式一致 + 四朝向包围盒（1.1×0.45×0.302、距墙 0.02） |
| 2026-12-07 | `docs/evidence/2026-12-07-signal-acceptance.md` | T1 实机验收单（26.5.0 已更新；实机待回填） |
| 2026-12-08 | `docs/evidence/2026-12-08-signal-concrete-lens.md` | 26.4.0 CMD 玻璃罩 vs 26.5.0 混凝土罩实机对照 + 用户选型 + 新几何 1.1×0.45×0.2925 |
| 2026-12-08 | `docs/evidence/2026-12-08-airport-lamps-block.md` | 26.6.0 机场灯 1–10 号全方块化：件表、尺寸迭代（灯珠 1→0.5px、底板 0.5→0.375）、档位释放 |
| 2026-12-08 | `docs/evidence/2026-12-08-end-lamp-block.md` | 26.7.0 跑道端灯全方块化：逐元素件表、灯箱厚度/灯珠位置迭代、`light` 只剩 8 |
| 2026-12-08 | `docs/evidence/2026-12-08-papi-block.md` | 26.8.0 PAPI 全方块化：灯体 7 件 + 灯头 4 件、`papi_head_update` 双写坑、档位全清 |
| 2026-12-08 | `docs/evidence/2026-12-08-papi-heads-regression.md` | 26.8.1 PAPI 灯头回归：现象/根因（谓词误含 `i0..i3`）/修复/探针验证（7 体 + 4 头）、空服挂起坑 |
| 2026-12-08 | `docs/evidence/2026-12-08-guard-lamp.md` | 26.9.0 新增 14 号跑道警戒灯：件表与四朝向推导、实机转换 5 件、`take_lamp_floor` 回收返还纸 + 框 |
| 2026-12-08 | `docs/evidence/2026-12-08-pickup-paper-regression.md` | 26.9.1 回收不还纸：端灯/PAPI 漏打灯罩标签、离线对账、构建校验、实机各还 1 纸 |
| 2026-12-08 | `docs/evidence/2026-12-08-guard-blink.md` | 26.10.0 警戒灯压扁 + 双黄灯交替闪：几何、`guard_blink` 相位、实机亮度采样、`data merge` 单目标坑 |
| 2026-12-08 | `docs/evidence/2026-12-08-extra-lamps.md` | 26.11.0 新增 15–17 号：三盏件表、`gen_extra_lamps` 区域隔离、实机件数与回收还纸 |
| 2026-12-08 | `docs/evidence/2026-12-08-obstruction-blink.md` | 26.11.0 障碍灯慢闪：2s 周期选型、`obstruction_blink` 相位、实机亮度采样 |
| 2026-12-08 | `docs/evidence/2026-12-08-helipad-white.md` | 26.12.0 坪灯双色：17 改名 + 18 新增（同几何换色）、两盏回收各还对应纸 |
| 2026-12-08 | `docs/evidence/2026-12-08-light-weather-probe.md` | 光照/天气自动亮灯可行性实测（未实现，暂缓）：服务端光照、雨/雷雨差异、`weather_check` 用法与推荐方案 |
| 2026-12-08 | `docs/evidence/2026-12-08-t1-acceptance.md` | T1 自动验收：18 种灯件数、天花板保护、相邻隔离、回收还纸、四朝向、零资源包引用；含三个测量坑 |
| — | `docs/evidence/README.md` | 证据目录约定与命名规则 |
