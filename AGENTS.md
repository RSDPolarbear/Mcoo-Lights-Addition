# AGENTS.md — Mcoo-Lights-addition 开发宪法

> 本文件是最高优先级长期开发约束；与临时判断冲突时以本文件为准。
> **单一事实源分工**：需求与决策见 `REQUIREMENTS.md`；阶段进度与路线图见 `PLAN.md`；渲染/变换/档位契约见 `docs/DISPLAY-RENDERING.md`；PAPI 模组对接见 `docs/PAPI-MOD-CONTRACT.md`；**新会话交接见 `docs/NEW-SESSION.md`**；当前版本号以仓库根 `VERSION` 文件为唯一事实源。
> 违反任一条铁律 = 任务不算完成。

---

## 1. 项目定位与技术基线

**定位**：Minecraft Java Edition **26.2** 的**纯原版**灯光扩展——**资源包 + 数据包**，不依赖任何 mod。玩家用铁砧把纸改名，放进展示框，就得到一盏灯；灯具是展示实体，不是方块。

| 项 | 值 | 说明 |
| :--- | :--- | :--- |
| 目标游戏版本 | 26.2（单一主目标） | 跨版本另建分支，不在一套包里兼容 |
| 数据包 `pack_format` | 107 | `datapack/pack.mcmeta` |
| 资源包 `pack_format` | 88 | `resourcepack/pack.mcmeta` |
| 运行依赖 | 无 | 纯原版；Fabric 飞行模拟模组只是**可选**的 PAPI 消费者 |
| 命名空间 | `airport` | 历史原因，含道路信号灯，不改名 |
| 版本号 | `YY.F.B` | 唯一事实源 `VERSION` |
| 构建 | `python tools/build.py` | 产出 `dist/` 两个 zip |

**不可假设**：任何跨版本的 `pack_format`、组件字段（`custom_model_data`、`custom_name`）、NBT 结构（`transformation`、`Facing`、`Tags`）都可能变；升级 MC 版本前先在副本上验证并更新本文基线表。

---

## 2. 仓库结构与模块边界

```text
VERSION                  版本号唯一事实源（如 26.3.0）
README.md                玩家向：安装 / 使用 / 兼容 / 限制（不得引用内部开发文档）
AGENTS.md                本文件：开发约束
REQUIREMENTS.md          需求、灯具规格、档位表、D 决策表
PLAN.md                  活态进度、路线图、任务卡、里程碑
docs/
  NEW-SESSION.md         新会话交接（现状/任务/工具/测试服/已知坑）
  DISPLAY-RENDERING.md   展示实体渲染与变换契约（所有灯具共用）
  HYBRID-LAMP.md         混合方案：原版方块（结构件 + 发光件）+ 交互箱
  PAPI-MOD-CONTRACT.md   PAPI 数据包 ↔ 飞行模拟模组的对接约定
  PAPI-RENDER-HANDOFF.md PAPI 客户端渲染交接说明（历史，保留参考）
  SIGNAL-LAMP.md         公路-机动车灯红：单模型版（26.3.0）推导，作历史基线保留
  DEPLOY.md              服务端/客户端部署步骤、SHA-1 校验
  archive/               已过时但保留的历史文档
  evidence/              实机验证证据（截图 / 日志 / 命令 / 数值）
datapack/                纯数据包：pack.mcmeta + data/
resourcepack/            纯资源包：pack.mcmeta + assets/
dist/                    构建产物（.gitignore）
tools/build.py           校验 + 打包 + 算 SHA-1
```

- **数据包**只负责逻辑（扫描、转换、回收、PAPI 更新），不得依赖资源包文件存在。
- **资源包**只负责模型/贴图/模型分派，不得含逻辑。
- 依赖方向：数据包通过 `block_state` / `custom_model_data` / `Tags` **约定**与资源包对接；约定变更必须两边同改、并更新 `docs/DISPLAY-RENDERING.md`。

---

## 3. 铁律

### 铁律一：纯原版可玩（生存底线）

