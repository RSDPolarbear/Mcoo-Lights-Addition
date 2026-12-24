# docs/DISPLAY-RENDERING.md — 展示实体渲染与变换契约

> 本文件是**唯一渲染/变换事实源**：所有灯具的坐标空间、变换公式、朝向语义、亮度与回收坐标系都以本文为准。
> 档位（`light` / `barrier` / … → 模型）的**分配表**在 `REQUIREMENTS.md` §6，本文只写“怎么用、怎么算、怎么验”。
> 案例：`docs/SIGNAL-LAMP.md`（墙面信号灯四朝向）。
> 结构件 + 发光件的多实体组合方案（提案，未实现）：`docs/HYBRID-LAMP.md`。

---

## 1. 两类展示实体

| | `minecraft:block_display` | `minecraft:item_display` |
| :--- | :--- | :--- |
| 模型来源 | `block_state` → 方块模型 | `item` 的物品模型（可 `custom_model_data` 分派） |
| 模型坐标 | 方块模型坐标 ÷16 → **0..1 格** | 物品模型坐标 ÷16 → **0..1 格** |
| 内置居中 | 无 | `ItemTransform.NO_TRANSFORM` 会 `translate(-0.5,-0.5,-0.5)` |
| 内置翻转 | 无 | 渲染时额外 `Axis.YP.rotation(π)`（180°Y） |
| 占档位 | 是（`light` 已满） | 否（走 CMD） |
| 适用 | 机场灯体/灯罩 | 信号灯、需要任意朝向/颜色的新灯型 |

**共同点**：实体自身位置 = 模型原点；`align xyz` 后落在**方块角**，模型靠 `translation` 推出去。

---

## 2. 变换公式（核心）

`transformation` 的矩阵是 `T · R_left · S · R_right`（`com.mojang.math.Transformation`），即先缩放、再左旋，最后平移。

### 2.1 `block_display`

```text
世界坐标 = 实体位置 + T + R_left · S · v      （v = 模型坐标，0..1 格）
```

要绕模型上的点 `C` 旋转：

```text
T = C − R_left · S · C
```

> 例：PAPI 灯体用 `left_rotation` 四档 + `T = C − R·S·C` 绕方块中心转。

### 2.2 `item_display`

渲染链（26.2 源码核对：`DisplayRenderer$ItemDisplayRenderer.submitInner`、`ItemTransform`、`FaceBakery`）：

```text
世界坐标 = 实体位置 + T + R_left · ( Ry180 · ( v − 0.5 ) )
```

- `v`：物品模型坐标 ÷16（`FaceBakery.bakeVertex` 里 `from.div(16)`）；
- `v − 0.5`：`ItemTransform.NO_TRANSFORM.apply` 的居中平移；
- `Ry180`：`item_display` 渲染时内置的 180°Y 翻转。

模型“中心点” `v_c` 的补偿（`v_c` 通常是 0，即模型以原点为中心建模）：

```text
T = C − R_left · ( Ry180 · ( v_c − 0.5 ) )
```

`v_c = 0` 时 `Ry180·(−0.5,−0.5,−0.5) = (0.5,−0.5,0.5)`，所以：

```text
T = C − R_left · ( 0.5, −0.5, 0.5 )
```

### 2.3 四元数

`left_rotation` 是 `[x,y,z,w]`。绕 Y 轴旋转角 θ：

```text
[x,y,z,w] = [0, sin(θ/2), 0, cos(θ/2)]
```

| θ | 四元数 | 把模型 +Z 转到 |
| :--- | :--- | :--- |
| 0° | `[0,0,0,1]` | +Z（南） |
| +90° | `[0,0.7071,0,0.7071]` | +X（东） |
| 180° | `[0,1,0,0]` | −Z（北） |
| −90° | `[0,-0.7071,0,0.7071]` | −X（西） |

> JOML 右手系：+90°Y 把 +Z 转到 +X。写反一个符号，灯就会背对玩家。

---

## 3. 朝向语义（展示框）

- `Facing`：0=下、1=上、2=北、3=南、4=西、5=东（`Direction.LEGACY_ID_CODEC`）。
- 展示框实体位置（`HangingEntity`）：`Vec3.atCenterOf(blockPos).relative(direction, -0.46875)`，即**贴在朝向的背面**：
  - 朝北（2）：框在方块南侧 `z≈0.969`，物品面向北；
  - 朝南（3）：框在方块北侧 `z≈0.031`；
  - 朝西（4）：框在方块东侧 `x≈0.969`；
  - 朝东（5）：框在方块西侧 `x≈0.031`。
- 四个水平朝向的框都在**本方块内**，所以 `align xyz` 都落在同一个方块角。
- 转换时只处理 1（地面）与 2/3/4/5（墙面）；0（天花板朝下）必须保持原样、不吞纸。

---

## 4. 案例：信号灯四朝向参数

26.13.0 起 `机动车信号灯`（原 `公路-机动车灯红`）是**全原版方块的混合方案**（见 `docs/HYBRID-LAMP.md`）：**4 个 `block_display`**，同格同角，全部靠 `translation` 推出，**不依赖资源包**；外壳长边收到 **1.0 格**，整灯不再伸出本格。26.15.0 起三只灯罩为红/黄/绿三色，并按 X 轴 / Z 轴反相做 20s 两相位交替；26.16.0 起外壳高收到 0.375，四边距与灯罩间隙统一 0.0625。

南向（`R = 单位`）规范布局的件心 `C_p` 与尺寸（面向灯面左→右 = 红 / 黄 / 绿）：

