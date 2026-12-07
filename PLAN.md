# PLAN.md — Mcoo-Lights-addition 进度与路线图

> 维护规则：
> 1. 本文件是**唯一活态进度事实源**，原地覆写；完成项只保留单行摘要，不写流水账。
> 2. 任意时刻仅展开 1 个 Active 阶段；其余保持单行概览。
> 3. 不重复粘贴决策表与灯具规格（见 `REQUIREMENTS.md` §7 / §3）。
> 4. 任何验证结论须附 `docs/evidence/` 可复核证据。
> 5. 旧 `STATUS.md` 已于 2026-12-07 并入本文件与 `REQUIREMENTS.md`，不再维护。

---

## 1. 当前状态

- **日期**：2026-12-07
- **版本**：`26.4.0`（唯一事实源 `VERSION`）
- **阶段**：**26.4.0 混合方案实现完成，等待 T1 实机验收**（Active）
- **仓库**：`E:\Harness\Mcoo-Lights-Addition`（`main` 本地领先 `origin/main` 3 个提交，**未推送**）
- **文档**：三件套 + `docs/HYBRID-LAMP.md`（混合方案）；`26.3.0` 的单模型信号灯推导保留在 `docs/SIGNAL-LAMP.md` 作历史基线。

---

## 2. 路线图

### 已完成

- [x] **26.1.0 — 首批机场灯光**：11 种（边线/中线/快速出口/接地带/侧边短排/进近/端灯），地面展示框转换 + 回收。
- [x] **26.2.0 — PAPI 灯**：动态红白、四向朝向、正面检测、客户端模组联动。
- [x] **26.2.1 — PAPI 外观与行为**：灯罩缩小、横梁变薄、无缝贴图、灯头贴边；无玩家/背面全白；回收修复。
- [x] **26.2.2 — 修复灯体全局放大**：1.6667 缩放仅作用于 PAPI。
- [x] **26.3.0 — 公路-机动车灯红（墙面信号灯）**：`item_display` + CMD 20，四朝向矩阵推导，精确回收分流，天花板框保护；离线几何自检通过。
- [x] **26.4.0 — 信号灯改混合方案**：3 个原版方块结构件（`block_display`）+ 1 个 CMD 灯罩（`item_display`）+ 交互箱；枢轴式变换（`HYBRID-LAMP.md` §3.1.1）由 `tools/proto_signal_block.py` 生成、`check_transforms.py` 校验。

### 待办

- [ ] **26.4.0 实机验收**（Active，见 T1）
- [ ] **26.4.0 发布**（T2：打 tag、GitHub Release、推送）
- [ ] **跑道端灯比例**（T3：等用户给数字）
- [ ] **新灯型模板**（T4：item 模型路线，不占档位）
- [ ] 长期：更多灯光类型（室内/道路/景观）、可能的 PAPI 模组侧常量复核

---

## 3. Active 阶段任务卡

### T1 — 26.4.0 混合信号灯实机验收（`active`）

- **目标**：确认 26.4.0 的混合信号灯（3 结构件 + 1 CMD 灯罩 + 1 交互箱）在游戏内四个朝向、回收、相邻/同格隔离、天花板保护全部正确。
- **前置**：把 `dist/Mcoo-Lights-addition-26.4.0-{datapack,resourcepack}.zip` 装进测试世界（资源包必须 26.4.0，否则 CMD 30 灯罩缺失 → 红灯罩不显示）。
- **步骤**：
  1. `/reload`，看 `latest.log` 无 `Failed to load function`；
  2. 四面墙各贴一个框，放 `公路-机动车灯红`；
  3. 截图四朝向：外壳贴墙、灯面朝外、**3 个灯罩都在**（2 灰 + 1 红）、红灯全亮、左右不歪；
  4. 右键回收，确认拿回纸 + 对应框（普通框/发光框各自对应），且**4 件全部消失**；
  5. 相邻两格各放一盏，回收一盏，确认另一盏 4 件完好；
  6. **同格**再放一盏普通机场灯（地面框），回收普通灯 → 信号灯不能少件；再回收信号灯 → 普通灯不能消失（铁律五，混合方案新引入的风险）；
  7. 天花板朝下的框放同名纸，确认不转换、不吞纸。
- **通过标准**：以上 7 条全部通过；截图与日志放 `docs/evidence/`。
- **验收单**：`docs/evidence/2026-12-07-signal-acceptance.md`（已含搭台/诊断命令、逐项回填表，已按混合方案更新）。
- **失败时**：按 `docs/HYBRID-LAMP.md` §3.1.1 与 `docs/DISPLAY-RENDERING.md` §4 复核，不要手调数值；改几何后用 `python tools/proto_signal_block.py --write` 重新生成，再走 T1。

### T2 — 26.4.0 发布（`pending`）

- `python tools/build.py` 重新出包；确认 `VERSION` / `pack.mcmeta` 描述 / dist 名 / `docs/DEPLOY.md` 的 SHA-1 一致。
- 更新 `README.md` 版本与下载说明；`git tag v26.4.0`。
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
| 2026-12-07 | 文档重构为 AGENTS / REQUIREMENTS / PLAN + `docs/DISPLAY-RENDERING.md`；新增 `tools/build.py` 可复现构建 |

---

## 5. 证据索引

| 日期 | 文件 | 内容 |
| :--- | :--- | :--- |
| 2026-12-07 | `docs/evidence/2026-12-07-signal-transform-check.md` | 26.3.0 信号灯四朝向包围盒自检 + 8 条 summon 参数校验（离线，单模型版） |
| 2026-12-07 | `docs/evidence/2026-12-07-hybrid-signal-check.md` | 26.4.0 混合方案离线校验：16 条 summon 与公式一致 + 四朝向包围盒（1.1×0.45×0.302、距墙 0.02） |
| 2026-12-07 | `docs/evidence/2026-12-07-signal-acceptance.md` | T1 实机验收单（离线预检已过，实机待填） |
| — | `docs/evidence/README.md` | 证据目录约定与命名规则 |
