# REQUIREMENTS.md — Mcoo-Lights-addition 需求与决策规格

> 状态：**v1.0（2026-12-07）**。本文件是**唯一产品需求、灯具规格与决策（D1–D12）事实源**。
> 开发约束见 `AGENTS.md`；阶段进度见 `PLAN.md`；渲染/变换契约见 `docs/DISPLAY-RENDERING.md`；PAPI 模组对接见 `docs/PAPI-MOD-CONTRACT.md`；历史文档见 `docs/archive/`。
> 术语：灯具（Lamp）、转换（Convert）、回收（Pickup）、载体方块（Carrier Block）、档位（slot，指 `light` 的 level 或 `barrier` 的状态）、展示实体（Display Entity）。

---

## 1. 定位与范围

Mcoo-Lights-addition 是 Minecraft Java Edition **26.2** 的**纯原版**灯光扩展：**资源包 + 数据包**，不注册任何方块/物品/实体。玩家用铁砧把纸改名，放进展示框，原地生成一盏由 `block_display` / `item_display` 渲染的灯；右键回收纸和展示框。

### 1.1 范围内 / 范围外

| 范围内 | 范围外 |
| :--- | :--- |
| 机场灯光 11 种 + PAPI + 墙面信号灯 1 种 | 真实照明（灯具不发光，只渲染） |
| 地面展示框转换 / 墙面展示框转换 | 方块化、可挖掘、有碰撞的灯 |
| 右键精确回收纸 + 原展示框 | 多人各自视角（除 PAPI 由模组接管外） |
| PAPI 服务端兜底 + 模组客户端接管 | 客户端 mod 依赖、自定义 registry |
| 纯原版可玩、资源包/数据包成套 | 跨 MC 版本单包兼容 |

---

## 2. 部署形态与兼容

| 形态 | 资源包 | 数据包 | 结果 |
| :--- | :--- | :--- | :--- |
| A 完整 | ✅ | ✅ | 全部灯具正常 |
| B 只有资源包 | ✅ | ❌ | 原版纸和框正常，不会转换；无副作用 |
| C 只有数据包 | ❌ | ✅ | 12 种灯光**框消失、原地空白**（实体存在但载体方块无模型）；**唯一的例外是墙面信号灯**（26.5.0 起 4 件全是原版方块，照常显示）——仍**禁止**只发数据包 |
| D 装了飞行模拟模组 | ✅ | ✅ | PAPI 由客户端按本地玩家计算颜色，服务端只兜底 |

> 例外说明：`公路-机动车灯红` 用 `black/gray/red_concrete` + 实体 `brightness` 全亮，**不引用任何自定义模型或 CMD**，所以没资源包也长得一样。其余 12 种灯（11 种机场灯 + PAPI）都靠资源包重定义 `light` / `barrier` / `structure_void` / `void_air` / `cave_air` 的模型，**仍必须装资源包**。这个例外也是后续新灯型走混合方案（`HYBRID-LAMP.md`）的样板。

- 数据包按世界加载：`world/datapacks/`，`/reload` 或重启生效。
- 资源包可客户端手动启用，或服务端 `resource-pack=` 下发；建议 `require-resource-pack=true`。

---

## 3. 灯具清单与规格

### 3.1 总览（13 种）

