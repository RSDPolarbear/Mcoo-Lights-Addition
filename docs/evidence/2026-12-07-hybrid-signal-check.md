# 2026-12-07 混合信号灯（26.4.0）离线校验

> 类型：**离线**（数值/包围盒/打包），不是实机验证。实机部分见 `PLAN.md` T1 与 `2026-12-07-signal-acceptance.md`。
> 版本：26.4.0；目标 MC 26.2。
> 复现：
> ```text
> python tools/proto_signal_block.py --check
> python tools/check_transforms.py
> python tools/build.py
> ```

## 目的

26.4.0 把「公路-机动车灯红」从**单模型**（1 个 `item_display` + CMD 20）改成**混合方案**（`docs/HYBRID-LAMP.md`）：
3 个原版方块结构件（`block_display`）+ 1 个 CMD 30 灯罩（`item_display`）+ 1 个交互箱。

本证据验证三件事：

1. 数据包里 16 条信号灯 `summon` 的数值与公式一致（没有手调数）；
2. 用**解析出来的数据包文本**按渲染链公式重算，四个朝向都贴墙、朝外、尺寸正确；
3. 构建产物（zip）里确实是新代码，`pack_format`/版本/SHA-1 一致。

## 方法

| 环节 | 做法 |
| :--- | :--- |
| 公式 | `C_lamp(d) = (0.5,0.5,0.5) − d·k`，`k = 0.5 − 0.02 − 0.1875/2 = 0.38625`；结构件 `T = C_lamp + R·(C_p − C_lamp(南) − S/2)`，发光件再减 `R·(0.5,−0.5,0.5)`（`HYBRID-LAMP.md` §3.1.1） |
| 生成 | `python tools/proto_signal_block.py --write` 直接改写 `convert_now.mcfunction` 信号灯段 |
| 校验 | `python tools/check_transforms.py` 解析数据包文本，按上式**独立重算**包围盒（不复用生成器的 T） |

## 结果

### 1. 公式自检（`proto_signal_block.py --check`）

```text
# variant = hybrid   k = 0.38625
Facing 2 (北): x[-0.0500,1.0500] y[0.2750,0.7250] z[0.6775,0.9800] 距墙=0.0200 尺寸=1.100×0.450×0.302 灯面·朝向=1.000
Facing 3 (南): x[-0.0500,1.0500] y[0.2750,0.7250] z[0.0200,0.3225] 距墙=0.0200 尺寸=1.100×0.450×0.302 灯面·朝向=1.000
Facing 4 (西): x[0.6150,0.9800] y[0.2750,0.7250] z[-0.0500,1.0500] 距墙=0.0200 尺寸=0.365×0.450×1.100 灯面·朝向=1.000
Facing 5 (东): x[0.0200,0.3850] y[0.2750,0.7250] z[-0.0500,1.0500] 距墙=0.0200 尺寸=0.365×0.450×1.100 灯面·朝向=1.000
四朝向：距墙 / 高度 / 长边 / 朝向全部通过
```

### 2. 数据包文本校验（`check_transforms.py`）

```text
16 条 summon 与公式一致（外壳 1 + 灭灯罩 2 + 亮灯罩 1）× 4 朝向；CMD=30、亮灯罩 brightness 全亮
Facing 2 (北): span=1.100×0.450×0.302 距墙=0.0200 灯面·朝向=1.000
Facing 3 (南): span=1.100×0.450×0.302 距墙=0.0200 灯面·朝向=1.000
Facing 4 (西): span=0.365×0.450×1.100 距墙=0.0200 灯面·朝向=1.000
Facing 5 (东): span=0.365×0.450×1.100 距墙=0.0200 灯面·朝向=1.000
四朝向包围盒：贴墙 / 高度 / 长边 / 朝向全部通过
```

### 3. 构建（`build.py`）

```text
Mcoo-Lights-addition v26.4.0
  校验通过：JSON / pack.mcmeta / 函数引用
  Mcoo-Lights-addition-26.4.0-datapack.zip  (31 文件, 14346 字节)
  Mcoo-Lights-addition-26.4.0-resourcepack.zip  (49 文件, 43358 字节)
  resourcepack SHA-1: faea1ed652c7ebe63d777edc77b974234cef6d58
```

### 4. 产物内容核对（读 zip）

```text
signal summon lines: 16
housing: 4  lens_part: 4  CMD30: 4  CMD20: 0
take_signal lines: 11
```

即打包进去的确实是混合方案：4 个朝向 × (外壳 + 2 灭灯罩 + 1 亮灯罩)，旧的 CMD 20 整灯已不再生成。

## 结论

- **离线成立**：16 条数值由公式生成、包围盒四朝向一致（1.1 × 0.45 × 0.302，背面距墙 0.02，灯面朝外）。
- **回收逻辑改动点**（需实机确认）：来源框类型从「灯体标签」移到「交互箱标签」，`take_signal` 按 `airport_signal_v1` 一次删 4 件；结构件**故意不带** `airport_lamp`，避免 `take_lamp_corner` 误删（`HYBRID-LAMP.md` §5 第 3 条）。
- **仍需实机**：灯罩观感（CMD 30 的 `lens_red` 贴图）、4 件是否全部可见、回收返还的框类型、相邻与同格隔离、天花板框保护。
