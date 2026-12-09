# 2026-12-09 探照灯自建无雾管线（`core/position_color`）——已实机可用

## 目标

`entityTranslucent` 的 entity shader 带**光照**（`minecraft_mix_light(Light0/Light1, Normal, Color)`）和雾，
白色光束会被环境色/法线拉灰。换成**无雾、无光照**的 `position_color` 自建管线，让光束保持纯白，
并保留顶点 alpha 控制透明度（更透）。

## 实现（`client/`，纯客户端）

| 项 | 值 |
| :--- | :--- |
| 管线 | `mcoo_lights:pipeline/searchlight_beam` |
| 着色器 | 自带 `mcoo_lights:core/searchlight_beam`（`.vsh` / `.fsh`，内容等价原版 `core/position_color`：只用 `Position` + `Color`，`gl_Position = ProjMat * ModelViewMat * vec4(Position,1)`） |
| bind group | `BindGroupLayouts.MATRICES_PROJECTION`（DynamicTransforms + Projection 同一组，同原版 `SUNRISE_SUNSET` / `DEBUG_*`） |
| 顶点格式 | `DefaultVertexFormat.POSITION_COLOR`（只写 Position + Color） |
| 拓扑 | `QUADS`（退化四边形提交三角形） |
| 混合 / 深度 | `BlendFunction.TRANSLUCENT`；`DepthStencilState(GREATER_THAN_OR_EQUAL, false)` |
| 登记 | 客户端 init 里 `RenderPipelinesInvoker.mcoo$register(pipeline)`（`@Invoker("register")`） |
| 回退 | 任何一步失败 → `RenderTypes.entityTranslucent(particles/flash.png)`，日志 `探照灯自建无雾管线…失败` |

相关文件：`client/src/main/java/dev/mcoo/lights/client/SearchlightCone.java`、
`client/src/main/java/dev/mcoo/lights/mixin/RenderPipelinesInvoker.java`（新）、
`RenderTypeInvoker.java`、`client/src/main/resources/assets/mcoo_lights/shaders/core/searchlight_beam.{vsh,fsh}`（新）。

## 现象 → 根因（三个坑，按踩到的顺序）

1. **自建管线不登记就画不出来**。`ShaderManager` 只给 `RenderPipelines.getStaticPipelines()`
   里的管线做 `precompilePipeline`；运行时临时 `build()` 而不 `register` 的管线没有 program，
   表现是"`submitCustomGeometry` 提交了、日志也打了，但屏幕上一片空白"。
   修复：`RenderPipelinesInvoker` 在 `onInitializeClient()` 里登记（必须早于首次资源重载）。

2. **26.2 是 reverse-Z**（关键）。`DepthStencilState.DEFAULT` 反汇编是
   `new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, true)`。第一版照抄
   `LESS_THAN_OR_EQUAL` → 光束所有片元都过不了深度测试，只有灯口附近极少数位置偶尔露出，
   这就是 WIP 里记的"只有灯内一小片可见"。改成 `GREATER_THAN_OR_EQUAL` + 不写深度后整条 30 格光束正常。

3. **顶点属性要跟 `POSITION_COLOR` 对齐**。自建管线只写 `addVertex(pose,…).setColor(…)`；
   回退到 `entityTranslucent` 时才补 `setUv/setOverlay/setLight/setNormal`。

## 验证（实机，测试服 25566）

- 客户端：`26.25.0+mc26.2`（本提交构建），Fabric 0.19.3 / MC 26.2。
- **启动日志**：
  ```text
  [21:06:39] Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）
  [21:06:39] 探照灯自建无雾管线已登记（mcoo_lights:core/searchlight_beam + MATRICES_PROJECTION）
  [21:07:12] 探照灯锥形光束已绘制（自建无雾 position_color 管线）
  ```
- **画面**（`docs/evidence/2026-12-09-searchlight-custom-pipeline-ok.png`，测试服 `542,101,341`
  的 25 号探照灯，白天）：灯口右侧出现整条纯白锥形光束，30 格长度可见，不再是 `entityTranslucent`
  的灰蓝色。
- **A/B 对照**（同一机位 `557.5 105 351.5`、yaw 180 / pitch 0，`time set noon`）：
  - `-Dmcoo.searchlight.custom=false`（entityTranslucent）：斜向灰蓝色宽带（有光照/雾）；
  - 默认（自建管线）：整条纯白锥面，边缘更干净；
  - `-Dmcoo.searchlight.alpha=4`：三层锥面结构清晰可见（用于确认几何，不用于最终观感）。
- **开关**：`data merge entity @e[tag=airport_light_search,limit=1] {brightness:{block:2}}` 后光束消失，
  改回 15 后恢复（客户端按 `brightness >= 10` 判定）。

## 复现命令（测试服）

```text
weather clear
time set noon
tp <player> 541.7 100 345.5 0 3        # 灯南侧 3 格，光束向 +X 抬 15°
```

## 遗留 / 可调

- 观感旋钮：`LAYERS` 的 alpha（0.10/0.12/0.14）、`END_RADIUS`（4.20）、`BEAM_LENGTH`（30）。
  纯白之后同样 alpha 比旧版更亮，若要"更透"可整体下调（如 0.08/0.10/0.12）。
- 调试开关（仅开发，正常不要加）：`-Dmcoo.searchlight.custom=false`（强制回退）、
  `-Dmcoo.searchlight.alpha=N`（alpha ×N）。
