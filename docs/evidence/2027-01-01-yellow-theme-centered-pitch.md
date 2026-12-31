# 2027-01-01 — 淡黄色主题与俯仰数值居中（客户端 27.1.3）

## 1. 用户反馈

用户 2027-01-01 附俯仰步进器截图（`−`、`+30°`、`+`，数值偏左）并要求：

- 数字参数在 `−` 与 `+` 中间居中；
- 整体 UI 界面主题色改为淡黄色；
- 底板颜色保持原样。

## 2. 实现

### 2.1 淡黄色主题

`client/src/main/java/dev/mcoo/lights/ui/LightsPanelTheme.java` 只替换强调色 / 选中态，深海军蓝表面与所有
卡片、底板、边框色值原样保留（`SURFACE_BASE #11151D`、`SURFACE_CARD #171C26`、
`SURFACE_RAISED_DEFAULT #1C222E` 等均不变）：

- `ACCENT_DEFAULT`：淡黄 `#FFE08A`（主按钮、开关、滑条、光标、焦点环）；
- `ACCENT_HOVER / PRESSED / HIGHLIGHT`：`#FFEDB0` / `#E6C76A` / `#FFF5CE`；
- `SECONDARY_*`：从深绿改为暖暗金 / 深琥珀选中态（`#3B321B` / `#4D4224` / `#2A2312`），
  选中导航文字用淡黄 `#FFE9A6`；
- `SLIDER_FILL`、`CARET`、`SELECTION`、`FOCUS_RING`、`TEXT_ON_LIGHT`、`TEXT_ON_ACCENT`
  同步到淡黄色系；`TEXT_ON_ACCENT` 改为深色 `#1A1507`，保证亮黄按钮对比度。

### 2.2 居中数值

- `SearchlightPanel.vue` 在 `−` / `+` 之间加入固定 60 设计像素槽位 `pitch-value-slot`，
  使用 `slot name="pitch-value"`；fallback label 仍保留以兼容无宿主场景。
- `SearchlightPanelScreen.LampSession` 在构造 `page` 后注册 Java slot：用
  `OreLabel(..., LabelOverflow.ELLIPSIS, SizeToken.MODAL_OK_W.value(), 1, TextAlign.CENTER)`
  创建只读居中数值标签；`setPitch` 改变档位时 `setText(pitchLabel(index))` 立即刷新。
- 尝试过的按钮方案已撤回：`OreButton.setText` 不会 `markDirty`，实机中服务端已收到 +30°
  而按钮文字仍停在 0°；最终使用可刷新的 `OreLabel` slot，居中与同步都稳定。

## 3. 构建与产物

- `hioreValidateVue: OK (2 files)`；`gradle build --no-daemon` 通过。
- 产物：`client/build/libs/mcoo-lights-client-27.1.3+mc26.2.jar`
  - 142659 字节
  - SHA-1 `9ebfe53c021c413c30cb3ff5391c89e8964f8ba5`
  - SHA-256 `31cb87c1627c12071d8794609e7cf6129b8f0ef2cff591f0fe3f23d1a4fb3a5e`
  - jar 内 `dev/hiore/`、`.vue`、`.cjs`、`node_modules` 均为 0。

## 4. 实机验证

- L 键渲染面板：背景与卡片仍为原深海军蓝，主按钮、开关、选中导航、滑块改为淡黄 / 暗金色系：

  ![淡黄主题渲染页](2027-01-01-yellow-render.png)

- 单灯面板 `+30°`：数字位于 `−` 与 `+` 中间，槽位左右对称：

  ![俯仰居中 +30°](2027-01-01-yellow-pitch-30.png)

- 点击 `+`：数值立即从 `+30°` 更新为 `+45°`，仍居中；10 tick 防抖后服务端日志出现
  `Triggered [airport.ui] (set value to 26)`，同格灯头 `Tags` 为 `airport_ptilt_p45`；玩家保持在线、
  未出现刷命令踢出。
- 进入/打开面板时读取当前几何（本次测试初始 +30°），居中标签随初始值正确显示；+45° 截图：

  ![俯仰居中 +45°](2027-01-01-yellow-pitch-45.png)

## 5. 清理与安装

- 测试灯（1500 区域大光束灯）与平台 / forceload 已清理；`BeamTest` 回出生点；测试服和隔离客户端停止；
  临时 fixture 脚本删除。
- 主 PCL 实例 `E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3\mods` 已删除旧 jar，
  仅保留 `[墨客小筑]mcoo-lights-client-27.1.3+mc26.2.jar`（142659 字节）；
  安装后 SHA-1 `9ebfe53c021c413c30cb3ff5391c89e8964f8ba5` 与构建产物一致。
- 隔离 `_test_lights` profile 同为 27.1.3；数据包仍为 26.46.0；未推送、未打 tag、未发 Release。