- 不注册任何方块、物品、实体、维度和 registry 内容；不引用 mod API。
- 灯具全部是原版 `block_display` / `item_display` / `interaction`；外观只用原版方块（不可见载体或可见原版方块）与资源包模型。
- **优先原版方块**：能直接用可见原版方块拼出来的灯，不写自定义模型（零资源包、零档位）。
- 飞行模拟模组只能**读取**既有 `block_state` 与几何来渲染 PAPI，不得要求数据包为模组改变协议。

### 铁律二：数据包与资源包成套

- 任一模型/档位/CMD 变更必须同步数据包与资源包；只发一侧会出现“框消失、原地什么都没有”或模型错位。
- 两个 `pack.mcmeta` 的 `pack_format` 是基线表的一部分，升级需改表并实机验证。
- `dist/` 两个 zip 必须同版本号、同一次构建产出。

### 铁律三：档位预算（`light` 已满）

- **没有任何档位在用**：`light` 16 档、`barrier` 两状态、`structure_void` / `void_air` / `cave_air` 全部已释放（26.6.0–26.8.0，见 `REQUIREMENTS.md` §6）；新灯型一律优先原版方块。
- 新增灯型的路线优先级：**混合方案**（原版方块结构件 + 可选 CMD 发光件，见 `docs/HYBRID-LAMP.md`）→ **`item_display` + `custom_model_data`**（不占档位）→ 先腾出档位并在同一次提交更新档位表与本文铁律。
- 混合方案是「实体数换外观自由度」：扁平灯 2 件（与单模型持平）、立式 3 件、信号灯 5 件；密集灯场也适用（26.6.0 起跑道灯已全改）。
- 不得把不同朝向/颜色硬塞进同一个模型靠 `left_rotation` 糊弄；朝向差异大就单独建模或用统一变换公式计算。

### 铁律四：变换必须推导，禁止手调魔数

- `block_display` / `item_display` 的 `translation`、`left_rotation` 一律按 `docs/DISPLAY-RENDERING.md` 的渲染链公式计算。
- 手调出来的数必须在实机验证后写回文档（含推导过程），否则下次改动必然回退。
- 改动几何（尺寸、灯罩位置、缩放）后，必须重算所有朝向并同步 PAPI 模组侧常量。

### 铁律五：回收必须精确

- 灯具实体一律召唤在**方块角**（`align xyz`），模型靠 `translation` 推出去。
- 回收时对齐到方块角，按 **0.2 格（普通灯）/ 0.1 格（信号灯）**删除；信号灯 26.13.0 起正好 1.0 格宽、在本格内，但仍**禁止大半径**，否则误删邻居和同格普通灯。
- 回收入口按交互箱标签分流（`airport_signal_interact`），不得让两条回收路径互相误伤。

### 铁律六：不吞物品

- 任何不支持的朝向（天花板 `Facing:0`）、不匹配的名字，都必须**保持原样**：不清空框里的物品、不杀框。
- 转换函数只在真实生成灯具后，才清空物品并删除展示框。
- 回收必须原样返还：纸的名字、普通框/发光框。

### 铁律七：PAPI 双端一致

- PAPI 的红白阈值、灯头几何、识别用 `block_state` 是**数据包与模组的共享契约**。
- 任一项变更必须同时改 `docs/PAPI-MOD-CONTRACT.md` 与飞行模拟模组侧常量；只改一边视为未完成。
- 数据包侧只做“最近玩家”的兜底近似，多人各自视角由模组负责。

### 铁律八：版本号

- `VERSION` 文件是唯一事实源，格式 `YY.F.B`；`F`/`B` 累计不重置，跨年归零。
- 新增灯具 / 改模型 / 改材质 = `F+1`；只修 bug = `B+1`；两者都不重置。
- 发布前必须 `VERSION`、`pack.mcmeta` 描述、`dist` 文件名、`docs/DEPLOY.md` 示例四处一致。

### 铁律九：构建可复现

