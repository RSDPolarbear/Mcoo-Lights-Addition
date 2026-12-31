# 2027-01-01 — 灯光客户端 UI 视觉重塑（客户端 27.1.1）

## 1. 需求与范围

- 用户 2027-01-01：现有 HiOre Vue UI 仍太朴素，参考 Mcoo Flight Simulator 的深海军蓝 / 信号绿设置页继续修改。
- 只改 `client/` 的界面、主题、字体与重挂载兼容；数据包保持 **26.46.0**，协议、渲染、复制器、10 tick 防抖与存档均不变。
- 视觉基准（只读参考 `Mcoo-Flight-Simulator/client/src/main/vue/SimplePanel.vue` 与 `SimplePanelTheme`，未改 MFS 文件）：
  - 深海军蓝面板 / 侧栏 / 卡片；
  - 亮绿主按钮与滑条、深绿导航选中态；
  - 左侧栏导航 + 右侧标题 / 主区卡片；
  - HarmonyOS Sans（HD）圆润字体。

## 2. 实现摘要

- 新增 `client/src/main/java/dev/mcoo/lights/ui/LightsPanelTheme.java`：从 `OreTokens.SOFT` 派生定制主题，
  使用 `#11151D` / `#171C26` / `#1C222E` 表面、`#5DFC7A` 亮绿强调色、深绿 `secondary` 与浅色文字。
- `ClientRenderPanel.vue`：改为 128 宽侧栏（`Mcoo` / `LIGHTS CLIENT` / 版本、设置、渲染 / 关于、模组中心）
  + 主区标题 / 副标题 / 完成按钮 + 两张 `toolbar` 卡片。保留全部既有控件、Host 接口语义与设置页。
- `SearchlightPanel.vue`：同一主题与侧栏结构；固定页标题「灯具控制」，灯型标题移到副标题；
  灯体控制 / 光束参数两卡、所有下拉 / 开关 / 滑条 / 转向按钮均保留。
- 两面板显示期间通过 `OreFonts` 启用 HarmonyOS Sans，关闭 / 移除时恢复原字体快照。
- 两面板增加重挂载时的 AOT 条件组重建：
  - L 面板增加 `Host.setTab` 记录当前页，重入时对未选中页按钮按 Enter 再切回当前页；
  - 单灯面板用侧栏按钮切换内部不可见 `refreshPulse` 条件并切回，强制重建 `coneVisible` 等条件组。
- AOT 文本适配：`title` 角色默认按 60 设计像素测量，6 字标题会被省略，因此单灯页标题固定为 4 字
  「灯具控制」，实际灯型放副标题；卡片长说明拆为两行短标签，避免固定宽度省略。

## 3. 环境与产物

- 隔离客户端 profile：`E:\Harness\_test_lights`；Minecraft 26.2、Fabric Loader 0.19.3、
  Fabric API 0.160.0+26.2、HiOre 2.0 26.74.100+26.2、Java 25。