| # | 名字（纸的 `custom_name`） | 类型 | 转换函数 | 灯体（`block_display`，26.6.0 起原版方块） | 灯罩 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 白色跑道边线灯 | 立式 | `convert_white` | `gray_concrete` 底座 0.25²×0.0625 + 柱 0.125²×0.3125 | `white_concrete` 0.25²×0.125 |
| 2 | 黄色跑道边线灯 | 立式 | `convert_yellow` | 同上 | `yellow_concrete` 0.25²×0.125 |
| 3 | 蓝色滑行道边线灯 | 立式 | `convert_blue` | 同上 | `light_blue_concrete` 0.25²×0.125 |
| 4 | 白色跑道中线灯 | 扁平 | `convert_center_white` | `gray_concrete` 底板 0.375²×0.03125 | `white_concrete` 0.125²×0.03125 |
| 5 | 红色跑道中线灯 | 扁平 | `convert_center_red` | 同上 | `red_concrete` 0.125²×0.03125 |
| 6 | 绿色滑行道中线灯 | 扁平 | `convert_center_green` | 同上 | `lime_concrete` 0.125²×0.03125 |
| 7 | 快速出口滑行道指示灯 | 扁平 | `convert_retil` | 同上 | `yellow_concrete` 0.125²×0.03125 |
| 8 | 跑道接地带灯 | 扁平 | `convert_tdz` | 同上 | `white_concrete` 0.125²×0.03125 |
| 9 | 侧边短排灯 | 扁平 | `convert_side_row` | 同上 | `red_concrete` 0.25²×0.03125 |
| 10 | 进近中线灯 | 扁平 | `convert_approach` | 同上 | `white_concrete` 0.25²×0.03125 |
| 11 | 跑道端灯 | 长条 | `convert_end_red` | `gray_concrete` 长条 0.75×0.25×0.1875（X 向 for r0/r2、Z 向 for r1/r3） | 2 × `lime_concrete` 0.1875²×0.0875（两端）+ 1 × `red_concrete` 0.25×0.1（中间） |
| 12 | PAPI灯 | 灯排 | `convert_papi` | `void_air` → `papi_body` | `light[8]` 白 / `cave_air` 红 |
| 13 | 公路-机动车灯红 | 墙面混合 | `convert_sig1` | 4 × `block_display`（`black_concrete` 外壳 + 2 × `gray_concrete` 灭灯罩 + `red_concrete` 红灯罩） | 灯罩 `brightness` 全亮（原版方块，零资源包） |

> 命名空间固定 `airport`（历史原因，含道路信号灯）。
> 1–11 号与 13 号**全部为原版方块，不需要资源包**（11 号自 26.7.0 起）；只有 12 号 PAPI 仍用资源包模型（`light[8]`/`cave_air` 是模组识别契约）。

### 3.2 跑道端灯（朝向由最近的玩家决定）

- 转换瞬间取 8 格内最近玩家 yaw，分四档：`airport_rot_0/90/180/270`（0=南，180=北，90=西，270=东）。
- 绿灯面朝玩家；灯体只有两种几何（X 向长 / Z 向长），四档差异由**灯罩 3 片的朝外方向**区分：`r0`/`r2` 互为镜像、`r1`/`r3` 是 90° 版。
- 26.7.0 起灯体与灯罩都是原版方块（见 §3.1 第 11 行），件表由 `tools/gen_end_lamp.py` **逐元素**从原模型换算，禁止手改。
- 整灯 = 1 灯体 + 3 灯罩 = **4 个展示实体**（资源包模型版是 2 个）。
- 放下后不能旋转。

### 3.3 PAPI 灯（最终参数）

**结构**

- 1 个灯体（`block_display` + `minecraft:void_air`）+ 4 个灯头（`block_display`）。
- 灯体模型 5 格宽 × 2 格高，缩放 `[1.6667, 1, 1.6667]`。
- 灯头 white 用 `light[8]`、red 用 `cave_air`，缩放 `[1.6667, 1, 1.6667]`。

**几何**

| 项 | 值 |
| :--- | :--- |
| 灯头宽 | 0.833 格（灯罩 0.60 × 0.60） |
| 灯头间距 | 1.25 格 |
| 灯头位置（相对角点） | -1.375 / -0.125 / 1.125 / 2.375，z = 0.344 |
| 横梁 | y 13.5~16，厚 0.16 格 |
| 底座 | 2 格宽 |
| 灯罩中心 | 灯座 + 1.5 格 |
| 回收半径 | 4.6 格 |

**朝向**

