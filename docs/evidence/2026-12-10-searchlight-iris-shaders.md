# 探照灯光束支持 Iris 光影（26.26.0，2026-12-10）

> 用户反馈："探照灯不支持光影，一开光影就都没了"。纯客户端修复（`client/`），数据包零改动。

## 1. 现象与根因

**现象**：Iris 开启 shaderpack（实测 ComplementaryReimagined r5.10 + EuphoriaPatches 1.11.2）后，
探照灯光束不画；近看灯附近只剩一圈怪异的半透明"玻璃块"，远看没有光柱。
不开光影时一切正常。

**日志**（开光影瞬间，`latest.log`）：

```
[02:53:16] [Render thread/ERROR]: Missing program mcoo_lights:pipeline/searchlight_beam in override list.
            This is not a critical problem, but it could lead to weird rendering.
    at ...ShadowRenderer.renderShadows(ShadowRenderer.java:584)
    ...
    at net.minecraft.client.renderer.rendertype.PreparedRenderType.wrapBuffer(PreparedRenderType.java:1021)
```

**根因**：光束走的是本模组**自建**的 `RenderPipeline`（`mcoo_lights:pipeline/searchlight_beam` +
自带 `core/searchlight_beam` shader）。Iris 只给 **shaderpack 的 program 映射表里登记过**的管线
重定向 program；自建管线不在任何 shaderpack 的映射里 → 主 pass 画不出来，shadow pass 里也会报
`Missing program`。

## 2. 修复

新增 `client/src/main/java/dev/mcoo/lights/client/IrisCompat.java`：

- **反射** Iris API v0（不硬依赖 Iris，没装/API 不兼容时全部返回 false）：
  - `IrisApi.getInstance().isShaderPackInUse()` → 光影是否开启；
  - `IrisApi.getInstance().isRenderingShadowPass()` → 是否在阴影贴图 pass。
- `SearchlightCone`：
  - `renderType()` **每帧**判断：Iris 正在用 shaderpack → 返回
    `RenderTypes.entityTranslucentEmissive(flash.png, false)`。这是原版管线
    `minecraft:pipeline/entity_translucent_emissive`，shaderpack 认识、自发光（不吃光照、
    不受雾影响），Complementary 还会给它 bloom；顶点格式与 `entityTranslucent` 相同
    （Position + Color + UV + Overlay + Light + Normal），现有顶点写入逻辑直接复用。
  - `submit()` 在 `isRenderingShadowPass()` 时**跳过光束提交**：避免阴影贴图里再找自建管线
    （去掉 `Missing program` 报错），也避免巨大的锥面投出假阴影。
  - 不开光影仍走原来的自建无雾管线（无回归）；自建管线创建失败的回退路径保持不变。
- 光影回退只在首次生效时打一条日志，避免切光影刷屏。

## 3. 实机验证

**环境**：MC 26.2 / Fabric 0.19.3；客户端 `mcoo-lights-client-26.26.0+mc26.2.jar`；
Iris 1.11.2+mc26.2 + ComplementaryReimagined r5.10 + EuphoriaPatches 1.11.2；
测试服 25566，探照灯 `(577/579/581, -43, 272/274/276)`。

### 3.1 修复前（光影开）——光束异常

![光影下修复前：灯附近只剩半透明块，没有光柱](2026-12-10-searchlight-iris-before.png)

日志即 §1 的 `Missing program mcoo_lights:pipeline/searchlight_beam`。

### 3.2 修复后（光影开）——光柱恢复

客户端启动日志：

```
[03:00:52] Using shaderpack: ComplementaryReimagined_r5.10 + EuphoriaPatches_1.11.2
[03:01:20] 探照灯光束：检测到 Iris 光影，改用原版自发光半透明 RenderType（自建管线不兼容 shaderpack）
[03:01:20] 探照灯锥形光束已绘制（光影兼容：原版自发光半透明）
[03:01:21] Missing program minecraft:pipeline/debug_points in override list. This is likely an Iris bug!!!
```

最后一条是 Iris 自己的 `debug_points`（无光影时也有，与本模组无关）；**不再出现**
`Missing program mcoo_lights:...`。

![光影开：4 道探照灯光柱正常渲染](2026-12-10-searchlight-iris-shaders-on.png)

### 3.3 不开光影（回归）——仍走自建无雾管线

把 `iris.properties` 的 `enableShaders` 改回 `false` 重启：

```
[02:59:04] Shaders are disabled because enableShaders is set to false in iris.properties
[02:59:31] 探照灯锥形光束已绘制（自建无雾 position_color 管线）
```

![不开光影：同一机位光束正常，走自建无雾管线](2026-12-10-searchlight-iris-shaders-off.png)

两条路径同一机位（`579.5 -25 250`，yaw 0 / pitch 37）画出的光柱形状一致；光影下颜色略偏
黄绿（shaderpack 色调映射 + bloom），属于光影本身的观感。

### 3.4 阴影 pass

修复后日志里不再出现自建管线在 `ShadowRenderer` 里的 `Missing program`；画面里光束不投影
（阴影 pass 跳过），飞机/地形阴影正常。

## 4. 复现步骤

1. 装 `client/` 模组 + Iris + 任一 shaderpack，测试服放探照灯并打开；
2. 开光影（Iris 设置里启用 shaderpack）→ 修复前光束消失/变玻璃块，日志报
   `Missing program mcoo_lights:pipeline/searchlight_beam`；
3. 用本版客户端重启 → 光束恢复，日志出现"检测到 Iris 光影，改用原版自发光半透明 RenderType"；
4. 关光影重启 → 日志出现"自建无雾 position_color 管线"，光束形状不变。

## 5. 结论

通过。探照灯光束在 Iris 光影下恢复可见；不开光影的原自建管线无回归。已知差异：光影下光束
用原版自发光半透明管线渲染（没有自建管线的三层"中心亮边缘淡"细节浓度），颜色/辉光由
shaderpack 决定；如需更强/更淡可用调试开关 `-Dmcoo.searchlight.alpha=N`（三层灯口 alpha 乘 N，
默认 1.0，两种模式都生效）。

## 6. 边界

- 只有 Iris（含 Iris 内置 API 的版本）走这条兼容逻辑；OptiFine 的 shader 模式未测（本模组
  基线是 Fabric + Iris）；
- shaderpack 是否给 `entity_translucent_emissive` 加 bloom/色调由包决定；
- 阴影 pass 不画光束是刻意取舍（光束不投影），不是 shaderpack 能力限制。
