# 2027-01-01 — 单灯面板实时刷新（客户端 27.1.5，本地构建）

## 1. 问题与根因

- 单灯面板只在打开时读取一次同格灯罩与共享总线，并把值复制进 Vue SFC 的本地 `ref`。
- HiOre 2.0 Vue AOT 的 `page.sync(host().scene().tree())` 只重新执行生成的 `syncBindings()`
  并刷新控件，不会重新读取 `defineProps` 初值，因此 Host 的后续状态变化不会回到界面。
- 共享张角/射程/亮度由全服总线承载后，别人改值或服务端拒绝本地改动时，面板会一直停在旧读数，
  必须关开面板才能恢复。

## 2. 实现

- `client/src/main/vue/SearchlightPanel.vue`
  - 电源、张角、射程、亮度、俯仰文本改为 `computed(() => props.host.xxx())` 绑定；
    模板仍只使用 ref/computed 名，符合 AOT 限制；`onXxx` 回调只调用 Host，不再维护本地副本。
  - Host 接口新增/收拢为：`powerState`、`nudgePitch`、`pitchText`、`coneState`、`rangeValue`、
    `rangeText`、`brightnessValue`、`brightnessText`（发送仍用 `setPower / setCone / setRange /
    setBrightness`）；俯仰步进与文本计算全部留在 Java Host。
- `client/src/main/java/dev/mcoo/lights/ui/SearchlightPanelScreen.java`
  - `LampSession` 保存交互箱实体 id；`tick()` 每 `WORLD_REFRESH_TICKS = 10` tick（约 0.5 秒）
    调用 `refreshFromWorld()`：
    - 灯罩亮度 → 外部电源变化，直接 `OreToggle.setOn` 回填；
    - 灯罩方向 → 最近俯仰档，刷新 Java slot 的居中 `OreLabel`；
    - 调一次 `BeamConfigStore.refreshAt` 读取同格两条总线，将射程/张角/亮度写回 Host 字段，
      下一次 `page.sync()` 的 Host getter 自动更新标签、滑条、下拉。
  - 本地编辑保护：
    - `setPower` 发命令后设 `powerSettleTicks=10`；`nudgePitch` 沿用 `tiltDirty` 10 tick 防抖，
      `flushTilt` 后再设 `tiltSettleTicks=10`；
    - `beamDirty/beamSettleTicks` 与 `lightDirty/lightSettleTicks` 分别保护张角/射程和亮度；
    - 任一共享通道 dirty 或 settle 非零时整组不调用会改全局缓存的
      `BeamConfigStore.refreshAt`，避免拖动时被旧总线抢回控件/光束。
  - 未改 trigger 名称、顺序、防抖时长、协议、数据包、渲染和复制器。
- 文档同步：`client/docs/SEARCHLIGHT-PANEL.md`、`client/docs/HIORE-UI-CONTRACT.md` §7 #15、
  `client/README.md`、`client/AGENTS.md`。

## 3. 构建与产物