- 测试服：`E:\Minecraft\PCL\airport-test-server`，端口 25566 / RCON 25575；数据包 26.46.0。
- 构建命令：

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
```

- 结果：`hioreValidateVue: OK (2 files)`、`hioreCompileVue`、`compileJava`、`jar`、`build` 全部通过。
- 数据包回归：`python tools/build.py` 通过；仍为 26.46.0（158 文件，270196 字节，SHA-1
  `228ccdf48e0fcdfd5a1d33eb0f265ade3900aa55`），未变化。
- 产物：`client/build/libs/mcoo-lights-client-27.1.1+mc26.2.jar`
  - 140676 字节
  - SHA-1 `f672027b76a1ee26aaebec8062912ca45105d524`
  - SHA-256 `f5a79d0944dfb6fbaf5cac18b87c246a06a32ca3f4c6cd371077ac6df6d880bc`
  - jar 内 `dev/hiore/`、`.vue`、`.cjs`、`node_modules` 均为 0。
- 启动日志：`Mcoo Lights Client 已加载…`、`HiOre 跨模组切换与模组中心入口已注册：mcoo_lights:panel`；
  未见 Mixin / AOT / 渲染异常（仅离线测试账号的 Realms 401，与本模组 UI 无关）。

## 4. 实机结果

### 4.1 L 键全局面板

- 渲染页：深海军蓝侧栏、深绿选中态、亮绿开关 / 完成按钮、两张 `toolbar` 卡片、说明无溢出：

  ![渲染页](2027-01-01-lights-ui-render.png)

- 关于页：侧栏选中态切到「关于」，主区显示版本 / 许可 / 致谢，无内容溢出：

  ![关于页](2027-01-01-lights-ui-about.png)

- 控件与持久化：
  - 点 PAPI 开关：`config/mcoo_lights_render.txt` 从 `papi=true` 变为 `papi=false`；
  - 光束精度下拉选 64 段：文件变为 `segments=64`；
  - 恢复后最终为 `papi=true`、`searchlight=true`、`segments=32`。
- 模组中心：侧栏「模组中心」打开聚合页；点击 `Mcoo Lights Client` 卡片重新打开 L 面板；
  从中心返回再按 Esc 触发旧屏幕重挂载后，渲染页 / 关于页内容均仍完整，当前页签保留。

### 4.2 单灯面板

- 大光束灯：固定标题「灯具控制」+ 副标题「大光束灯控制 · 调整姿态、光束与共享参数。」，
  7 档 / 13 档数据与两卡布局正常：

  ![大光束灯面板](2027-01-01-lights-ui-lamp-large.png)

- 小光束灯：副标题「小光束灯控制 · 调整姿态、光束与共享参数。」，俯仰初始档 +15°：

  ![小光束灯面板](2027-01-01-lights-ui-lamp-small.png)

- 激光灯：副标题「激光灯控制 · 调整姿态、光束与共享参数。」，右卡无张角下拉，
  显示「固定细平行光束，无张角。」；侧栏版本号 `v27.1.1+mc26.2`：

  ![激光灯面板](2027-01-01-lights-ui-lamp-laser.png)

- 交互验证（激光灯）：
  - 拖动射程滑条：UI 从 `100 格` → `142 格`；10 tick 防抖后同格总线
    `mcoo_beam 142 45` 已写入；
  - 点「右转 22.5°」：服务端日志出现 `Triggered [airport.ui] (set value to 2)`，
    同格激光灯一组旋转件标签从 `airport_dir_0` 变为 `airport_dir_1`；
  - 从模组中心返回触发单灯屏幕重挂载后，两卡与控件仍完整（条件分支未丢失）。

## 5. 遇到的 UI / AOT 问题与修复

| 现象 | 根因 | 修复 | 验证 |
| :--- | :--- | :--- | :--- |
| 右侧卡片两行说明越出卡片边界 | `OreLabel` 默认 ELLIPSIS 单行，长说明被固定宽度截断前的渲染越界 | 拆成两行短标签 | 重新截图无溢出 |
| 从模组中心返回再关闭时只剩侧栏 | AOT 条件组在同一 SceneModel 重挂载后只在条件值变化时重建；`syncConditionals(false)` 不填回旧条件 | L 面板重入时切未选中页再切回；单灯按侧栏按钮切换 `refreshPulse` 两次 | 渲染 / 关于页与单灯两卡均完整 |
| 单灯「大光束灯控制」标题被显示成「大光束…」 | `label role="title"` 的 AOT `maxWidth` 固定为 `MODAL_OK_W`=60，构造时已省略；CSS 宽度不会重新测量 | 固定页标题「灯具控制」，灯型放副标题；不使用 60px 的 title 测量长文本 | 实机大 / 小 / 激光三种副标题完整 |
| 面板显示后退出界面仍是高清字体 / 或游戏字体被改 | 没有保存并恢复字体快照 | `init` 进入 `OreFonts` HD，`onClose` / `removed` 恢复 Snapshot | 启动、关闭、重开均无字体异常 |

## 6. 清理与结论

- 临时测试灯（1500 200 300 区域的 3 盏）与测试平台已通过 RCON 清除，forceload 已移除，
  `BeamTest` 已传送回 `0.5 100 0.5`；隔离客户端与测试服已停止；临时 setup 脚本已删除。
- 结论：**通过（本地构建，未推送 / 未打 tag / 未发 Release）**。数据包 `26.46.0` 与已发布客户端 `26.12.31`
  保持不变；客户端 `27.1.1` 仅本地构建。用户 2027-01-01 随后指示“替换到PCL”：
  主实例 `E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3\mods` 已删除旧
  `[墨客小筑]mcoo-lights-client-26.12.32+mc26.2.jar`，放入
  `[墨客小筑]mcoo-lights-client-27.1.1+mc26.2.jar`（140676 字节）；
  安装后 SHA-1 `f672027b76a1ee26aaebec8062912ca45105d524` 与构建产物一致，旧 jar 不存在。
  隔离 `_test_lights` profile 也保留同一 27.1.1 jar。
- 后续修正：用户随后反馈俯仰角度显示不全，客户端升级为 **27.1.2**（俯仰步进器 + 10 tick 防抖），
  主 PCL 与隔离 profile 已替换为 27.1.2；详见 `docs/evidence/2027-01-01-pitch-stepper.md`。
