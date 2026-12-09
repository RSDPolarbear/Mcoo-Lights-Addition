# 2026-12-09 探照灯客户端锥形光束（checkpoint）

## 现象

数据包原来的探照灯"光束"是每 2 tick 撒 8 颗 dust + 2 颗 end_rod 的粒子链（`search_beam_one.mcfunction`），
近看是断续的粒子团，远看不像光柱。用户要求改成参考模组（Handheld Moon）那种**有体积感的半透明光锥**。

## 根因 / 关键结论

1. 26.2 的实体渲染是"提交式"：`DisplayRenderer#submit(state, PoseStack, SubmitNodeCollector, CameraRenderState)`，
   自定义几何用 `SubmitNodeCollector#submitCustomGeometry(PoseStack, RenderType, CustomGeometryRenderer)` 提交。
2. 26.2 的 `RenderType.create` 是包私有、矩阵/雾 snippet 也是包私有 → 需要静态 `@Invoker` / `@Accessor`。
3. 参考模组的做法是**纯颜色锥面 + 多层 alpha**，不是贴图；直接搬它的贴图（`beacon_beam.png`）会得到
   不透明条纹板 + 黑边（`beaconBeam(texture, false)` 是不透明变体）。
4. `entityTranslucent` 的 overlay 不能写 0：0 对应 overlay 贴图的"受伤红屏"区域，会把白色乘成三文鱼红；
   必须用 `OverlayTexture.NO_OVERLAY`。
5. 光束挂在灯罩实体上提交，灯罩包围盒只有 0.3 格，灯离开视锥实体就被剔除、光也消失；
   已用 `DisplayCullingMixin` 把剔除盒扩成整条光束（**注意坐标要用世界坐标**，局部坐标会把灯自己剔除）。

## 当前实现（checkpoint，可回退）

`client/src/main/java/dev/mcoo/lights/client/SearchlightCone.java`

- 识别：`yellow_concrete` + scale ≈ `(0.3125, 0.3125, 0.0625)` + `brightness.block ≥ 10`；方向 = 灯罩 `left_rotation` 的局部 `−Z`。
- 渲染：`RenderTypes.entityTranslucent(textures/particle/flash.png)`，UV 取贴图中心 `(0.5, 0.5)`（纯白），
  颜色 `(1,1,1)`，alpha 由顶点控制；`OverlayTexture.NO_OVERLAY`、`0xF000F0` 全亮。
- 几何：灯口 **−0.50 格**（灯箱内）为顶点，向 30 格处张开；3 层锥面半径系数 `1.00 / 0.78 / 0.55`，
  灯口 alpha `0.10 / 0.12 / 0.14`、圆周 alpha 0。
- 剔除：`DisplayCullingMixin` 返回"整条光束 + 4.5 格余量"的世界坐标 AABB。
- 数据包：`tick.mcfunction` 删除 `#sb` 粒子调用；`search_beam*.mcfunction` 保留但不再被调用（兜底粒子取消，未装模组玩家只看灯体）。

## 状态

- 客户端 jar：`mcoo-lights-client-26.25.0+mc26.2.jar`，构建通过、Mixin 全部应用、游戏内可见锥形光束（用户截图确认）。
- 待办：自建管线实验（`BlendFunction.ADDITIVE` / 无雾 `position_color`，追求更透）、最终参数定稿、文档同步。