- 按最近玩家 yaw 分四档：`airport_papi_rot_0/90/180/270`。
- 灯体用 `left_rotation` 四元数旋转 + 平移补偿 `T = C − R·S·C`；灯头位置绕方块中心 `(0.5, 0.5)` 旋转。

**判定（数据包 + 模组一致）**

- 下滑角 3°，阈值 `1.4° / 4.6° / 6.2° / -0.2°`（灯头 i0..i3）。
- 视线角 > 阈值 → 白，否则红。
- 数据包：`tan²` 常数 `1180 / 647 / 60 / 1`（×100000），避免开方。
- 只检测灯面正面（前向距离 > 0），10 格内冻结，±10% 迟滞，每 5 tick 更新。
- **160 格内无玩家 → 自动恢复全白**；**玩家在灯背面 → 全白**（正面但 <10 格仍冻结）。

### 3.4 公路-机动车灯红（墙面信号灯，全原版方块混合方案）

- 只支持墙面展示框（`Facing` 2/3/4/5）；天花板朝下（0）与地面（1）不转换。
- 整灯 = **4 个 `block_display` + 1 个 `interaction`**，**全部使用原版方块，不需要资源包**：
  - 外壳：`black_concrete` 1.1 × 0.45 × 0.1875；
  - 灭灯罩 ×2：`gray_concrete` 0.25 × 0.25 × 0.115；
  - 红灯罩：`red_concrete` 0.25 × 0.25 × 0.115，`brightness:{block:15,sky:15}` 强制全亮 —— **只发光、不产生真实光照**（展示实体不参与光照）。
- 整灯包围盒 1.1 × 0.45 × **0.2925** 格，背面距墙 0.02 格。
- 变换：`C_lamp(d) = (0.5,0.5,0.5) − d·k`，`k = 0.5 − 0.02 − 0.1875/2 = 0.38625`；多件枢轴式见 `docs/HYBRID-LAMP.md` §3.1.1，16 条数值由 `tools/proto_signal_block.py --write` 生成，`tools/check_transforms.py` 校验。
- 点击箱 1 个 `interaction`（1.2 × 0.5，格子中心，带 `airport_signal_interact`）；来源框类型记在**交互箱**上；回收按方块角 **0.1 格**删除全部 4 件。
- 备选（不发布，仅对照）：`tools/proto_signal_block.py --variant cmd` 可生成「`item_display` + CMD 30 玻璃罩」版本，用于观感 A/B。

---

## 4. 功能需求

### FR-01 纸改名与转换

- 纸用铁砧改名为灯具名（完全一致）；放进**朝上**的展示框（`Facing:1`）。
- 下一个 tick：清空框内物品、删除展示框、原地 summon 灯体 + 灯罩 + interaction。
- 名字兼容纯字符串与文本组件两种 NBT 存法。
- 不匹配的名字、非朝上的框：保持原样。

### FR-02 灯具种类与外观

- 3.1 表中的 13 种灯；每种由“灯体模型 + 灯罩模型”组成（信号灯为单模型）。
- 灯体不发光（跟随环境光）；灯罩一律 `brightness:{block:15,sky:15}` 强制全亮。

### FR-03 回收

- 右键灯的 interaction：灯消失，还给纸 + 原展示框（普通/发光按来源）。
- 回收按方块角精确半径（普通灯 0.2，信号灯 0.1），不得误删相邻灯或同格另一盏灯。
- 没有对应 interaction 时不触发。

### FR-04 墙面信号灯

- 墙面框（2/3/4/5）放 `公路-机动车灯红` → 转成信号灯，灯面朝外、贴墙。
- 四个朝向几何一致：1.1 × 0.45、背面距墙面 ≤0.02 格。
- 天花板框不转换，不得吞纸。

### FR-05 PAPI 动态红白（数据包兜底）

- 每 5 tick 取最近玩家，按 3.3 的阈值计算 4 个灯头的红/白，切换 `block_state`。
- 只对正面、距离 >10 格更新；160 格无玩家恢复全白；背面全白。
- 提供 `tan²` 常数与迟滞，避免近距离抖动。

