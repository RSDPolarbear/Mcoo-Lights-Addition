# 2027-01-01 — 光影下打开模组 UI 闪黑帧（客户端 27.1.6，已发布 `v27.1.6`）

> **Later correction (27.1.8):** the true root cause was `Minecraft.setScreenAndShow` forcing
> `renderFrame(false)` and skipping world extraction — not a faulty Iris blur pass. The
> `blurBackground()` workaround below suppressed the visible symptom only and was rolled back in
> 27.1.8; see `2027-01-01-ui-black-frame-setscreen.md` (MFS #1315 / Clair #1266 / HiOre #1336).

## 1. 现象

- 用户报告：开启 Iris 光影后，打开模组 UI 会闪黑帧。
- 主客户端日志关联：2027-01-01 16:52:07–16:52:26 光影开启期间，
  `SearchlightPanelScreen` 被反复打开/关闭（16:52:14–16:52:22 共 6 次）；同段只有
  HiOre 正常的 `screen host attached/detached` 日志，没有 GL / Mixin / 异常报错。
- 抓帧确认：黑帧出现时**面板内容正常，面板外的整片背景为纯黑一帧**，下一帧恢复光影世界。

## 2. 隔离复现环境

| 项 | 值 |
| :--- | :--- |
| 隔离 profile | `E:\Harness\_test_lights_iris`（由 `_test_lights` 复制；仅测试用） |
| 客户端 | 原始 27.1.5 `mcoo-lights-client-27.1.5+mc26.2.jar`（163891 字节，SHA-1 `3569ec4d…`）对照；修复 27.1.6（见 §5） |
| Iris / Sodium | Iris `1.11.2+mc26.2`、Sodium `0.9.1+mc26.2` |
| 光影包 | `ComplementaryReimagined_r5.10.zip`（Iris 日志 `Using shaderpack: ComplementaryReimagined_r5.10.zip`） |
| HiOre | `26.74.106+26.2`（主客户端同版本） |
| Fabric API | `0.160.0+26.2` |
| 测试服 | `E:\Minecraft\PCL\airport-test-server`，数据包 26.46.1，端口 25566 / RCON 25575 |
| 场景 | 大光束灯位于 `(3, 100, 0)`，交互箱 `(3.5, 100, 0.5)`；玩家 `BeamTest` 站位 `3.5 100 2.5`、朝向 `180 37`，右键交互箱打开单灯面板 |

抓帧方式：`mss` 抓取测试窗口客户区 `(510, 323, 1540, 911)`，约 30–40 fps；
每帧记录整窗平均亮度、亮度 `<12` 像素占比、面板中心区平均值、面板上方世界区平均值。
面板固定为 512×288 设计画布（窗口内约 1024×576 显示），面板中心区在所有状态下的
亮度都保持 `35.34`。

## 3. 复现结果（原始客户端 27.1.5）

| 轮次 | 抓帧数 | 开/关面板次数 | 暗帧 | 暗帧时刻与数值 | 相邻正常状态 |
| :--- | ---: | ---: | ---: | :--- | :--- |
| run6（原始 27.1.5） | 985 | 10 | **1** | 第 202 帧，t=5.0646 s：整窗平均 **26.54**、`<12` 占比 **0.5256**、面板中心 **35.34**、面板上方 **4.87** | 暗帧前一帧为世界：平均 169.89、面板上方 185.36；正常打开面板时面板上方约 109–112 |
| run2（原始 27.1.5） | 385 | 3 | **1** | 第 220 帧，t=6.1818 s：整窗平均 **27.53**、`<12` 占比 **0.5138**、面板中心 **35.34**、面板上方 **4.87** | 下一帧（第 221 帧）恢复正常打开状态：平均 82.77、面板中心 35.34、面板上方 111.33 |

合计原始客户端 13 次打开中复现 2 次暗帧，均为**单帧**、面板内容完好而背景整片变黑。
`run6` 抓到的暗帧画面：

![原始 27.1.5 暗帧中，单灯面板内容正常、面板外整片纯黑](2027-01-01-ui-black-frame-iris-control-dark.png)

## 4. 根因与修复

### 根因

- HiOre 的 `HiOreScreen.extractBackground`（26.74.100 / 26.74.106 源码一致）在
  `blurBackground()` 为真时，**每帧无条件调用** `extractor.blurBeforeThisStratum()`。
  L 面板与单灯面板两个屏幕原先继承默认的 `blurBackground() == true`。
- Minecraft 26.2 的 `GuiRenderer` 把 `blurBeforeThisStratum()` 记成
  `firstDrawIndexAfterBlur`：先画模糊前的 GUI（背景层），再在 main render target 上执行
  `GameRenderer.processBlurEffect()`，之后才画模糊后的 GUI。开着 Iris shaderpack 时，
  这条原版 GUI 模糊 pass 在打开面板的个别帧把模糊后的背景输出成纯黑；面板本身已提交，
  所以中心区亮度仍是 35.34，而面板外背景（含原本被模糊的世界）变为近黑色。
- 抓帧证据排除了面板内容、HD 字体或 HiOre SDF 管线：黑帧只影响模糊背景，面板中心区始终相同；
  不请求背景模糊后不再出现。

### 修复

- `client/src/main/java/dev/mcoo/lights/ui/ClientRenderPanelScreen.java`
- `client/src/main/java/dev/mcoo/lights/ui/SearchlightPanelScreen.java`

两个屏幕重写 `HiOreScreen#blurBackground()`：

```java
@Override
protected boolean blurBackground() {
    return !IrisCompat.shadersActive();
}
```

- 开光影（Iris 正在使用 shaderpack）：不调用 `blurBeforeThisStratum()`，背景保持清晰并由
  HiOre 的 `extractMenuBackground` 压暗，不再请求那条会偶发输出黑帧的模糊 pass。
- 没开光影 / 没装 Iris：`blurBackground()` 仍为真，保持原来的高斯模糊背景。
- 面板内容、布局、协议、光束渲染、数据包均未改；客户端版本升为 `27.1.6`。

## 5. 构建与验证

环境：JDK 25、Gradle 9.9.1、MC 26.2 / Fabric、HiOre 2.0 `26.74.106+26.2`（构建期 compileOnly 仍为
`26.74.100+26.2`）。

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
```

- 结果：`BUILD SUCCESSFUL`；`hioreValidateVue` 通过（2 files）；jar 内 `dev/hiore/`、`.vue`、
  `.cjs`、`node_modules` 匹配数 0。
- 产物：`client/build/libs/mcoo-lights-client-27.1.6+mc26.2.jar`
  - 164074 字节
  - SHA-1 `984b9ea56b54d8ff72439d580e85452f24aee042`
  - SHA-256 `d7b3a0a0f9ff34f2b5439d4ef92cefcf62b85cacd07b5bde2e696758e59ea51c`
- 数据包未改：`VERSION` 仍 `26.46.1`，dist SHA-1 仍 `d0aaea6059cc700a437de520ff160b8048d2df9d`。
- 主 PCL 未装 27.1.6（仍为按用户指示装入的 27.1.5）；修复已随纯客户端 Release `v27.1.6` 发布
  （Release id `506332085`，附件 `mcoo-lights-client-27.1.6+mc26.2.jar`），详见
  `docs/evidence/2027-01-01-release-27.1.6.md`。

实机（隔离 Iris profile + 测试服，光影开启）：

- 最终 27.1.6 jar 启动日志出现 `Mcoo Lights Client 已加载` 与
  `Using shaderpack: ComplementaryReimagined_r5.10.zip`，无 Mixin / 加载报错。
- run7（最终 27.1.6）：554 帧，4 次开/关，**0 暗帧**；最低整窗平均 73.57（正常打开面板），
  `<12` 占比 0.0054，面板中心 35.34、面板上方 112.6。
- run4（同一修复源码的先行构建，版本号尚未升）：877 帧，6 次开/关，**0 暗帧**；最低平均 85.0，
  `<12` 占比 0.0055，面板中心 35.34、面板上方 109.3。
- 修复构建合计 10 次打开、0 暗帧；对照原始构建 13 次打开 2 次暗帧。
- 修复后面板截图（背景清晰、被压暗，无黑帧）：

![修复 27.1.6 光影下打开单灯面板（背景清晰、无整片黑）](2027-01-01-ui-black-frame-iris-fixed.png)

抓帧采样与统计原始数据保留在会话目录 `E:\Harness\2027-01-01_光影UI黑帧\`
（`run2/trace.json`、`run4/trace.json`、`run6/trace.json`、`run7/trace.json` 等）。
测试客户端与测试服已停止；测试 profile 仅保留用于后续光影回归。