- 只用 `python tools/build.py` 打包；zip 内路径**必须正斜杠**，`pack.mcmeta`、`data/`、`assets/` 在根。
- 构建脚本先校验 JSON（含 BOM 检查）、`pack_format`、函数引用，再打包。
- 构建后把资源包 SHA-1 更新到 `docs/DEPLOY.md`（服务端 `resource-pack-sha1` 要用）。

### 铁律十：证据

- 实机验证（截图、`latest.log`、执行的命令、数值）放 `docs/evidence/`，文件名 `YYYY-MM-DD-主题.md`。
- 提交说明引用证据文件；没有证据的“已修复”不算完成。

### 铁律十一：文档单一事实源

- 决策表只在 `REQUIREMENTS.md`；进度只在 `PLAN.md`；渲染契约只在 `docs/DISPLAY-RENDERING.md`。
- 其他文档只引用，不复制大段内容；`README.md` 只写玩家可见内容。

### 铁律十二：性能

- `tick` 只扫描“框里是纸”的展示框（NBT 预过滤），不得无条件遍历全服实体。
- PAPI 每 5 tick 更新一次；160 格无玩家直接跳过。
- 新增扫描逻辑前先评估选择器成本，优先用 NBT/类型过滤。

---

## 4. 标准执行流与提交前自检

### 4.1 执行流

1. **Context Load**：读 `docs/NEW-SESSION.md`（新会话）→ `PLAN.md` 当前阶段 → `REQUIREMENTS.md` 对应 FR 与档位表 → 涉及变换/新灯型时读 `docs/DISPLAY-RENDERING.md`。
2. **Pre-check**：档位是否够、朝向语义是否支持、回收半径是否安全、数据包/资源包是否要同步、PAPI 契约是否受影响。
3. **Implement**：只改目标文件；同一文件里的废弃逻辑当场删掉。
4. **Verify**：`python tools/build.py` 通过；按 `REQUIREMENTS.md` §8 自测；证据落 `docs/evidence/`。
5. **Sync & Docs**：更新 `PLAN.md`（进度/证据）、必要时 `REQUIREMENTS.md`（规格/决策）、`VERSION`、`docs/DEPLOY.md` 的 SHA-1；然后 commit。

### 4.2 提交前自检

- [ ] 没有新增 registry 内容；纯原版客户端可玩
- [ ] 数据包/资源包的模型、档位、CMD 约定一致；`pack_format` 未变或已更新基线表
- [ ] 所有 `translation`/`left_rotation` 有推导与实机验证，没有裸魔数
- [ ] 回收半径安全；相邻灯、同格灯、天花板框都不会被误删/吞纸
- [ ] PAPI 阈值/几何改动已同步模组侧文档
- [ ] `VERSION`、`pack.mcmeta` 描述、dist 文件名、`DEPLOY.md` 一致；SHA-1 已更新
- [ ] `python tools/build.py` 通过；zip 内是正斜杠路径
- [ ] `PLAN.md` 已更新并引用 `docs/evidence/` 证据

---

## 5. 反模式

| 反模式 | 禁止原因 | 正确做法 |
| :--- | :--- | :--- |
| 手调 `translation` 直到“看起来对了” | 换个朝向/缩放就崩，无法维护 | 按渲染链公式算，实机验证后写回文档 |
| 用 `distance=..1.2` 之类大半径 `kill` | 宽灯（如 1.0 格信号灯）会误删邻居和同格灯 | 对齐方块角，按 0.1~0.2 格精确删除 |
| 新增灯型硬塞 `light` 档位 | 16 档已满，覆盖会破坏现有灯 | 用 `item_display` + CMD，或先腾档位并更新文档 |
| 只发资源包或只发数据包 | 玩家看到空白/错模型 | 两个 zip 同版本一起发布 |
| 数据包改了模型档位却不改资源包 | 显示错模型 | 同一次提交两边同改 |
| 只改 PAPI 数据包阈值 | 装模组玩家看到不一致的红白 | 同时改模组侧常量与契约文档 |
| 在 `tick` 里无条件 `@e` 全扫 | 服务器实体多时卡顿 | 用 NBT/类型预过滤，只扫“框里是纸” |
| 在 zip 里用反斜杠路径 | 游戏读不到资源 | `tools/build.py` 统一正斜杠 |
| JSON 带 BOM | 解析器可能报错 | 构建脚本检查并拒绝 |
| 把开发文档内容抄进 README | 玩家向文档污染、双份漂移 | README 只写安装/使用/限制 |