### FR-06 PAPI 模组契约

- 模组客户端识别 `light[8]` / `cave_air` 且 `scale≈1.6667` 的灯头，按本地玩家角度覆盖颜色。
- 阈值、几何、识别 state 变更必须同步 `docs/PAPI-MOD-CONTRACT.md` 与模组侧常量。

### FR-07 模型档位与扩展

- `light` 16 档已全部分配（§6 表）；新增灯型必须走 `item_display` + CMD（不占档位），或先腾档位。
- 物品模型分派：`assets/minecraft/items/paper.json` 的 `range_dispatch`，阈值 20 = 信号灯，30/31/32 预留灯罩色。

### FR-08 打包与版本

- 产物：`dist/Mcoo-Lights-addition-<VERSION>-{datapack,resourcepack}.zip`。
- `VERSION` 是唯一版本号事实源；`pack.mcmeta` 描述、dist 文件名、`docs/DEPLOY.md` 示例必须一致。
- 数据包/资源包必须同版本、同一次构建产出。

### FR-09 部署

- 数据包放 `world/datapacks/`，`/reload` 或重启；资源包客户端启用或服务端下发（含 SHA-1）。
- 详见 `docs/DEPLOY.md`。

### FR-10 兼容与降级

- 纯原版客户端完整可用（这是硬需求）。
- 与其它修改 `light`/`barrier`/`structure_void`/`cave_air`/`void_air` 资源包冲突，只能二选一（见 README）。

---

## 5. 非功能需求

- **NFR-01 性能**：`tick` 只扫“框里是纸”的展示框；PAPI 每 5 tick 一次、无玩家跳过；正常服务器开销可忽略。
- **NFR-02 可维护**：每个 `convert_<灯>` 只打标签；模型/几何集中在 `convert_now`；回收与转换对称。
- **NFR-03 兼容**：纯原版；不依赖 Sodium/Iris；展示实体渲染走原版管线。
- **NFR-04 安全**：名字匹配是固定字符串，不拼接玩家输入；无网络与文件 IO。
- **NFR-05 可复现**：`python tools/build.py` 校验 + 打包 + 算 SHA-1；zip 内路径正斜杠。
- **NFR-06 文档**：需求/决策、进度、渲染契约各自单一事实源；README 只写玩家可见内容。

---

## 6. 模型档位分配（26.7.0 后：只剩 PAPI）

26.6.0 / 26.7.0 把 1–11 号灯改成原版方块后，`light` / `barrier` / `structure_void` 全部释放，只剩 PAPI：

| 载体 | 状态 / level | 模型 | 用途 |
| :--- | :--- | :--- | :--- |
| `light` | 8 | `papi_head_white` | PAPI 白灯头（模组识别契约，见 `docs/PAPI-MOD-CONTRACT.md`） |
| `void_air` | — | `papi_body` | PAPI 灯体 |
| `cave_air` | — | `papi_head_red` | PAPI 红灯头 |

**已释放**：`light` 0–7 与 9–15（共 15 档）、`barrier` 两个状态、`structure_void`。

**结论**：档位完全不是瓶颈。新灯型不用考虑档位，直接走原版方块（`docs/HYBRID-LAMP.md`）。
清空 PAPI 依赖后，资源包将只剩 PAPI 一个用途（见 `PLAN.md` T4）。

物品模型分派（`assets/minecraft/items/paper.json`）：

| CMD | 模型 | 用途 |
| :--- | :--- | :--- |
| 20 | `airport:item/item_vehicle_red` | 旧版信号灯整灯（26.3.0，已被混合方案取代，资产保留） |
| 30 / 31 / 32 | `airport:item/lens_red` / `lens_yellow` / `lens_green` | 预留：玻璃灯罩（26.5.0 起信号灯改用 `red_concrete` 方块，不再占用） |

---

## 7. 决策记录（D1–D15）

