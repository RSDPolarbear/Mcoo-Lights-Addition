# 2026-12-24 — 光束灯客户端规则重构（issue #1，客户端 26.12.31）

> 后续：本文件记录重构完成时的状态；2026-12-25 已作为纯客户端 Release **v26.12.31** 发布并装入 PCL。
> 发布记录见 `docs/evidence/2026-12-25-release-26.12.31.md`。

## 1. 需求与范围

- GitHub issue：[#1 让光束灯面板和参数复制器共用灯具规格与 /trigger 编码](https://github.com/RSDPolarbear/Mcoo-Lights-Addition/issues/1)。
- 目标：把面板和复制器各自维护的俯仰档位/动作号、张角+射程触发顺序收拢到同一处，避免扩档位或加灯型时改漏。
- **只改客户端**；数据包 `VERSION` 仍为 **26.46.0**，`ui_apply`、`search_set_tilt_*`、动作号、存档与共享总线协议均不变。
- 保持现有行为：
  - 旧 1.0× / 小 0.5×：7 档，`airport.ui` 10..16；
  - 大 1.3× / 26 号激光灯：13 档，`airport.ui` 17..29；
  - 激光灯仍无张角（面板隐藏张角行），复制器的张角字段仍按原样参与差异判断；
  - 面板防抖、复制器跳过同值字段、目标灯定位方式均不变。

## 2. 实现

### 2.1 共享规格

- 新增 `client/src/main/java/dev/mcoo/lights/client/SearchlightModel.java`
  - 型号 `LEGACY` / `SMALL` / `LARGE` / `LASER`；旧/小共用 `PitchScale.SEVEN`，大灯/激光灯共用
    `PitchScale.THIRTEEN`。
  - 每个档位是 `PitchStop(角度, airport.ui 动作号)` 配对，不再靠起始号 + 下标计算。
  - `fromLens(modelScale, laser)` 统一型号判定；`PitchScale.nearest(...)` 负责面板回读和复制器量化/夹取。
  - `hasCone` 描述是否有张角（只有激光灯为 false）。
- 新增 `client/src/main/java/dev/mcoo/lights/client/SearchlightCommands.java`
  - `tilt(model, degrees)`、`beam(angle, range)`（固定先 `airport.fov` 后 `airport.range`）、
    `brightness(percent)`；调用方只决定何时发、是否发。

### 2.2 面板

- `SearchlightPanelScreen` 删除本地俯仰数组、动作基址、步长/中点计算；按钮文字和选中档位读取
  `SearchlightModel`，发送走 `SearchlightCommands`。
- 先用底座箱尺寸选兜底型号，`readLampState()` 找到灯罩后用 `BeamState` 的型号覆盖；面板宽高与是否显示
  张角行改由型号规格派生，布局和动作号不变。
- 张角/射程改由 `SearchlightCommands.beam` 统一排序；亮度改由 `brightness` 生成。

### 2.3 复制器

- `SearchlightCopyTool` 删除 `TILT_*` / `ACTION_TILT_*` 常量和 `clampPitch` / `tiltIndexForPitch` /
  `tiltAction` 等换算函数。
- 粘贴时从目标灯 `BeamState` 选 `SearchlightModel`，用其档位表取最近档；差异判断和发送策略不变。
- 张角/射程与亮度命令改用共享生成函数；激光灯仍按大灯 13 档处理。

### 2.4 版本

- `client/VERSION`：`26.12.30` → **`26.12.31`**。
- 数据包版本不变；客户端仍独立版本、纯客户端、不新增依赖。

## 3. 验证

### 3.1 Gradle 构建

```text
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain

compileJava / processResources / jar / sourcesJar / assemble / build
BUILD SUCCESSFUL
```

```text
mcoo-lights-client-26.12.31+mc26.2.jar  (106052 字节)
SHA-1: 12150e6c17dcdf4a8383dbe02a391ebcba171fa8
```

### 3.2 命令与规格自检（独立 Java harness，使用生产类，不写回仓库）

- 用例数：**108**，全部通过（`PASS`）。
- 覆盖：
  - 7 档表：角度 −45..+45 / 15°，动作 10..16；13 档表：−90..+90 / 15°，动作 17..29；
  - `fromLens`：1.0×→LEGACY、0.5×→SMALL、1.3×→LARGE、激光灯→LASER；
  - 旧/小与大灯/激光灯的张角能力；
  - 关键命令：
    - 小灯 +15° → `trigger airport.ui set 14`；
    - 大灯 +15° → `trigger airport.ui set 24`；
    - 激光灯 +15° → `trigger airport.ui set 24`；
    - 旧/小 +90° → 夹到 +45° / 动作 16；
    - 大灯 −90° → 动作 17；大灯 0° → 动作 23；
  - 半档取整与旧实现一致（+7.5° 取较高档）；
  - `beam(30, 100)` = `[trigger airport.fov set 30, trigger airport.range set 100]`；
  - `brightness(40)` = `trigger airport.beamlight set 40`。

### 3.3 对照数据包（临时 Python 契约检查）

```text
model table: 7 stops 10..16, 13 stops 17..29
ui_apply: 10..16 -> ui_set_tilt_0..6; 17..29 -> search_set_tilt_large_0..12_lens
server functions exist; action 14 (small +15) / action 24 (large +15) both target +15 deg
PASS
```

- 检查了 `ui_apply.mcfunction` 中 10..16 / 17..29 的目标函数、对应函数文件是否存在，以及
  `search_set_tilt_4_lens.mcfunction` / `search_set_tilt_large_7_lens.mcfunction` 的 +15° 语义。

### 3.4 客户端启动（隔离 profile）

在 `E:\Harness\_test_lights` 隔离 profile 装入 `26.12.31`、Fabric API 0.160.0 与 HiOre 26.56.79 后启动：

```text
[main/INFO]: Loading Minecraft 26.2 with Fabric Loader 0.19.3
	- fabric-api 0.160.0+26.2
	- hiore 26.56.79+26.2
	- mcoo_lights 26.12.31+mc26.2
[Render thread/INFO]: Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板
```

- mcoo_lights 的 13 项 Mixin 正常应用，无 Mixin/加载报错；启动验证后结束了隔离进程。
- 日志中的 Realms/玩家属性 401 来自隔离 profile 的假登录令牌，与本模组无关。

### 3.5 数据包未变

```text
python tools/build.py
Mcoo-Lights-addition-26.46.0-datapack.zip  (158 文件, 270196 字节)
datapack SHA-1: 228ccdf48e0fcdfd5a1d33eb0f265ade3900aa55
```

数据包版本、文件数、字节数和 SHA-1 与改动前一致。

### 3.6 未重复的验证

- 本轮没有改动面板交互入口、复制器手势、发送时机、渲染或数据包行为，因此没有重跑完整鼠标面板点击/
  复制粘贴实机；命令表和跨型号量化由 §3.2/§3.3 的独立自检与数据包对照覆盖。
- 测试服保持停止，重构验证时主客户端已安装的 jar 未改动（后续随发布换成 26.12.31）。

## 4. 产物与状态

- 数据包：**26.46.0 不变**（未重新构建、未改数据包源码）。
- 客户端源码/构建：**26.12.31**（重构完成时本地构建；随后已发布 v26.12.31 并推送）。
- 相关文件：`client/VERSION`、`client/src/main/java/dev/mcoo/lights/client/SearchlightModel.java`、
  `client/src/main/java/dev/mcoo/lights/client/SearchlightCommands.java`、
  `client/src/main/java/dev/mcoo/lights/client/SearchlightCopyTool.java`、
  `client/src/main/java/dev/mcoo/lights/ui/SearchlightPanelScreen.java`。
