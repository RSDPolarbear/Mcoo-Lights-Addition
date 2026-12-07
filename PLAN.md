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
- **版本**：`26.6.0`（唯一事实源 `VERSION`）
- **阶段**：**26.6.0 机场灯 1–10 号改原版方块，待实机全量验收 → 端灯全方块化**（Active）
- **仓库**：`E:\Harness\Mcoo-Lights-Addition`（`main` 本地领先 `origin/main` 5 个提交，**未推送**）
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

- [ ] **26.6.0 实机全量验收**（Active，见 T1）
- [ ] **跑道端灯全方块化**（T5）
- [ ] **26.6.0 发布**（T2：打 tag、GitHub Release、推送）
- [ ] **跑道端灯比例**（T3：等用户给数字）
- [ ] **新灯型模板**（T4：item 模型路线，不占档位）
- [ ] 长期：更多灯光类型（室内/道路/景观）、可能的 PAPI 模组侧常量复核

---

## 3. Active 阶段任务卡

### T1 — 26.6.0 机场灯全量验收（`active`）

- **目标**：确认 1–10 号机场灯改原版方块后，外观、转换、回收、相邻隔离、天花板保护全部正确；端灯与 PAPI 不受影响。
- **前置**：`dist/Mcoo-Lights-addition-26.6.0-{datapack,resourcepack}.zip`。1–10 号灯**不需要资源包**；端灯与 PAPI 仍需。
- **步骤**：
  1. `/reload`，`latest.log` 无 `Failed to load function`；
  2. 逐种放灯（用补给箱里的 10 张纸）：立式 3 种看柱/灯罩比例与颜色；扁平 7 种看底板 0.375² 与灯珠 0.03125 的观感；
  3. 右键回收：每盏 2–3 件全部消失，拿回纸 + 对应框；
  4. 相邻两格各放一盏，回收一盏，另一盏不少件；
  5. 天花板朝下的框：不转换、不吞纸；
  6. **关掉资源包**再看一遍这 10 种——应该一模一样；端灯/PAPI 变空白属预期。
- **通过标准**：以上 6 条通过。
- **失败时**：改 `tools/gen_airport_lamps.py` 的件表 → `--write` → 重新构建；不要手改 `convert_now.mcfunction`。

### T2 — 26.6.0 发布（`pending`）

- `python tools/build.py` 重新出包；确认 `VERSION` / `pack.mcmeta` 描述 / dist 名 / `docs/DEPLOY.md` 的 SHA-1 一致。
- 更新 `README.md` 版本与下载说明；`git tag v26.6.0`。
- 推送 `main`（需用户明确指示），创建 GitHub Release 并附两个 zip。
- **证据**：`docs/evidence/` 记 Release 链接与 SHA-1。

### T3 — 跑道端灯比例（`pending`，等用户数字）

- 待用户给出：底座长度/宽度、灯罩大小与间距。
- 改动边界：`end_body_r*.json` / `end_lens_r*.json` + `REQUIREMENTS.md` §3.2 参数表；四朝向与 `end_body_r0==r2` 的复用关系必须保持。
- **证据**：实机截图 + 更新后的参数表。

### T4 — 新灯型模板（`pending`）

- 用 `item_display` + CMD 路线新增一种灯（不占 `light` 档位）。
- 参考 `docs/DISPLAY-RENDERING.md` §4 与 `docs/SIGNAL-LAMP.md`；新 CMD 阈值在 `paper.json` 登记并更新 `REQUIREMENTS.md` §6 的 CMD 表。
- **证据**：新灯四朝向/回收截图。

---

## 4. 里程碑记录

| 日期 | 里程碑 |
| :--- | :--- |
| 2026-12-06 | 26.1.0 首批 11 种机场灯完成；26.2.0 PAPI 落地 |
| 2026-12-06 | 26.2.1 PAPI 外观/行为调整；26.2.2 修复灯体全局放大 |
| 2026-12-07 | 26.3.0 墙面信号灯：四朝向矩阵推导（`T = C − R·(0.5,−0.5,0.5)`）、`item_display` + CMD 20、回收分流、天花板框保护 |
| 2026-12-07 | 26.4.0 信号灯改混合方案：原版方块结构件 + CMD 灯罩，枢轴式变换（`HYBRID-LAMP.md` §3.1.1），变换与自检改为脚本生成/校验 |
| 2026-12-08 | 26.5.0 红灯罩改原版方块（`red_concrete` + `brightness`），整灯零资源包；CMD 30 退回预留（D13） |
| 2026-12-08 | 26.6.0 1–10 号机场灯改原版方块（件表驱动），释放 10 个 `light` 档位 + 两个 `barrier` 状态（D14） |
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
| — | `docs/evidence/README.md` | 证据目录约定与命名规则 |