| ID | 决策项 | 状态 | 结论 |
| :--- | :--- | :--- | :--- |
| D1 | 运行依赖 | 已确认 | **纯原版**：资源包 + 数据包，不注册 registry，不需要 mod；模组只可读取 PAPI 信号 |
| D2 | 灯具实现 | 已确认 | 全部是展示实体（`block_display` / `item_display`）+ `interaction`，不是方块 |
| D3 | 载体方块 | 已确认 | 用不可见原版方块当模型载体：`light` / `barrier` / `structure_void` / `void_air` / `cave_air` |
| D4 | PAPI 双端 | 已确认 | 数据包按最近玩家兜底；装模组客户端按本地玩家覆盖；阈值/几何为共享契约 |
| D5 | 新增灯型路线 | 已确认 | `light` 已满 → 走 `item_display` + CMD（信号灯为第一个案例） |
| D6 | 回收半径 | 已确认 | 对齐方块角；普通灯 0.2、信号灯 0.1；禁止大半径 |
| D7 | 墙挂信号灯朝向 | 已确认 | 只支持水平四向（Facing 2/3/4/5）；天花板不转换 |
| D8 | 版本号 | 已确认 | `YY.F.B`，`VERSION` 为唯一事实源，F/B 累计、跨年归零 |
| D9 | 发布形态 | 已确认 | 两个独立 zip（数据包/资源包）同版本发布；不合并 |
| D10 | 仓库分支 | 已确认 | `main` 文档+双端源码；`resourcepack` / `datapack` 单端分支；Releases 放 zip |
| D11 | 亮度策略 | 已确认 | 灯体跟随环境光；灯罩 `brightness 15`；信号灯红灯罩用 `light_emission:15` |
| D12 | 文档结构 | 已确认 | AGENTS / REQUIREMENTS / PLAN / docs（契约、案例、部署、证据）；README 玩家向 |
| D13 | 信号灯发光层 | 已确认 | 26.5.0 起用**原版方块**（`red_concrete` + 实体 `brightness` 全亮），整灯零资源包；CMD 30 玻璃罩退为对照组（`--variant cmd`） |
| D14 | 机场灯实现 | 已确认 | 26.6.0 起 1–10 号机场灯用**原版方块**（灰混凝土底座/柱 + 彩色混凝土灯罩），灯体/灯罩由 `tools/gen_airport_lamps.py` 件表生成 |
| D15 | 跑道端灯实现 | 已确认 | 26.7.0 起端灯也用原版方块：`gray_concrete` 长条 0.75×0.25×0.1875 + 2 绿 1 红混凝土灯罩（逐元素从原模型换算，`tools/gen_end_lamp.py`）；只剩 PAPI 依赖资源包 |

---

## 8. 验收标准（每次发布前逐条过）

1. `/reload` 后无 `Failed to load function` 报错。
2. 地面框放 11 种机场灯：模型、颜色、朝向正确；右键返还纸 + 原框。
3. PAPI：4 灯头按高度红白变化；无玩家/背面全白。
4. 墙面框四向放 `公路-机动车灯红`：贴墙、面朝外、红灯亮、不歪；每盏 4 个展示实体（外壳 + 2 灭灯罩 + 1 红灯罩）齐全，**不需要资源包也是这个样子**。
5. 相邻两格各一盏信号灯：回收其中一盏，另一盏仍完好。
6. 天花板框放同名纸：不转换，框和纸都在。
7. 两个 `pack.mcmeta` 版本匹配、dist 两个 zip 同版本、资源包 SHA-1 与 `docs/DEPLOY.md` 一致。

---

## 9. 变更记录

| 日期 | 版本 | 变更摘要 |
| :--- | :--- | :--- |
| 2026-12-07 | v1.0 | 建立需求/决策基线：13 种灯具、档位表（light 已满）、PAPI 与信号灯参数、D1–D12；文档结构对齐 AGENTS/REQUIREMENTS/PLAN 三件套 |
