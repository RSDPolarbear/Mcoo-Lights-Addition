# HiOre 版本硬性检查（客户端 26.12.10，2026-12-10）

> 背景：朋友装旧版 HiOre（26.46.57）后反馈"右键探照灯打不开 UI"。
> 纯客户端改动（`client/`），数据包零改动。

## 1. 现象与根因

**朋友的客户端日志**（`hiore 26.46.57+26.2`，`mcoo_lights 26.12.9+mc26.2`）：

```
line 146: - hiore 26.46.57+26.2
line 173: - mcoo_lights 26.12.9+mc26.2
line 709: Mcoo Lights Client 已加载
```

整份日志**没有**"面板打开失败"或异常——`SearchlightUi` 的版本检查在尝试打开前就静默跳过了
（`26.46.57 < 26.52.57`）。表现就是"右键没反应，但灯还能开关"。

**根因**：面板布局用了 `OreBox`，这个类 **HiOre 26.52.57 才加入**；旧版本里没有，面板类无法加载，
所以代码用版本门禁跳过。但静默跳过没有任何提示，排查成本很高。

## 2. 修复

`client/src/main/java/dev/mcoo/lights/ui/SearchlightUi.java`：

- 记录已装 HiOre 的版本（未装 = `null`）；
- 新增 `checkRequirementOrCrash()`：
  - **没装 HiOre** → 直接返回（可选依赖，面板跳过、右键走数据包原生开关）；
  - **装了 HiOre 但 < 26.52.57** → `LOGGER.error(...)` 一条中文提示后抛 `IllegalStateException`，
    消息里带当前版本与所需版本；
- `McooLightsClient.onInitializeClient()` **最前面**调用它 → 游戏在启动阶段终止（Fabric 报
  "Could not execute entrypoint stage 'client'"，crash report 为 `Initializing game`）。

提示文案：

```
探照灯控制面板需要 HiOre >= 26.52.57，当前安装的是 26.46.57+26.2。请更新 HiOre（或删除 mcoo_lights 客户端模组）。
```

## 3. 实机验证

**环境**：MC 26.2 / Fabric 0.19.3，客户端 `mcoo-lights-client-26.12.10+mc26.2.jar`。

### 3.1 旧 HiOre（26.46.57）→ 启动终止

`crash-reports/crash-2026-12-10_14.19.41-client.txt`：

```
Description: Initializing game
java.lang.RuntimeException: Could not execute entrypoint stage 'client' due to errors,
provided by 'mcoo_lights' at 'dev.mcoo.lights.McooLightsClient'!
...
Caused by: java.lang.IllegalStateException: 探照灯控制面板需要 HiOre >= 26.52.57，
当前安装的是 26.46.57+26.2。请更新 HiOre（或删除 mcoo_lights 客户端模组）。
    at dev.mcoo.lights.ui.SearchlightUi.checkRequirementOrCrash(SearchlightUi.java:68)
    at dev.mcoo.lights.McooLightsClient.onInitializeClient(McooLightsClient.java:24)
```

`latest.log` 同时有一行 ERROR：

```
[14:19:37] [Render thread/ERROR]: 探照灯控制面板需要 HiOre >= 26.52.57，当前安装的是 26.46.57+26.2。请更新 HiOre（或删除 mcoo_lights 客户端模组）。
```

### 3.2 正常 HiOre（26.52.60）→ 正常启动 + 面板可用

```
[14:23:09] [Render thread/INFO]: Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）
```

面板右键正常打开（320×184，射程/张角注释、对齐布局都在）：

![HiOre 26.52.60 面板正常](2026-12-10-hiore-version-hard-fail-panel.png)

### 3.3 没装 HiOre（逻辑检查）

本测试实例里 **MFS（`elytra_flight_simulator`）硬依赖 HiOre**，单独移除 HiOre 会被 Fabric 先拦下
（`HARD_DEP_NO_CANDIDATE ... requires hiore`），所以"完全没装 HiOre"的场景没法在这个实例里跑。
代码路径：`detectHioreVersion()` 在 `isModLoaded("hiore") == false` 时返回 `null` →
`HIORE_TOO_OLD == false` → 不抛错、面板跳过（与旧行为一致）。

## 4. 复现

1. 客户端 `mods/` 放 `hiore-26.46.57+26.2.jar` + `mcoo-lights-client-26.12.10+mc26.2.jar`；
2. 启动游戏 → 启动阶段崩溃，日志/崩溃报告里出现上面的中文提示；
3. 换成 `hiore-26.52.57+` 再启动 → 正常进游戏，右键探照灯开面板。

## 5. 结论

通过。旧版 HiOre 从"静默没反应"改为"启动即报错并明确要求更新"，没装 HiOre 的可选路径不变。
（数据包玩家不受影响；只有装了客户端模组且 HiOre 过旧才会触发。）