- 环境：JDK 25、Gradle 9.9.1、MC 26.2 / Fabric、HiOre 2.0 `26.74.100+26.2`。
- 命令：

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
```

- 结果：`hioreValidateVue: OK (2 files)`、`hioreCompileVue`、`compileJava`、`jar`、`build` 全部通过。
  生成物确认 `Host` 新增 getter，`syncBindings()` 每次调用 `host.powerState()/coneState()/rangeValue()/
  brightnessValue()` 与文本 getter；`w13.setOn(this.power())` 使用 Host getter。
- 产物：`client/build/libs/mcoo-lights-client-27.1.5+mc26.2.jar`
  - 163891 字节
  - SHA-1 `3569ec4d458d4ee3a16f6d2a3f32b0a60d4c3ec2`
  - SHA-256 `ea28920ac3e60087bb26ae86193e002de715b1fc905a8bcecd3c880fc2e46d30`
  - jar 内 `dev/hiore/`、`.vue`、`.cjs`、`node_modules` 匹配数 0。
- 数据包 `26.46.0` 未改；dist SHA-1 仍 `228ccdf48e0fcdfd5a1d33eb0f265ade3900aa55`。

## 4. 实机验证

环境：隔离 profile `E:\Harness\_test_lights`（仅装入 27.1.5；主 PCL 未动）+ 本地测试服
（数据包 26.46.0，RCON 25575）。测试大光束灯位于 `1500 200 300`，玩家 `BeamTest` 站在灯前
`1500.5 200 297.5`、`0 25.9`，右键交互箱打开面板。

### 4.1 打开与外部共享值回显

- 初始：电源开、俯仰 `0°`、张角 `45°`、射程 `100 格`、亮度 `100%`，面板版本行 `v27.1.5+mc26.2`：

  ![初始面板](2027-01-01-panel-live-refresh-initial.png)

- 用面板外的 RCON 触发：`execute as BeamTest run trigger airport.fov set 60`、`airport.range set 180`、
  `airport.beamlight set 65`。等待约 2 秒后自动变为
  `60° / 180 格 / 65%`，未重新右键打开；同格总线读回分别为 `mcoo_beam 180 60`、
  `mcoo_beam_light 65`：

  ![外部共享值刷新](2027-01-01-panel-live-refresh-shared.png)

### 4.2 外部电源与俯仰回显

- RCON 触发 `airport.ui set 1` 让服务端关灯，面板电源开关自动变关，背景光束熄灭：

  ![外部关灯回显](2027-01-01-panel-live-refresh-power.png)

- 再触发 `airport.ui set 29` 将大灯俯仰设为 `+90°`，面板居中的俯仰文本自动变为 `+90°`；
  服务端灯罩 `Tags` 读回 `airport_ptilt_p90`：

  ![外部俯仰回显](2027-01-01-panel-live-refresh-pitch.png)

### 4.3 本地交互回归

- 拖动射程滑条：面板显示 `69 格`；按住期间截图仍为该本地/实际值，松手并等防抖后同格总线为
  `mcoo_beam 69 60`。拖动期间 `beamDirty/beamSettleTicks` 非零，`refreshFromWorld` 跳过共享值回读。
  日志因 CUA 通过窗口消息分段注入输入，在停手超过 10 tick 时出现过中间值 `150`、`10`，最终释放的
  防抖值为 `69`；最终落盘正确：

  ![拖动期间](2027-01-01-panel-live-refresh-drag-held.png)

  ![松手后射程 69](2027-01-01-panel-live-refresh-range-after.png)

- 俯仰 `+` 一次：面板显示 `+15°`；服务端仅新增一条
  `Triggered [airport.ui] (set value to 24)`，灯罩标签为 `airport_ptilt_p15`：

  ![本机俯仰 +15°](2027-01-01-panel-live-refresh-local-pitch.png)

- 亮度滑条点到 `118%`：面板显示 `118%`，随后总线为 `mcoo_beam_light 118`，服务端日志一条
  `Triggered [airport.beamlight] (set value to 118)`：

  ![本机亮度 118%](2027-01-01-panel-live-refresh-local-brightness.png)

### 4.4 关闭重开与模组中心往返

- Esc 关闭后再次右键打开，五项读数仍为 `69 格 / 60° / 118% / +15° / 开`：

  ![重新打开](2027-01-01-panel-live-refresh-reopen.png)

- 面板侧栏「模组中心」→ 点击 `Mcoo Lights Client` 卡片 → Esc 返回后，单灯两卡、开关与读数完整，
  无 AOT 条件组丢失（实时 getter 在重挂载时也从 Host 取当前值）：

  ![模组中心返回](2027-01-01-panel-live-refresh-remount.png)

- 客户端启动日志：`Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效…`、`HiOre 跨模组切换与模组中心
  入口已注册：mcoo_lights:panel`；未出现 Mixin / AOT / 本模组类加载异常。仅离线测试账号的 Realms /
  player attributes 401，与面板无关。

### 4.5 最终产物复验

- 完成 Javadoc 后重新构建（调试行号表随源码行号变化），最终 jar 变为 163891 字节、SHA-1
  `3569ec4d…`。把该最终 jar 重新装入隔离 `_test_lights`，重跑测试服（数据包仍 26.46.0）与客户端：
  日志 `Loading 50 mods`、`Mcoo Lights Client 已加载…`、`HiOre 跨模组切换与模组中心入口已注册`；
- 右键大光束灯打开面板，版本行 `v27.1.5+mc26.2`，初始 `45° / 100 格 / 100% / 0° / 开`：

  ![最终产物初始面板](2027-01-01-panel-live-refresh-final-initial.png)

- 面板外 RCON 触发 `airport.fov=30`、`airport.range=142`、`airport.beamlight=85`；等待约 2 秒后
  面板自动更新为 `30° / 142 格 / 85%`，总线读回 `mcoo_beam 142 30`、`mcoo_beam_light 85`：

  ![最终产物实时刷新](2027-01-01-panel-live-refresh-final.png)

- 复验后再次清理测试灯/平台/forceload 与停止隔离客户端、测试服；主客户端（27.1.4）未动。

### 4.6 小光束灯与激光灯同产物复验

- 小光束灯（中间一台，底座箱 `0.25×0.125`，需靠近到 1.5 格才容易点中）：右键打开后标题
  「小光束灯控制」，俯仰默认 `+15°`、7 档（`−` / `+` 步进），张角下拉仍在。外部 RCON 把共享值改为
  `30° / 142 格 / 85%` 后，面板自动刷新且总线为 `mcoo_beam 142 30`、`mcoo_beam_light 85`：

  ![小光束灯初始面板](2027-01-01-panel-live-refresh-small.png)

  ![小光束灯共享值自动刷新](2027-01-01-panel-live-refresh-small-refresh.png)

- 激光灯（最右一台）：右键打开后标题「激光灯控制」、无张角下拉、显示「固定细平行光束，无张角。」，
  射程/亮度仍可调。外部 RCON 改为 `142 格 / 85%` 后面板自动更新；同格总线读回
  `mcoo_beam 142 30`、`mcoo_beam_light 85`：

  ![激光灯初始面板](2027-01-01-panel-live-refresh-laser.png)

  ![激光灯共享值自动刷新](2027-01-01-panel-live-refresh-laser-refresh.png)

## 5. 顺带发现的既有数据包问题（未修改）

在测试本地「关 → 开」时发现：26.46.0 的 `search_toggle_at.mcfunction` 为两条独立命令：

```mcfunction
execute if entity @s[tag=airport_search_off] run function airport:search_power_on_at
execute unless entity @s[tag=airport_search_off] run function airport:search_power_off_at
```

关灯状态第一条执行 `search_power_on_at` 会移除 `airport_search_off`，同一函数随后继续执行第二条，
条件此时又成立，于是 `search_power_off_at` 再把它关回去；表现为面板或 `/trigger airport.ui 1`
都无法把已关的灯重新打开。已用纯 RCON 对照确认（不经客户端）：

- 灯罩带 `airport_search_off` 时，直接执行 `execute as <head> at @s run function airport:search_toggle_at`，
  执行后亮度仍 `{sky: 2, block: 2}`、标签仍有 `airport_search_off`；
- 直接执行 `execute as <head> at @s run function airport:search_power_on_at` 可正常把亮度改为
  `{sky: 15, block: 15}` 并移除 off 标签。

因此这是数据包 `26.46.0` 的既有问题，不是本次客户端实时刷新引入。客户端 27.1.5 的宽限期后回读会
按灯罩实际关闭状态把开关真实回落：

![服务端拒绝后回落](2027-01-01-panel-live-refresh-server-reject.png)

本轮为保持客户端任务边界未改数据包（仍 26.46.0）；建议下一数据包补丁把 `search_toggle_at` 改成
命中分支后立即返回的互斥写法，并补「关→开→关」回归。

后续已在数据包 **26.46.1** 用临时 tag 锁存切换前状态修复并通过实机验证，见
`docs/evidence/2027-01-01-searchlight-toggle-fix.md`。

## 6. 清理与结论

- 1500 区域测试灯 35 个 `block_display` + 7 个 `interaction`（含两条共享总线）、测试平台与 forceload 已清除；
  `BeamTest` 已传送回出生点附近；隔离测试客户端与测试服已停止，主客户端（PID 16376，27.1.4）未动。
- **结论：通过（本地构建，未推送 / 未打 tag / 未发布）**。数据包 26.46.0 未动；客户端 27.1.5 仅装入
  隔离 `_test_lights` profile，主 PCL 仍保持已发布 27.1.4。
- 后续状态：用户先指示换装 PCL（27.1.5），再授权发布；客户端 27.1.5 已随 `v26.46.1` 发布，见
  `docs/evidence/2027-01-01-pcl-install-27.1.5.md` 与 `docs/evidence/2027-01-01-release-26.46.1.md`。
