# 2026-12-09 客户端探照灯光束（v3 第一版）

## 目标

数据包的探照灯只有 11.2 格服务端粒子；装了客户端模组的玩家额外看到一条 **30 格**暖白光束。

## 实现

- `client/src/main/java/dev/mcoo/lights/client/SearchlightBeam.java`：
  每 10 tick 扫描 96 格内的灯罩（`yellow_concrete` + `scale ≈ (0.3125, 0.3125, 0.0625)`），
  每 2 tick 按 `left_rotation` 的方向撒 9 个 `dust` + 2 个 `end_rod`；`brightness` 为 2（关）时跳过。
- `client/src/main/java/dev/mcoo/lights/mixin/MinecraftTickMixin.java`：
  `@Inject(method = "tick", at = @At("TAIL"))`，不引入 Fabric API。
- `mcoo_lights.mixins.json` 的 `client` 列表新增 `MinecraftTickMixin`。
- 契约文档：`client/docs/SEARCHLIGHT-BEAM.md`。

## 启动验证（隔离实例，仅本模组）

```text
- mcoo_lights 26.25.0+mc26.2
Preparing mcoo_lights.mixins.json (3)
Mixing PapiDisplayMixin ... into net.minecraft.world.entity.Display$BlockDisplay
Mixing PapiBlockDisplayAccessor ... into net.minecraft.world.entity.Display$BlockDisplay
Mixing MinecraftTickMixin ... into net.minecraft.client.Minecraft
Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）
```

- 三个 Mixin 全部应用，无 Crash、无 Mixin 报错；
- Realms/用户属性 401 是离线 token 导致，与模组无关。

## 未验证

- **画面**（30 格光束的粗细/亮度/是否与 11.2 格服务端粒子衔接自然）需要真人实机看；
- 大量探照灯同时开着的客户端开销未测（按单盏 ~11 颗粒子/2 tick 估算）。
