# 2026-12-09 探照灯自建无雾管线（WIP，未决）

## 目标

`entityTranslucent` 的 shader 带雾，白色光束会被环境色拉灰；想换成**无雾**的 `core/position_color` 自建管线，
让光束保持纯白，并能用更低 alpha 做到"更透"。

## 已做

分支：`exp/searchlight-custom-pipeline`（`main` 停在 checkpoint `93edc83`，工作区干净）。

- `RenderPipelinesAccessor`：`@Accessor("GLOBALS_SNIPPET")` 读私有 snippet；
- `RenderTypeInvoker`：`@Invoker("create")` 打开包私有的 `RenderType.create`；
- `SearchlightCone.renderType()` 懒创建管线：

```text
RenderPipeline.builder(GLOBALS_SNIPPET)
  .withBindGroupLayout(DYNAMIC_TRANSFORMS) + PROJECTION   ← 最后一步刚加，未验证
  .withVertexShader("core/position_color")
  .withFragmentShader("core/position_color")
  .withCull(false)
  .withVertexBinding(0, POSITION_COLOR)
  .withPrimitiveTopology(QUADS)
  .withDepthStencilState(LESS_THAN_OR_EQUAL, false)
  .withColorTargetState(TRANSLUCENT)
```

- 失败会回退到 `entityTranslucent`，日志关键字：`探照灯自建管线`。

## 现象

- 第一版（只绑 `MATRICES_PROJECTION`）：**只有灯箱内部那一段**能看到（截图：灯内白色三角，灯外全黑）；
- 说明管线能画、但几何变换不对，怀疑 `ModelViewMat`（`DYNAMIC_TRANSFORMS`）没绑；
- 已补 `DYNAMIC_TRANSFORMS` + `PROJECTION`，**尚未实机验证**（用户切换会话，实验暂停）。

## 下一步（新会话）

1. 切到分支 `exp/searchlight-custom-pipeline`，`gradle build`，装 jar，看灯外是否出现整条光束；
2. 若仍只有灯内：改为 `RenderPipelinesAccessor` 读 `MATRICES_FOG_SNIPPET` 构建（参考 Handheld Moon 在 26.1 的写法），
   或试 `RenderTypes.endCrystalBeam` / `debugFilledBox` 这类已验证的管线；
3. 若整条可见：比较颜色（应不再发灰）与透明度，再决定是否把 `main` 的实现切过去；
4. 回滚点：`main` = `93edc83`，可直接 `git checkout main`。