---

## 6. 版本号规则

格式 `YY.F.B`：

| 段 | 含义 | 示例 |
| :--- | :--- | :--- |
| `YY` | 年份后两位 | `26` = 2026 年 |
| `F` | 可感知的功能更新，累计计数 | 新增灯具类型、改模型、改材质 = +1 |
| `B` | BUG 修复，累计计数 | 只修问题、不改外观 = +1 |

**F 和 B 都是累计值，彼此不重置**；只有跨年（`YY` 变化）时两者一起归零。

```text
26.1.0   第一版功能：11 种机场灯光
26.2.0   新增 PAPI 灯
26.2.1   PAPI 外观调整 + 无玩家/背面全白 + 回收修复
26.2.2   修复灯体被统一放大
26.3.0   新增公路-机动车灯红（墙面信号灯）
26.4.0   信号灯改为混合方案（原版方块结构 + CMD 灯罩，一盏 4 实体）
26.5.0   信号灯红灯罩改原版方块（red_concrete），整盏灯零资源包
26.6.0   1–10 号机场灯改原版方块（灰混凝土底座/柱 + 彩色灯罩），释放 10 个档位
26.7.0   跑道端灯改原版方块（灰混凝土长条 + 2 绿 1 红灯罩）
26.8.0   PAPI 改原版方块（7 块灯体 + 4 个混凝土灯头），13 种灯全部零资源包
26.8.1   修 PAPI 灯头回归（灯头 summon 谓词误含 i0..i3）
26.9.0   新增跑道警戒灯（14 号）：黑黄黑警示条 + 红/黄灯头，全原版方块，四朝向绕方块中轴旋转
26.9.1   修回收不还纸：端灯/PAPI 灯罩漏打 airport_light_* 标签；build.py 增加回收标签校验
26.10.0  警戒灯压扁（总高 0.25→0.0625）+ 两个黄灯头交替闪（guard_blink，半周期 0.5s）
26.11.0  新增 15 跑道入口翼排灯 / 16 障碍灯 / 17 直升机坪灯（全原版方块，gen_extra_lamps.py）
26.12.0  17 号改名绿色直升机坪灯；新增 18 白色直升机坪灯（同几何换灯罩色）
26.13.0  13 号改名机动车信号灯（原公路-机动车灯红）+ 整灯 1.1→1.0 格宽
26.14.0  机动车信号灯三色循环：绿 10s → 黄闪 3s → 红 5s（18s 周期）
27.0.0   2027 年第一版（F、B 归零）
```

发布前检查 `VERSION` 与 `docs/DEPLOY.md` 示例、`dist/` 文件名一致。

---

## 7. 非平凡问题经验登记

修复构建、渲染、模型、回收、兼容类非平凡问题时，保留四段记录：

1. **现象**：玩家/日志看到什么；
2. **根因**：代码或坐标空间层面的原因；
3. **修复**：改了哪些文件、公式是什么；
4. **验证**：实机截图/日志/命令，放 `docs/evidence/`。

示例：信号灯东/西朝向问题 → 见 `docs/evidence/2026-12-07-signal-transform-check.md` 与 `docs/SIGNAL-LAMP.md`。

---

## 8. 远程同步

- 远程仓库：`https://github.com/RSDPolarbear/Mcoo-Lights-Addition.git`（`main` 为文档+双端源码；`resourcepack` / `datapack` 为单端分支；Releases 放两个 zip）。
- 每个可验证阶段或非平凡修复完成后：检查 `git status`，确认 `dist/`、临时日志、游戏截图未误提交，然后 commit。
- **推送需用户明确指示**（当前默认只在本地提交）。