| 件 | 外观 | `C_p` | `S` | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `minecraft:black_concrete` | (0.5, 0.5, 0.11375) | 1.0 × 0.375 × 0.1875 | `airport_sig_housing` |
| 红灯罩 | `minecraft:red_concrete`（初始：X 轴 15 / Z 轴 2） | (0.1875, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_sig_lens` + `airport_sig_red` |
| 黄灯罩 | `minecraft:yellow_concrete`（初始 2） | (0.50, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_sig_lens` + `airport_sig_yellow` |
| 绿灯罩 | `minecraft:lime_concrete`（初始：Z 轴 15 / X 轴 2） | (0.8125, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_sig_lens` + `airport_sig_green` |

> 四边距（左/右/下/上）与灯罩间隙均为 **0.0625（1px）**：外壳 16×6px、灯罩 4×4px。
> 所有件另带轴向标签：Facing 2/3 → `airport_sig_axis_z`（南北向），Facing 4/5 → `airport_sig_axis_x`（东西向）。
> 三色灯罩全部保留颜色，只切 `brightness`（亮 15 / 灭 2），不换 `block_state`；不再使用 CMD 玻璃罩对照版。

灯心与朝向：

| Facing | d | `C_lamp(d)` | `R_left` |
| :--- | :--- | :--- | :--- |
| 2 北 | (0,0,−1) | (0.5, 0.5, 0.88625) | `[0,1,0,0]` |
| 3 南 | (0,0,1) | (0.5, 0.5, 0.11375) | `[0,0,0,1]` |
| 4 西 | (−1,0,0) | (0.88625, 0.5, 0.5) | `[0,−0.70711,0,0.70711]` |
| 5 东 | (1,0,0) | (0.11375, 0.5, 0.5) | `[0,0.70711,0,0.70711]` |

逐件 `translation` 由 `T = C_lamp(d) + R·(C_p − C_lamp(南) − S/2)` 算出（4 件全是 `block_display`），见 `docs/HYBRID-LAMP.md` §3.1.1。

- **生成**：`python tools/proto_signal_block.py --write` 直接改写 `convert_now.mcfunction` 的信号灯段；**不要手改数值**。
- **校验**：`python tools/check_transforms.py` 解析数据包文本，按上式独立重算四朝向包围盒（贴墙 0.02、**1.0**×0.375×**0.2925**、灯面朝外），并校验轴向标签与初始亮度（Z 轴绿 15 / X 轴红 15）。
- 整灯包围盒：`x[0.0,1.0] y[0.3125,0.6875] z[0.02,0.3125]`（南向，1.0 × 0.375 × 0.2925）；四边距 0.0625。

**两轴交替（26.15.0）——`vehicle_signal_cycle.mcfunction`**

- `tick` 每 5 tick 预过滤（场上有 `airport_sig_lens` 才调用）一次；计数器 `#vs airport.signal` 0..79，80 × 5 = **400 tick = 20s** 一周期。
- **Z 轴**（`airport_sig_axis_z`，Facing 2/3）：绿 `0..27`（7s）→ 黄 `28..39`（3s）→ 红 `40..79`（10s）。
- **X 轴**（`airport_sig_axis_x`，Facing 4/5）：红 `0..39`（10s）→ 绿 `40..67`（7s）→ 黄 `68..79`（3s）。
- 每拍先把三只灯罩全部 `brightness 2`，再按轴/相位点亮当前色 `brightness 15`；黄相位用 `(#vs − 28) % 4 ≤ 1`（Z）/ `(#vs − 68) % 4 ≤ 1`（X）控制 **0.5s 亮 / 0.5s 灭 × 3 闪**。
- **两轴反相**：任一时刻只有一轴绿/黄，另一轴红，不会四个方向同时绿；同轴同相。
- 旧 26.14.0 及更早信号灯没有轴向标签，需回收重放一次。
- 性能：无信号灯时 `tick` 预过滤跳过；有灯时每 5 tick 最多 2 次 `data merge`（全灭 + 当前轴当前色）。

---

### 4.1 案例：机场灯（1–10 号，26.6.0 全原版方块）

这 10 种灯的模型都**绕 Y 轴对称**（圆/方底座 + 中心灯罩），所以只需要平移，不需要旋转：`T = C − S/2`。
件表由 `tools/gen_airport_lamps.py` 定义并生成，禁止手改 `convert_now.mcfunction` 里的数值。

| 件 | 方块 | `S`（格） | `C`（格） | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| 立式 底座 | `gray_concrete` | 0.25 × 0.0625 × 0.25 | (0.5, 0.03125, 0.5) | 贴地 |
| 立式 柱 | `gray_concrete` | 0.125 × 0.3125 × 0.125 | (0.5, 0.21875, 0.5) | 接底座 |
| 立式 灯罩 | `white/yellow/light_blue_concrete` | 0.25 × 0.125 × 0.25 | (0.5, 0.4375, 0.5) | 柱顶，`brightness` 全亮 |
| 扁平 底板 | `gray_concrete` | 0.375 × 0.03125 × 0.375 | (0.5, 0.015625, 0.5) | 贴地 |
| 扁平 灯罩（retil） | 彩色混凝土 | 0.125 × 0.03125 × 0.125 | (0.5, 0.046875, 0.5) | 5 种：白/红/绿/黄 |
| 扁平 灯罩（大） | 彩色混凝土 | 0.25 × 0.0625 × 0.25 | (0.5, 0.0625, 0.5) | 侧边短排（红）/ 进近（白）；26.34.0 起厚度 1px |

- 整灯高度：立式 0.5 格（灯罩顶 y=0.5）；扁平小灯罩（4–8 号）0.0625 格（1px）；扁平大灯罩（9/10 号）0.09375 格（1.5px，26.34.0 起）。
- 实体数：立式 **3**（2 体 + 1 罩）、扁平 **2**（1 体 + 1 罩）；全部在同一方块角，回收仍按 **0.2 格**。
- 颜色映射：白 `white_concrete` / 黄 `yellow_concrete` / 红 `red_concrete` / 绿 `lime_concrete` / 蓝 `light_blue_concrete`。
- 自检：`python tools/gen_airport_lamps.py --check`（贴地、不超出本格）。

### 4.2 案例：跑道端灯（11 号，26.7.0 全原版方块）

端灯**不是**绕 Y 轴对称的，所以四朝向不能靠一个模型 + `left_rotation` 糊，而是四档各自生成件：

| 件 | 方块 | 尺寸（格） | 位置 |
| :--- | :--- | :--- | :--- |
| 灯箱 | `gray_concrete` | 0.75 × 0.25 × 0.1875（X 向，r0/r2）<br>0.1875 × 0.25 × 0.75（Z 向，r1/r3） | 中心 (0.5, 0.125, 0.5) |
| 绿珠 ×2 | `lime_concrete` | 0.1875 × 0.0875 × 0.03125 | 长条两端，贴着灯箱侧面外凸 |
| 红珠 ×1 | `red_concrete` | 0.25 × 0.1 × 0.03125 | 正中，贴另一侧外凸 |

- 生成方式：`tools/gen_end_lamp.py` **逐元素**读 `end_lens_r0..r3.json`，把每块薄片换成一个同尺寸方块；垂直于长条的坐标改成"贴着灯箱新侧面算"，所以灯箱改厚薄时灯罩自动跟随。
- 灯珠垂直中心 `LENS_Y_CENTER = 0.16`（"中上"，不贴顶不居中）；红珠比绿珠大，宽度正好填满两块绿珠之间的 0.375..0.625。
- 四朝向差异：`r0`/`r2` 绿面朝向相反、灯箱同为 X 向；`r1`/`r3` 是 Z 向版。红绿面**由原模型的 elements 决定**，不要按 `left_rotation` 推。
- 整灯 = 1 + 3 = **4 个展示实体**；全部在方块角，回收仍按 **0.2 格**。

### 4.3 案例：PAPI 灯（12 号，26.8.0 全原版方块）

PAPI = 1 台龙门架 + 4 个可切换颜色的灯头，全部原版方块。

| 件 | 方块 | 尺寸 / 位置（放大后，格） |
| :--- | :--- | :--- |
| 底座 | `gray_concrete` | 2.0 × 0.125 × 0.48，贴地 |
| 立柱 | `gray_concrete` | 0.67 × 0.875 × 0.34 |
| 横梁 | `gray_concrete` | **5.0** × 0.156 × 0.39，y 0.84~1.0 |
| 灯箱面板 ×4 | `gray_concrete` | 0.83 × 1.03 × 0.35，y 0.94~1.97 |
| 灯头 ×4 | `white_concrete` / `red_concrete` | 0.6 × 0.6 × 0.075，中心在实体 **y + 1.5**，沿局部 −Z 再前移 **0.06** |

- 灯体件：`T = T_body(rot) + R·(C_scaled − S/2)`，`T_body` 四朝向照抄旧数据包（`[−0.3334,0,−0.3334]` 等），`C_scaled/S` 由 `papi_body.json` 按 `[1.6667,1,1.6667]` 放大得到。
- 灯头：`T = R·((0, 1.5, −0.06) − S/2)`；灯头实体位置沿用旧数据包的 4 个偏移。
- **双写坑**：灯头 `transformation` 在 `convert_now.mcfunction`（召唤）与 `papi_head_update.mcfunction`（每 5 tick 的 `data merge`）各写一次，改几何必须两处同改。
- 整台 **11 个实体**（7 + 4），零资源包；回收按 `airport_lamp` 在方块角 0.2 格删除。

### 4.4 案例：跑道警戒灯（14 号，26.9.0 新增；26.10.0 压扁 + 交替闪）

警戒灯的两个灯头分列左右，**不是**绕 Y 轴对称的，所以和端灯一样按四朝向各生成一套件。

| 件 | 方块 | `S`（格，r0） | `C`（格，r0） |
| :--- | :--- | :--- | :--- |
| 警示条 左 | `black_concrete` | 0.25 × 0.03125 × 0.375 | (0.25, 0.015625, 0.5) |
| 警示条 中 | `yellow_concrete` | 0.25 × 0.03125 × 0.375 | (0.5, 0.015625, 0.5) |
| 警示条 右 | `black_concrete` | 0.25 × 0.03125 × 0.375 | (0.75, 0.015625, 0.5) |
| 灯头 A | `yellow_concrete`（`brightness` 15/2 交替） | 0.1875 × 0.03125 × 0.1875 | (0.3125, 0.046875, 0.5) |
| 灯头 B | `yellow_concrete`（`brightness` 15/2 交替） | 0.1875 × 0.03125 × 0.1875 | (0.6875, 0.046875, 0.5) |

四朝向推导（与端灯同一套 `airport_rot_*` 分档）：

- 基准 r0 长边沿 X；其余朝向 = 把件绕**方块竖直中轴** `(0.5, 0.5)` 逆/顺时针转 90° 的整数倍：
  `C' = center + R(a)·(C − center)`，`R(a) = [[cos a, sin a], [−sin a, cos a]]`（作用在 (x, z) 上），
  角度映射 `r0 → 0°`、`r90 → −90°`、`r180 → 180°`、`r270 → +90°`。
- **轴对齐长方体转 90° 仍是轴对齐长方体**，所以转 90/270 时只需交换 `S` 的 X/Z 分量（`S' = (S_z, S_y, S_x)`），
  `left_rotation` 保持单位四元数，`T = C' − S'/2`。这就是"朝向差异不靠 `left_rotation` 糊"的具体做法。
- 整灯包围盒（四朝向都在 0..1 格内）：r0/r180 `x[0.125,0.875] y[0,0.0625] z[0.3125,0.6875]`；
  r90/r270 为 X/Z 互换。回收按普通灯 **0.2 格**。
- 生成：`python tools/gen_guard.py --write`（`--check` 自检贴地/不越格）；数值禁止手改。

**交替闪（26.10.0 起）——`guard_blink.mcfunction`**

- 灯头召唤时分别带 `airport_guard_a` / `airport_guard_b`；`tick` 每 5 tick 用 `if entity @e[tag=airport_guard_a,limit=1]` 预过滤后调用 `guard_blink`。
- 计数器 `#gb airport.guard` 在 0..3 循环：相位 0/1 → A 亮 B 灭，相位 2/3 → A 灭 B 亮 ⇒ 半周期 **10 tick（0.5s）**、整周期 1s。
- 亮 = `brightness:{block:15,sky:15}`，灭 = `brightness:{block:2,sky:2}`（保留黄色，不换 `block_state`）。
- **写法约束**：`data merge entity` 只接受单个实体，必须 `as @e[...] run data merge entity @s`；直接写 `@e[...]` 会让整个函数在**解析期**就加载失败（表现为 `Unknown function`）。`tools/build.py` 已加校验。

### 4.5 案例：跑道入口翼排灯（15 号，26.11.0 新增）

**复用 11 号端灯的灯体，只留单侧绿珠**（去掉红珠），方向随玩家 yaw，所以和端灯一样按四朝向生成：

| 件 | 方块 | `S`（格，r0） | `C`（格，r0） |
| :--- | :--- | :--- | :--- |
| 灯体（同端灯） | `gray_concrete` | 0.75 × 0.25 × 0.1875 | (0.5, 0.125, 0.5) |
| 绿珠 ×2（单侧） | `lime_concrete`（`brightness` 全亮） | 0.1875 × 0.0875 × 0.03125 | (0.28125 / 0.71875, 0.16, 0.390625) |

- 绿珠贴长条 **−Z 侧**外凸（r0/r90 一侧，r180/r270 镜像到 +Z 侧），只保留端灯那两颗绿珠，**没有红珠**。
- 变换与 11/14 号同一套：绕 `(0.5, 0.5)` 转 90° 整数倍、`S' = (S_z, S_y, S_x)`、`T = C' − S'/2`，无 `left_rotation`。
- 整灯包围盒 r0 `x[0.125,0.875] y[0,0.25] z[0.375,0.5938]`（0.75 × 0.25 × 0.21875），r90/r270 为 X/Z 互换；回收 **0.2 格**。
- 生成：`tools/gen_extra_lamps.py --write`。

### 4.6 案例：障碍灯（16 号，26.11.0 新增）

绕 Y 轴对称（方底座 + 方杆 + 方灯头），只需平移：

| 件 | 方块 | `S`（格） | `C`（格） |
| :--- | :--- | :--- | :--- |
| 底座 | `gray_concrete` | 0.375 × 0.03125 × 0.375 | (0.5, 0.015625, 0.5) |
| 杆 | `gray_concrete` | 0.1875 × 0.5625 × 0.1875 | (0.5, 0.3125, 0.5) |
| 灯头 | `red_concrete`（`brightness` 全亮） | **0.375 × 0.375 × 0.375**（正方体） | (0.5, 0.78125, 0.5) |

- 整灯 `0.375 × 0.96875 × 0.375`，四朝向都不需要（正方对称），`T = C − S/2`。
- 尺寸按"航空器从空中看得见"放大过：红灯头 0.375² 是初版 0.25² 的 2.25 倍截面，杆加粗到 0.1875²，灯头从扁块改成**正方体**。
- 回收 **0.2 格**（全部在本格内）。

**慢闪（26.11.0）——`obstruction_blink.mcfunction`**

- 灯头带 `airport_light_obstruction`；`tick` 每 5 tick 预过滤（`tag=airport_light_obstruction,tag=airport_lens,limit=1`）后调用。
- 计数器 `#ob airport.obstruction` 0..7 循环 = **40 tick（2s）**：相位 0/1 亮（0.5s）、相位 2..7 灭（1.5s）→ **30 闪/分钟**（中强度障碍灯惯例）。
- 亮 = `brightness:{block:15,sky:15}`，灭 = `brightness:{block:0,sky:0}`（红灯变暗，不换方块）。

### 4.7 案例：绿色 / 白色直升机坪灯（17 / 18 号，26.11.0 / 26.12.0）

| 件 | 方块 | `S`（格） | `C`（格） |
| :--- | :--- | :--- | :--- |
| 底座 | `gray_concrete` | 0.25 × 0.03125 × 0.25 | (0.5, 0.015625, 0.5) |
| 灯罩 | 17 号 `lime_concrete` / 18 号 `white_concrete`（`brightness` 全亮） | 0.1875 × **0.0625** × 0.1875 | (0.5, 0.0625, 0.5) |

- 整灯 `0.25 × 0.09375 × 0.25`，绕 Y 轴对称，无需朝向；回收 **0.2 格**。
- 绿罩从 0.09375 压到 0.0625 高（用户要求"扁一点"）。

> 15–17 号三盏灯由 `tools/gen_extra_lamps.py` 统一生成，写在 `convert_now.mcfunction` 里
> `# ---- 扩展灯（15 翼排 / 16 障碍 / 17 直升机坪）----` 与 `# ---- 扩展灯结束 ----` 之间，
> 其余四个生成器的区域锚点都在它之前，**不会互相覆盖**（已验证任意顺序反复 `--write` 都是 no-op）。

### 4.8 案例：人行横道信号灯（19 号，26.17.0；26.17.1 相位修正；26.18.0 缩小）

墙面竖向双灯，上红下绿；几何常数（`K` / `C0` / `LENS_CZ`）与四朝向枢轴变换复用 `tools/proto_signal_block.py`，件表由 `tools/gen_pedestrian.py` 生成。

| 件 | 方块 | `C_p`（南向） | `S` | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `black_concrete` | (0.5, 0.5, 0.11375) | 0.375 × 0.6875 × 0.1875 | `airport_body` + `airport_src_*` |
| 红灯罩（上） | `red_concrete`（初始：Z 向 2 / X 向 15） | (0.5, 0.65625, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_pedestrian` + `airport_ped_lens` + `airport_ped_red` |
| 绿灯罩（下） | `lime_concrete`（初始：Z 向 15 / X 向 2） | (0.5, 0.34375, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_pedestrian` + `airport_ped_lens` + `airport_ped_green` |

- 四边距与中间灯罩间隙都是 **0.0625（1px）**；整灯包围盒 **0.375 × 0.6875 × 0.2925**，贴墙 0.02。
- 四朝向：Facing 2/3 → `airport_ped_axis_z`（Z 向），Facing 4/5 → `airport_ped_axis_x`（X 向）；件绕 `(0.5,0.5)` 转 90° 整数倍，`T = C_lamp(d) + R·(C_p − C_lamp(南) − S/2)`。
- 交互箱：**0.395 × 0.7075**，y 取**箱底 0.14625**（实体 bbox 以位置为底面中心）、水平中心在灯体深度（`z≈0.166` 贴墙侧），带 `airport_ped_interact`；`convert_now` 的普通 0.5 高全局小箱跳过 `airport_kind_pedestrian`，避免两个箱叠加。
- 回收走普通灯路径：3 件都在方块角，0.2 格；纸按 `airport_light_pedestrian` 返还，框按 `airport_body` + `airport_src_*` 返还。

**与机动车灯同相（26.17.1 修正；26.17.0 反相是错的）——`signal_clock` + `pedestrian_signal_cycle`**

- `signal_clock.mcfunction` 每 5 tick 把 `#vs` 0..79 推一格（20s）；机动车/行人两个循环都**只读** `#vs`，不各自自增。
- Facing 2/3（Z 向行人）：绿 `0..27`（7s）→ 绿闪 `28..39`（3s）→ 红 `40..79`。
- Facing 4/5（X 向行人）：红 `0..39` → 绿 `40..67`（7s）→ 绿闪 `68..79`（3s）。
- **同相的理由**：行人面对的方向 = 行人走的方向，横穿的是**垂直方向道路**；同一面墙上机动车绿/黄时，垂直道路是红的，行人可以绿，人车不冲突。
- 绿闪：每 2 格（0.5s）翻转，共 3 闪；亮 15 / 灭 2。
- 性能：`tick` 预过滤 `airport_ped_lens`；有灯时每 5 tick 全灭 + 当前相位点亮。

### 4.9 案例：黄闪警示灯（20 号，26.19.0 新增）

墙面单灯头（黄），几何常数（`K` / `C0` / `H` / `LENS_CZ`）与四朝向枢轴变换复用 `tools/proto_signal_block.py`，件表由 `tools/gen_warning.py` 生成。

| 件 | 方块 | `C_p`（南向） | `S` | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `black_concrete` | (0.5, 0.5, 0.11375) | 0.375 × 0.375 × 0.1875 | `airport_body` + `airport_warn_housing` + `airport_src_*` |
| 黄灯罩 | `yellow_concrete`（初始 15） | (0.5, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_warning` + `airport_warn_lens` |

- 四边距都是 **0.0625（1px）**；整灯包围盒 **0.375 × 0.375 × 0.2925**，贴墙 0.02。
- 四朝向：件绕 `(0.5,0.5)` 转 90° 整数倍，`T = C_lamp(d) + R·(C_p − C_lamp(南) − S/2)`；没有轴向标签（闪烁全局同相，不分轴）。
- 交互箱：**0.395 × 0.395**，y 取**箱底 0.3025**（实体 bbox 以位置为底面中心）、水平中心在灯体深度（`z≈0.166` 贴墙侧），带 `airport_warn_interact`；`convert_now` 的普通 0.5 高全局小箱跳过 `airport_kind_warning`，避免两个箱叠加。
- 回收走普通灯路径：2 件都在方块角，0.2 格；纸按 `airport_light_warning` 返还，框按 `airport_body` + `airport_src_*` 返还。

**1 Hz 常闪——`warning_blink`**

- `tick` 每 5 tick 预过滤 `airport_warn_lens` 后调用；`#wb` 在 `airport.warn` 里 0..3 循环。
- 2 拍亮（0.5s）→ 2 拍灭（0.5s）→ **1s 一周期**；亮 = `brightness 15`，灭 = `2`（保留黄色，只压暗，不换方块）。
- 所有黄闪灯共用一套计数器，因此**全场同相**；要各灯错相得按实体记相位，暂不做。

### 4.10 案例：A型区段信号机（21 号，26.20.0）

墙面竖向双灯（上红下绿），几何与四朝向完全复用 19 号行人灯（`tools/gen_block_signal.py` 的件表 + `proto_signal_block` 的常数）。

| 件 | 方块 | `C_p`（南向） | `S` | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `netherite_block` | (0.5, 0.5, 0.11375) | 0.375 × 0.6875 × 0.1875 | `airport_body` + `airport_block_house` + `airport_block_dir_*` + `airport_src_*` |
| 红灯罩（上） | `red_concrete`（初始 15） | (0.5, 0.65625, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_block_signal` + `airport_block_lens` + `airport_block_red` |
| 绿灯罩（下） | `lime_concrete`（初始 2） | (0.5, 0.34375, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_block_green` |

- 包围盒 **0.375 × 0.6875 × 0.2925**，贴墙 0.02，四边距/间隙 0.0625。
- 外壳是**每盏灯唯一的控制器**：带 `airport_block_dir_n/s/w/e`（Facing 2/3/4/5），`block_signal_update` 用 `as @e[tag=airport_block_house] at @s` 逐盏进 `block_signal_state`。
- 交互箱 **0.395×0.7075**（`airport_block_interact`，y 取箱底 0.14625、水平中心在灯体深度），普通 0.5 高小箱跳过 `airport_kind_block`。

**占用检测（自动闭塞）**

- 灯面朝来车；保护区段在**灯背面**，按朝向先用 `positioned` 挪到盒子的最小角，再给 `dx/dy/dz` 尺寸：
  - Facing 2（+Z）：`positioned ~-1 ~-2 ~` + `dx=2,dy=4,dz=48`
  - Facing 3（-Z）：`positioned ~-1 ~-2 ~-48` + 同尺寸
  - Facing 4（+X）：`positioned ~ ~-2 ~-1` + `dx=48,dy=4,dz=2`
  - Facing 5（-X）：`positioned ~-48 ~-2 ~-1` + 同尺寸
- 实体类型在 `data/airport/tags/entity_type/trains.json`（原版各种矿车）。
- **本版本 `dx/dy/dz` 是盒子尺寸（单个 double），不是区间**：写 `dx=-1..1` 会让整个函数加载失败（`Invalid double '-1..1'`）。横向要 ±1 就先 `positioned ~-1` 再 `dx=2`。
- 结果写 `#bs`（0 绿 / 1 红），再按 `distance=..0.4` 找同格灯罩改 `brightness`。

**探测铁轨优先（26.23.0）**

- 每盏灯先查周围一格（含斜下、正下方 2 格）有没有 `detector_rail`：有就把 `#rs` 记为 1（未过车）/ 2（有车），不再扫矿车；
- 有车（`powered=true`）→ 红；没车 → 绿；只有附近没有探测铁轨才回退上面的 48 格扫描；
- 单格探测铁轨是**点占用**：车压在铁轨上才红；车离开后按 **120 tick（6s）** 倒计时继续红（48 格 ÷ 8 格/s），归零才绿；倒计时期间再压轨会重新计时；
- 信号机与探测铁轨的摆放约定：探测铁轨紧贴信号机（工程上固定放在信号机左侧），过车才亮，不能是常亮（常亮会让信号机常红）。

### 4.11 案例：B型区段信号机（22 号，26.21.0）

墙面竖向三灯（上红 / 中黄 / 下绿），几何常数复用 `proto_signal_block`，件表在 `tools/gen_entry_signal.py`。

| 件 | 方块 | `C_p`（南向） | `S` | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `netherite_block` | (0.5, 0.5, 0.11375) | 0.375 × 1.0 × 0.1875 | `airport_body` + `airport_entry_house` + `airport_entry_dir_*` + `airport_src_*` |
| 红灯罩（上） | `red_concrete`（初始 15） | (0.5, 0.8125, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_entry` + `airport_entry_lens` + `airport_entry_red` |
| 黄灯罩（中） | `yellow_concrete`（初始 2） | (0.5, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_entry_yellow` |
| 绿灯罩（下） | `lime_concrete`（初始 2） | (0.5, 0.1875, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_entry_green` |

- 外壳正好 1 格高（y 0..1），灯罩中心 0.1875 / 0.5 / 0.8125，四边距/间隙 0.0625；包围盒 **0.375 × 1.0 × 0.2925**，贴墙 0.02。
- 状态 `#es`：0 绿 / 1 红 / 2 黄；`entry_signal_state` 先查本区段（0..48），本区段空才查预告区段（48..96），最后按状态只点亮一只灯罩（9 条 merge）。
- 检测盒与 21 号同宽同高（左右各 1 格、下 1 上 1），预告段盒子起点再往前 48 格：Facing 2 `positioned ~-1 ~-1 ~48`、3 `~-1 ~-1 ~-96`、4 `~48 ~-1 ~-1`、5 `~-96 ~-1 ~-1`。
- 交互箱 **0.395×0.875**（y 取箱底 0.0625、不撑满一格高，水平中心在灯体深度）；普通 0.5 高小箱跳过 `airport_kind_entry`。

**探测铁轨优先（26.23.0）**

- 与 21 号同一套探测逻辑，但倒计时两段：**前 3s 红（timer 61..120）、后 3s 黄（timer 1..60）、归零绿**（26.23.3）；周围一格内有 `detector_rail` → 读 `powered`，不再扫矿车；
- 倒计时记在灯的外壳实体的 `airport.block` 分数上（复用已有 objective，不新增）；
- 探测模式下**没有两段式扫描的预告黄**，改用倒计时后 3 秒的黄；无探测铁轨才回退本区段 0..48 红 / 预告段 48..96 黄。

### 4.12 案例：道口信号灯（24 号，26.24.0 新增）

墙面横向双红大板（灯面朝机动车），几何常数（`K` / `C0` / `H` / `LENS_CZ`）与四朝向枢轴变换复用 `tools/proto_signal_block.py`，件表由 `tools/gen_crossing.py` 生成。

| 件 | 方块 | `C_p`（南向） | `S` | 标签 |
| :--- | :--- | :--- | :--- | :--- |
| 外壳 | `netherite_block` | (0.5, 0.5, 0.11375) | 1.0 × 0.375 × 0.1875 | `airport_body` + `airport_cross_house` + `airport_cross_axis_*` + `airport_src_*` |
| 左灯罩 | `red_concrete`（初始 2） | (0.1875, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | `airport_lens` + `airport_light_crossing` + `airport_cross_lens` + `airport_cross_a` |
| 右灯罩 | `red_concrete`（初始 2） | (0.8125, 0.5, 0.255) | 0.25 × 0.25 × 0.115 | 同上 + `airport_cross_b` |

- 四边距 **0.0625**（与 13 号同一套板式），但左右**灯距 0.375**（大间隔，像真道口双红灯板）；整灯包围盒 **1.0 × 0.375 × 0.2925**，贴墙 0.02。
- 外壳是每盏灯唯一的控制器：带 `airport_cross_axis_x`（Facing 2/3，灯板长边沿 X）或 `airport_cross_axis_z`（Facing 4/5），`crossing_update` 用 `as @e[tag=airport_cross_house] at @s` 逐盏进 `crossing_state`。
- 交互箱 **0.5 × 0.395**（长边减半、只盖灯板中间一半），y 取箱底 0.3025、水平中心在灯体深度，带 `airport_cross_interact`；普通 0.5 高小箱跳过 `airport_kind_crossing`。

**左右距离检测（不用探测铁轨）**

- 灯面朝机动车 → 矿车沿**灯板长边**（左右）驶来，所以检测盒只沿长边拉长，前后只需覆盖轨道附近：
  - 长边沿 X（Facing 2/3）：`positioned ~-48 ~-2 ~-4` + `dx=96,dy=4,dz=8`（左右 ±48、前后 ±4、上下 ±2）；
  - 长边沿 Z（Facing 4/5）：`positioned ~-4 ~-2 ~-48` + `dx=8,dy=4,dz=96`。
- 结果写 `#cx`（0 待机 / 1 有车），再用 `scoreboard players operation` 同步到同格两枚灯罩（`distance=..0.4`），供闪烁函数只读灯罩分数。
- 待机时两灯都是 `brightness 2`；有车时才交替点亮，所以"灭灯"只是压暗，不换方块（与 21/22 的暗灯同一套观感）。

**交替闪 + 警铃——`crossing_blink` / `crossing_state`**

- `tick` 每 5 tick 先 `crossing_update` 再 `crossing_blink`；`#cb` 在 `airport.warn` 里 0..3 循环；
- 每 5 tick 先把所有道口灯罩压到 2，再把"该亮的那一侧"（有车 且 `#cb` 落在 0..1 / 2..3）点亮到 15 → **每侧亮 0.5s、左右交替、1s 一周期**；
- 3 条 merge 与灯数无关（`as @e[tag=...]` 一次选中全部）；待机或相位不对的灯罩分数不满足条件，保持暗；
- 警铃：`crossing_state` 在"有车 且 `#cb=0`"时 `playsound block.note_block.chime`（pitch 0.5，半径 16，每秒 2 次：`#cb` 的 0 / 2 两拍，与灯交替同拍）；先用 `if entity @a[distance=..16]` 挡一层，避免空服报 `No player was found`。

### 4.13 案例：25 号光束灯（原探照灯，26.25.0 新增；26.35.0 三尺寸；26.36.0 大灯移动头；26.37.0 大灯 13 档俯仰）

**件表**（南向规范布局，枢轴 `P = (0.5, 0.45, 0.5)`）：

| 件 | 方块 | 尺寸 S | 件心 C | 随灯头转 |
| :--- | :--- | :--- | :--- | :--- |
| 底座 | `gray_concrete` | (0.5, 0.0625, 0.5) | (0.5, 0.03125, 0.5) | 否 |
| 立柱 | `black_concrete` | (0.1875, 0.25, 0.1875) | (0.5, 0.1875, 0.5) | 否 |
| 灯箱 | `iron_block` | (0.375, 0.375, 0.5) | P | 是 |
| 后盖 | `iron_block` | (0.25, 0.25, 0.0625) | (0.5, 0.45, 0.78125) | 是 |
| 灯罩 | `yellow_concrete` | (0.3125, 0.3125, 0.0625) | (0.5, 0.45, 0.21875) | 是 |

**尺寸变体（26.35.0 D69；大灯 26.36.0 D70）**：`光束灯` 1.0×、`小光束灯` 0.5× 仍用上面的 5 件旧模型
按整体缩放 k 生成。缩放锚点为水平中心 `(0.5, 0.5)`、地面 `y=0`：件尺寸和件心坐标同时乘 k
（件心 x/z 以 0.5 为中心缩放、y 以 0 为原点），枢轴 `P'=(0.5, 0.45k, 0.5)`；吊装仍由地面姿态
绕灯的水平朝向轴转 180°。底座箱同步缩放为 `0.5k × 0.25k`：地面箱底 y=0、吊装箱底 y=1−0.25k；
小/大灯有独立 kind 与 `airport_search_size_small` / `airport_search_size_large` 标签，姿态落变换按尺寸
分派到 `search_apply_pose_{small,large}_{floor,ceiling}`。

**大光束灯移动头（26.36.0，D70；26.38.0 D73 起 17 件分层配色）**：大灯不再是旧模型 1.3×，而是 17 件移动头模型
（底座箱仍 0.65×0.325，沿用 `airport_search_size_large` 与 `search_apply_pose_large_*`）。南向规范布局（yaw 0，灯面朝 −Z）：

| 件 | 方块 | 尺寸 S | 件心 C | 旋转组 |
| :--- | :--- | :--- | :--- | :--- |
| 底座 | `gray_concrete` | (0.75, 0.115, 0.5) | (0.5, 0.0575, 0.5) | mount |
| 底座顶缘 | `light_gray_concrete` | (0.77, 0.01, 0.52) | (0.5, 0.12, 0.5) | mount |
| 左右提手 | `iron_block` | (0.0625, 0.0625, 0.25) | (0.09375 / 0.90625, 0.0625, 0.5) | mount |
| U 型支架横梁 | `iron_block` | (0.566, 0.085, 0.5) | (0.5, 0.1675, 0.5) | pan |
| 支架左/右臂 | `iron_block` | (0.03, 0.49, 0.5) | (0.232 / 0.768, 0.455, 0.5) | pan |
| 转轴盖左/右 | `gray_concrete` | (0.04, 0.16, 0.20) | (0.217 / 0.783, 0.57, 0.5) | pan |
| 灯箱体 | `black_concrete` | (0.5, 0.50, 0.54) | (0.5, 0.57, 0.56) | head |
| 灯箱后盖 | `light_gray_concrete` | (0.46, 0.36, 0.02) | (0.5, 0.57, 0.84) | head |
| 前框上/下条 | `gray_concrete` | (0.5, 0.046875, 0.14) | (0.5, 0.7965625 / 0.3434375, 0.22) | head |
| 前框左/右条 | `gray_concrete` | (0.046875, 0.40625, 0.14) | (0.2734375 / 0.7265625, 0.57, 0.22) | head |
| 灯罩白衬板 | `white_concrete` | (0.40625, 0.40625, 0.01) | (0.5, 0.57, 0.286) | head |
| 灯罩 | `white_stained_glass` | (0.40625, 0.40625, 0.08125) | (0.5, 0.57, 0.240625) | head |

枢轴 `P = (0.5, 0.57, 0.5)`（支架两臂中间）；旋转组：

- `fixed`：旧模型底座/立柱，只受安装方式影响（吊装 y 镜像），不随水平/俯仰转；
- `mount`：大灯底座/提手，地面不转；吊装随整个安装绕朝向轴翻 180°（不是正方形，不能只镜像件心）；
- `pan`：U 型支架（横梁 + 两臂 + 转轴盖），只随水平档 `qy(φ)` 转，不随俯仰转；
- `head`：灯箱体/后盖/前框四条/灯罩与白衬板，先绕 X 俯仰、再水平转，四元数同旧公式；枢轴不变。

大灯支架两臂内侧面在 x=0.247 / 0.753，距灯箱两侧（x=0.25 / 0.75）仅 0.003 格；臂厚 0.03。
支架臂顶 y=0.70，低于灯箱顶 y=0.82（灯箱高出灯弓 0.12 格）；灯箱与前后框同高（0.50），
俯仰时不再有一侧突出；后盖改为浅灰 `rear_panel`（0.02 厚，z 0.83..0.85），灯箱顶面仍为黑色（不贴浅灰顶盖）。
灯罩在前框内缩进 0.05 格（灯罩前沿 z=0.20、前框前沿 z=0.15），白染色玻璃灯罩四角不再压黑块。
灯箱体 y 0.32..0.82、z 0.29..0.83（加后盖到 z=0.85）；前框前沿 z=0.15、灯箱后缘 z=0.85，分别比灯弓前沿 z=0.25
和后缘 z=0.75 各前/后突出 0.10 格（前后对称）。
俯仰 0 时灯箱下缘 y=0.32 与支架横梁顶 y=0.21 的间隙为 0.11；为让加长后的灯箱在 ±90° 转动时
不碰横梁，灯箱整体抬高 0.02（枢轴 y 0.55→0.57），横梁顶从 0.15625 抬到 0.21。灯箱盖住锥面顶点。

大灯俯仰 **13 档**（26.37.0，D71）：`−90/−75/−60/−45/−30/−15/0/+15/+30/+45/+60/+75/+90°`（每 15°）；
旧/小灯仍 7 档 `−45°..+45°`（每 15°）。
**角度标签仍按角度命名**，两种模型共享 `airport_ptilt_m45/m30/m15/0/p15/p30/p45`；
大灯新增 `airport_ptilt_m75/p75`（并继续使用 `m90/m60/p60/p90`）。
旧动作号 `airport.ui 10..16` 仍只给 7 档（大灯映射到旧角度 `−90/−60/−30/0/+30/+60/+90°`，兼容旧客户端）；
大灯新 13 档用 **`airport.ui 17..29`**。`search_apply_pose_large_*` 里的支架只按朝向写一次、灯头按 16×13 写。
`--check` 的包围盒：
大灯地面最大高度约 0.9981 格、最大尺寸约 0.966×0.998×0.966 格，全部姿态在 0..1 格内。

**朝向**：两段旋转合成，先俯仰 `Rx(θ_p)`、再水平 `Ry(φ)`（θ_p 取该尺寸俯仰档角度）：

```text
φ(i) = 180° − i·22.5°      i = 0..15（0 = 南；玩家 yaw 15 档对齐）
q     = qy(φ) ⊗ qx(θ_p)    （Hamilton 积，向量先过 qx）
C'    = P + R·(C − P)      R = q 的旋转矩阵
T     = C' − R·(S/2)       世界盒心 = T + R·S·v
```

不转的件（旧模型底座/立柱）直接 `T = C − S/2`、`left_rotation = [0,0,0,1]`；
大灯底座/提手除吊装翻转外同理。

**yaw 分档**（`convert_search.mcfunction`，生成器按桶写死）：每桶中心 `c = i·22.5°` 先归一到 `(−180, 180]`，
区间取 `[c−11.25, c+11.25−0.01]`；跨 ±180 的桶（i=8）拆成 `[168.75, 180]` 与 `[−180, −168.76]` 两段。
右端减 0.01 是为了避免边界处同时命中两个 `airport_dir_*`（会召唤两套几何）。

**光束**：粒子起点和方向由同一 `q` 算出（本脚本写死进 `search_beam_one.mcfunction`）：

```text
start = P + R·(0, 0, −0.3125)   // 旧 1.0× 灯罩前表面中心（小灯 0.5× = −0.15625）
dir   = R·(0, 0, −1)            // 灯面法线（含 15° 仰角）
p(k)  = start + dir·(1.4·k)     k = 1..8
```

大灯移动头的灯罩前表面相对枢轴为 `(0, 0, −0.30)`，由客户端按灯罩 `left_rotation` 的局部 −Z
渲染锥面（客户端大灯顶点在灯罩中心后方 `0.32×1.3 = 0.416`，顶点落在灯箱体内 z≈0.657）；
`search_beam_one.mcfunction` 只保留旧 1.0× 历史兜底。

**校验**：`python tools/gen_searchlight.py --check` 会打印三个尺寸变体在 16 个朝向的包围盒、灯面单位向量、
光束起点与点击箱尺寸，并断言地面贴地、吊装贴天花板、全部在 0..1 格内（两种模型的俯仰档分别检查）。

**吊装（天花板框 `Facing 0`，26.27.0）**：同一套件表与姿态，整体绕“灯的水平朝向轴”转 180°：

```text
G(i)   = 180° 绕轴 d(i) 的四元数（d = q(i, 俯仰0)·(0,0,−1)，w = 0）
p̄      = 补俯仰档（首尾互补：旧/小 7 档 6−p；大灯 13 档 12−p）
C_ceil = CENTER + G·(C_floor(i, p̄) − CENTER)      CENTER = (0.5, 0.5, 0.5)
q_ceil = G ⊗ q_floor(i, p̄)
T_ceil = C_ceil − R_ceil·(S/2)
```

- 底座翻到格顶（y≈1，贴天花板）、灯头朝下；朝向 d 不变，左右镜像对左右对称的灯体不可见；
- 取**补俯仰档**后，同一个 `airport_ptilt_*` 标签在地面/吊装指向同一个世界俯仰角（客户端面板读几何算角度）；
- 吊装默认**持平**（上仰会立刻顶到天花板、被光柱遮挡裁掉）；交互箱贴天花板，箱底 `y = 0.75`，尺寸仍 0.5×0.25；
- `--check` 对吊装额外断言：`y_max = 1`（贴顶）、`y ∈ [0,1]`、灯面方向与标签角度一致、光束起点在格内。

**交互与原地转向（v2）**

- 两个 `interaction`：底座箱 `~0.5 ~ ~0.5`（0.5 × 0.25，开关）、灯头箱 `~0.5 ~0.25 ~0.5`（0.5 × 0.5，转向）；
  命中盒都以位置为底面中心（D39）。潜行 + 右键任一箱 = 回收。
- 转向 `search_rotate_at` 必须**分三步**：① 按当前 `airport_dir_i` 给三个转动件打 `airport_target_d{i+1}`；
  ② 按 target 逐档 `data merge` 三件的 `transformation`；③ 先删全部 `airport_dir_*`、再按 target 落新档、最后清 target。
  如果按“删旧档→加新档”边判断边改，后面的分支会立刻命中新标签，16 个分支级联转一圈、看起来“没转”。
  26.26.0 起第 ② 步统一交给 `search_apply_pose`（见下）。
- 开关用 `airport_search_off` 标签（无标签 = 开），灯罩 `brightness` 15/2，光束函数按 `tag=!airport_search_off` 过滤。

**俯仰档位（旧/小 7 档 26.26.0 D47；大灯 13 档 26.37.0 D71）**

- 姿态 = **旧/小 16×7=112 套；大灯 16×13=208 套**：`q = qy(180° − i·22.5°) ⊗ qx(pitch)`，
  旧/小俯仰 `+45° / +30° / +15° / 0° / −15° / −30° / −45°`；大灯为 `±15/30/45/60/75/90°` 13 档
  （**按角度命名的标签**，加档位不用重排）。
  放置默认**上仰 15°**（`airport_ptilt_p15`）；灯罩标签同时带 `airport_dir_*` 与 `airport_ptilt_*`。
- **只剩 1 个 `interaction`**（26.26.0 面板改版后，D48）：**底座**（0.5 × 0.25，`airport_search_power`），
  普通右键 = 开关（非模组玩家）/ 开面板（装了客户端的玩家），潜行 + 右键 = 回收。
  灯头转向箱、后盖俯仰箱**已删除**（相机由客户端面板的按钮/滑条直接发给数据包）；
  26.26.0 之前摆的老灯仍有 3 个箱子，客户端照旧认三种尺寸，回收时一并删除。
- 落变换集中在 `search_apply_pose.mcfunction`（旧/小 112 分支、大灯 208 分支）：各件 `data merge` + 换 dir/tilt 标签。
  `search_rotate_at` / `search_pitch_at` 只写 target 映射，**不要各写一份 80 套变换**。
- 直接设档：旧/小 7 档用 `search_set_tilt_{0..6}_lens.mcfunction`（动作 10..16，大灯在此通道仍映射旧 7 角度）；
  大灯 13 档用 `search_set_tilt_large_{0..12}_lens.mcfunction`（动作 17..29）。两者都是：迁移标签 → 记 target_p
  → 复制当前 dir 到 target_d → `search_apply_pose`。
- 回收：`search_pickup_at`（在灯罩/方块角执行）先 `search_migrate_pitch` 迁标签，再删底座箱（固定 0.5,0,0.5）、
  老灯的灯头箱（0.5,0.25,0.5），以及**按当前姿态精确删**后盖俯仰箱（80 套偏移，半径 0.05）。
  **禁止用大半径**：相邻灯的俯仰箱最近只隔 ~0.5 格，1.1 半径会连带删掉邻居的箱（2026-12-10 修）。
- 维护：早期 bug 留下的"有灯罩没箱子"鬼灯，OP 跑一次 `/function airport:search_repair` 会给所有缺底座箱的灯补回箱子。
- 老灯迁移：26.26.0 之前的 3 档标签 `airport_pitch_0/1/2`（上仰15/持平/下压15）由
  `search_migrate_pitch` 映射到 `airport_tilt_3/2/1` 并删除旧标签；26.25.0 摆的老灯完全没有标签，按上仰 15°（`airport_tilt_3`）补。
  老灯**没有俯仰箱**，要回收重放才有（转向照常可用）。

**客户端光束（v3 / D45+D46，`client/`）**

数据包只提供灯罩实体（`yellow_concrete` + `scale = (0.3125, 0.3125, 0.0625) × {1.0, 0.5, 1.3}` + `brightness`），
光束完全由客户端模组画：`SearchlightCone` 从灯罩 `transformation` 取起点（`translation + R·(S/2)`）与方向
（局部 −Z，**已含俯仰**），从灯口内 `−0.5 × 模型缩放` 格（旧 0.5 / 小 0.25 / 大 0.65）向射程处张开 3 层锥面
（半径 1.00/0.88/0.74，灯口 alpha 0.10/0.11/0.12，圆周 0）。
所以 26.26.0 加俯仰**客户端零改动**，光束自动低头。

- 渲染：**自建无雾 `position_color` 管线**（自带 shader + `MATRICES_PROJECTION` + `POSITION_COLOR` + QUADS +
  `TRANSLUCENT`），纯白无光照，比 `entityTranslucent` 不发灰；
- **26.2 是 reverse-Z**：`DepthStencilState.DEFAULT` = `GREATER_THAN_OR_EQUAL`，光束的深度比较也必须用
  `GREATER_THAN_OR_EQUAL`（不写深度），用成 `LESS_THAN_OR_EQUAL` 会整条被深度测试丢掉；
- 管线必须在客户端 init **登记**进 `RenderPipelines`（`@Invoker("register")`），否则 `ShaderManager` 不编译 program；
- `DisplayCullingMixin` 把灯罩剔除盒扩成"整条光束 + 4.5 格余量"（世界坐标），灯在身后时光束不会消失。

### 4.14 案例：26 号激光灯（26.43.0 外观定稿，D77；独立 10 件移动头）

**模型**：激光灯不再复用大灯的 17 件，而是有自己的 `LASER_PIECES`（10 件），枢轴
`P=(0.5,0.38,0.5)`、13 档俯仰；南向规范布局（yaw 0，灯面朝 −Z）：

| 件 | 方块 | 尺寸 S | 规范件心 C | 角色 / 备注 |
| :--- | :--- | :--- | :--- | :--- |
| base | `black_concrete` | (0.75, 0.0625, 0.5) | (0.5, 0.03125, 0.5) | mount；**单块黑色底板**，无顶缘/提手 |
| yoke | `gray_concrete` | (0.566, 0.04, 0.42) | (0.5, 0.0825, 0.5) | pan；**矮横梁** |
| arm_l / arm_r | `gray_concrete` | (0.016, 0.38, 0.42) | (0.238/0.762, 0.2925, 0.5) | pan；**短细灯弓臂** |
| axle_l / axle_r | `gray_concrete` | (0.016, 0.08, 0.12) | (0.220/0.780, 0.38, 0.5) | pan；转轴盖 |
| body | `black_concrete` | (0.46, 0.22, 0.38) | (0.5, 0.38, 0.55) | head；**扁长方体灯箱** |
| rear_panel | `light_gray_concrete` | (0.40, 0.16, 0.02) | (0.5, 0.38, 0.75) | head；浅灰后盖 |
| front_plate | `gray_concrete` | (0.20, 0.18, 0.02) | (0.5, 0.38, 0.35) | head；**小前板** |
| lens | `quartz_block` | (0.125, 0.125, 0.0625) | (0.5, 0.38, 0.33) | head / lens；**小石英灯孔**，带 `airport_light_laser` |

相比 26.41.0：底座简化为黑色单底板、无顶缘/提手；枢轴 0.57→0.38；灯弓/两臂材质 `iron_block`→`gray_concrete`；
去掉前框四件与白衬板；
灯箱高度 0.50→0.22、深度 0.54→0.38；灯弓横梁 0.05→0.04 高、臂高 0.55→0.38、臂厚 0.018→0.016。
头件/支架仍按 §4.13 的同一套旋转公式 `qy(φ)⊗qx(θ)` 与
`C' = CENTER + R·(C−CENTER)`，`--check` 验证所有 16×13×2 姿态都在 0..1 格内
（激光地面最大 0.750×0.652×0.697、最高 0.6518；吊装最大 0.884×0.652×0.884，交互箱底部 y=0 / 0.675）。

**标签与姿态分派**：`gen_searchlight.py` 现在 4 个纸名变体；激光灯转换打
`airport_kind_search_laser(_ceiling)` + `airport_search_size_large` + `airport_laser`，所有零件带
`airport_laser`。姿态由独立的 `search_apply_pose_laser_{floor,ceiling}` 落；`search_apply_pose` 先按
`airport_laser` 分派，再走小/大/旧。面板、0.65×0.325 箱、回收、红石、共享总线与复制器仍按
`airport_search_size_large` 与大灯共用。大灯区域恢复为普通 17 件，不再按 `airport_laser` 切灯罩。

**交互箱**：大光束灯同款 `0.65×0.325`（地面箱底 y=0、吊装箱底 y=0.675）；普通右键 = 开关/面板，
潜行 + 右键 → `search_pickup` → 普通灯回收；`take_lamp_corner` 的激光灯行按 `airport_light_laser`
返还 `激光灯` 纸，大灯行用 `tag=!airport_light_laser` 排除。墙面框不转换、不吞纸。

**客户端光束**：`SearchlightCone.extract` 识别 `quartz_block` + scale `(0.125,0.125,0.0625)`
（`laser=true`；`modelScale` 固定 `1.3` 供面板/复制器 13 档），方向取灯罩 `left_rotation` 的局部 −Z。
激光灯不走锥面：`emitLaser` 用 4 个侧面组成**横截面 0.0625×0.0625 格（1 个 Minecraft 像素）的细方柱**，
从灯罩前表面沿方向延伸到共享射程；**无张角**、宽度不随距离变化（平行光）；颜色白色 `0xFFFFFF`，
alpha `0.85×亮度`。遮挡/玻璃交界面/染色读 `BeamOcclusion` 的激光分支——只沿轴打 **1 条射线**
（`castRay` 零径向、零张角），扇区数组都填同一条结果，供 `emitLaser` 取 `sectors[0]`。
`effectiveConfig` 对激光灯返回共享总线里的射程/亮度 + 固定角 0°。

**面板**：激光灯与光束灯共用 `SearchlightPanelScreen`，标题「激光灯控制」，但**隐藏张角行**：
480×156、6 行（电源 / 转向 / 俯仰 / 射程 / 亮度 / 完成）；俯仰 13 档仍发 `airport.ui 17..29`。
`SearchlightUi.panelTitle` 通过同格石英灯罩识别激光灯；`hasSearchlightLampInBlock` 对激光灯返回 true，
所以它的 0.65×0.325 箱也能正常开面板。

## 5. 载体方块与档位

- 载体必须是**世界内不可见**且**不自发光**的原版方块；自发光会被算进展示实体亮度，导致底座发亮。
- 当前载体的分配表见 `REQUIREMENTS.md` §6：26.8.0 起**没有任何档位在用**（`light` 0–15、`barrier`、`structure_void` / `void_air` / `cave_air` 全部空闲）。
- 新增档位 = 换一个不可见方块或覆盖其 blockstate；必须同时更新 `REQUIREMENTS.md` §6 与 `AGENTS.md` 铁律三。
- 灯罩统一 `brightness:{block:15,sky:15}` 强制全亮；灯体不设 `brightness`（跟随环境光）。

---

## 6. 亮度与自发光

| 方式 | 作用范围 | 用途 |
| :--- | :--- | :--- |
| `brightness:{block:15,sky:15}`（实体 NBT） | **整个展示实体** | 灯罩（本来就是全亮） |
| `light[level]` 方块状态 | 只影响载体方块自身光照 | 仅当模型索引，不靠它照明 |
| 模型元素 `"light_emission": 0..15` | **该元素的 quad** | 信号灯红灯罩（外壳仍跟随环境光） |

`light_emission` 在 `ItemFeatureRenderer.putBakedQuad` 里通过 `getLightCoordsWithEmission` 生效，物品模型也能用。

---

## 7. 回收坐标系

- 所有灯具实体都召唤在**方块角**（`align xyz`），模型靠 `translation` 推出去。
- 回收时 `align xyz` 回到方块角：
  - 普通灯：灯体/灯罩在角上，按 **0.2 格**删除；
  - 信号灯：4 个 `block_display` 都在角上，按 **0.1 格**、按标签 `airport_signal_v1` 删除；
  - 人行横道灯：3 个 `block_display` 都在角上，走**普通灯 0.2 格**路径（按 `airport_lamp` 删除，纸按 `airport_light_pedestrian` 返还）；
  - 黄闪警示灯：2 个 `block_display` 都在角上，走**普通灯 0.2 格**路径（纸按 `airport_light_warning` 返还）；
  - A型区段信号机：3 个 `block_display` 都在角上，走**普通灯 0.2 格**路径（纸按 `airport_light_block_signal` 返还）；
  - B型区段信号机：4 个 `block_display` 都在角上，走**普通灯 0.2 格**路径（纸按 `airport_light_entry` 返还）。
- 灯越宽越不能用大半径：信号灯 26.13.0 起正好 1.0 格，仍按 0.1 格删，避免误伤同格另一面墙的信号灯。
- 交互箱（`interaction`）与灯的对应关系：
  - 普通灯：格子中心 0.5×0.5（贴地，y 0~0.5；用户确认不动）；
  - 信号灯：**0.5×0.395**（长边减半），y 取箱底 0.3025、水平中心在灯体深度（`BODY_CZ`），带 `airport_signal_interact` 标签；**来源框类型（普通/发光）记在交互箱上**，回收时分流（26.24.1 起框型判断半径放到 1.2，避免箱子挪位后漏判）；
  - 人行横道灯：**0.395×0.7075** 贴合箱（箱底 0.14625），带 `airport_ped_interact` 标签；普通 0.5 高小箱跳过 `airport_kind_pedestrian`，来源框类型记在灯体 `airport_src_*` 上；
  - 黄闪警示灯：**0.395×0.395** 贴合箱（箱底 0.3025），带 `airport_warn_interact` 标签；普通 0.5 高小箱跳过 `airport_kind_warning`，来源框类型记在灯体 `airport_src_*` 上；
  - A型区段信号机：**0.395×0.7075** 贴合箱（箱底 0.14625），带 `airport_block_interact` 标签；普通 0.5 高小箱跳过 `airport_kind_block`，来源框类型记在灯体 `airport_src_*` 上；
  - B型区段信号机：**0.395×0.875** 贴合箱（箱底 0.0625，不撑满一格高），带 `airport_entry_interact` 标签；普通 0.5 高小箱跳过 `airport_kind_entry`，来源框类型记在灯体 `airport_src_*` 上。

---

## 8. 校验方法

改完变换后，至少做两层校验：

1. **离线**：`python tools/check_transforms.py` 解析 `convert_now.mcfunction`，按 §2 的渲染链重算各朝向包围盒，确认：
   - 灯面法线 = 朝向；
   - 背面距墙面 ≈0.02 格；
   - 尺寸与模型一致（机动车信号灯 **1.0 × 0.375 × 0.2925**；人行横道灯由 `python tools/gen_pedestrian.py --check` 校验 **0.375 × 0.6875 × 0.2925** 与四边距 0.0625；黄闪灯由 `python tools/gen_warning.py --check` 校验 **0.375 × 0.375 × 0.2925**，A型区段信号机由 `python tools/gen_block_signal.py --check` 校验 **0.375 × 0.6875 × 0.2925**，B型区段信号机由 `python tools/gen_entry_signal.py --check` 校验 **0.375 × 1.0 × 0.2925**；`check_transforms.py` 另从 `convert_now` 文本独立重算黄闪灯 12 条 / A型区段信号机 16 条 / B型区段信号机 20 条 summon）。
   参考 `docs/evidence/2026-12-07-hybrid-signal-check.md` 的脚本输出。
2. **实机**：四面墙各放一盏 + 截图；回收一次（机动车 4 件 / 行人 3 件全消失）；相邻两格、同格普通灯各再测一次。

---

## 9. 常见坑

| 坑 | 现象 | 处理 |
| :--- | :--- | :--- |
| `summon` 的 `transformation` 少了字段 | 变换被重置成单位矩阵 | `translation` / `left_rotation` / `scale` / `right_rotation` **四个都要写**（`Transformation.CODEC` 是全字段） |
| 把 `block_display` 的 `T` 套给 `item_display` | 差 0.5 格 | 按 §2.2 单独补偿 `−0.5` 与 `Ry180` |
| 多件各自绕自己中心旋转 | 东/西朝向拼不成形，各件原地打转 | 用枢轴式 `T = C_lamp + R·(C_p − C_lamp − S/2)`（`HYBRID-LAMP.md` §3.1.1） |
| 东/西旋转符号写反 | 灯背对玩家 | 西 = −90°Y，东 = +90°Y |
| 用大半径回收 | 相邻灯被删 | 对齐方块角，按 0.1~0.2 格 |
| `kill @s` 之后再 summon | 依赖已移除实体的选择器行为 | 所有 summon 放在 `kill` 之前 |
| 天花板框也转换 | 纸和框消失、原地空白 | `tick` 只扫 Facing 1/2/3/4/5 |
| JSON 带 BOM | 解析失败/模型不加载 | `tools/build.py` 会拒绝 BOM |
| zip 用反斜杠 | 资源包读不到 | 只用 `tools/build.py` 打包 |
