# 2027-01-01 — 单灯俯仰改步进器与防抖（客户端 27.1.2）

## 1. 现象与根因

- 用户反馈“俯仰角度显示不全”，并附截图：大光束灯的 13 档角度下拉在固定 512×288 面板中展开后，
  只能看到 `-90° … +60°`，底部 `+75°` / `+90°` 被面板边缘截断。
- HiOre 2.0 的 `OreDropdown` 弹层高度固定为 `items.size() * SLOT_STANDARD(18) + Border.THICK(2)`：
  13 档即 **236 设计像素**；下拉位于面板中部，弹层又无滚动，13 项在 288 高的画布里无法稳定完整显示。
- 另外原实现每次选档立即发一条 `/trigger airport.ui`，步进式连续点击会在短时间内发多条命令，
  实测触发测试服 `Kicked for spamming`。

## 2. 实现

- `client/src/main/vue/SearchlightPanel.vue`：俯仰由 `dropdown` 改为「`−` / 当前角度 / `+`」步进器；
  不再展开超长弹层，任意档位的当前值始终完整显示在卡片内。按钮 id 为 `lamp-pitch-down` / `lamp-pitch-up`。
- `SearchlightPanelScreen.LampSession` 新增 Host 接口：
  - `stepPitch(index, direction)`：按 `SearchlightModel` 的实际档位表夹取（旧/小 7 档、大灯/激光 13 档）；
  - `pitchLabel(index)`：返回当前档位的 `±xx°` 文本。
- 俯仰命令加入与光束/亮度相同的 **10 tick 防抖**（`tiltDirty` / `tiltStableTicks`，复用
  `BEAM_DEBOUNCE_TICKS=10`）：连续点击只发送最终角度；面板关闭时 `flush()` 立即补发。
- `setPitch` 对相同档位直接返回，避免边界重复命令；`stepPitch` 在 7/13 档边界夹取。
- AOT 脚本限制：Vue 侧不支持嵌套函数调用、一元负号与动态数组下标；步进与标签计算放在 Java Host，
  Vue 只做 ref 赋值和 Host 调用。

## 3. 构建与产物

- 环境：JDK 25、Gradle 9.9.1、MC 26.2/Fabric、HiOre 2.0 `26.74.100+26.2`。
- `hioreValidateVue: OK (2 files)`；`gradle build --no-daemon` 通过。
- 产物：`client/build/libs/mcoo-lights-client-27.1.2+mc26.2.jar`
  - 141662 字节
  - SHA-1 `721ad039e40bffe243f1fe935a038e0ee7d4e96d`
  - SHA-256 `9cfb7e7dca9da8e3533e4bc27f470b7089c6b92dc1e3384b0d35e5a4021b0853`
  - jar 内 `dev/hiore/`、`.vue`、`.cjs`、`node_modules` 均为 0。

## 4. 实机验证

隔离 profile `_test_lights` + 测试服（数据包 26.46.0），右键大/小光束灯打开面板：

- 大光束灯 13 档：
  - 初始 `0°` 截图：![俯仰步进器 0°](2027-01-01-pitch-stepper.png)
  - 连续点击 `+` 可达 `+90°`，当前值完整显示、无弹层、无遮挡：
    ![俯仰 +90°](2027-01-01-pitch-plus90.png)
  - 从 `-45°` 连续点击 `−` 6 次（越过 `-90°` 下限）后 UI 停在 `-90°`；等待防抖后只出现
    一条 `Triggered [airport.ui] (set value to 17)`，服务端灯头 `Tags` 为 `airport_ptilt_m90`。
  - 从 `-90°` 连续点击 `+` 12 次到达 `+90°`，期间日志只有一条最终命令
    `Triggered [airport.ui] (set value to 29)`，服务端标签 `airport_ptilt_p90`；未被踢出。
  - 在 `+90°` 再点 `+` 不再发送新命令（`setPitch` 同档位保护）。
- 小光束灯 7 档：
  - 初始 `+15°`，连续点击 `+` 5 次到 `+45°` 上限；只发送一条
    `Triggered [airport.ui] (set value to 16)`，服务端标签 `airport_ptilt_p45`。
  - 截图：![小光束灯 +45°](2027-01-01-pitch-small-plus45.png)
- 防抖 flush：在 `+90°` 点一次 `−` 后立刻 Esc 关闭，服务端仍收到最终命令
  `Triggered [airport.ui] (set value to 28)`，证明关闭时补发成功。
- 快速点击测试期间玩家保持在线；期间无自身刷命令踢出。

## 5. 清理与安装

- 测试灯（大/小光束灯）与平台、forceload 已清理；`BeamTest` 回到出生点；测试服/隔离客户端停止；
  临时 fixture 脚本删除。
- 用户 2027-01-01 指示替换 PCL 主实例：
  - `E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3\mods` 中旧版 jar 已删除，仅保留
    `[墨客小筑]mcoo-lights-client-27.1.2+mc26.2.jar`（141662 字节）；
  - 安装后 SHA-1 `721ad039e40bffe243f1fe935a038e0ee7d4e96d` 与构建产物一致；
  - 隔离 `_test_lights` profile 同为 27.1.2。
- 数据包保持 26.46.0 不变；本次未推送、未打 tag、未发 Release。
- 后续：27.1.3 进一步将主题强调色改淡黄、俯仰数值改 Java slot 居中（见
  `docs/evidence/2027-01-01-yellow-theme-centered-pitch.md`），主 PCL 已换装 27.1.3。
