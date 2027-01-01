# 2027-01-01 — 光影下模组界面黑帧兜底（客户端 27.1.7）

> **Later correction (27.1.8):** the global blur guard was a symptom workaround. 27.1.8 removes
> `GameRendererBlurMixin` and restores HiOre's default menu blur, fixing the real cause instead:
> both panel entry points used `Minecraft.setScreenAndShow`. See
> `2027-01-01-ui-black-frame-setscreen.md`.

## 1. 27.1.6 之后仍报黑帧

- 用户报告 27.1.6 仍存在黑帧。主客户端 19:56 已换装 27.1.6（164074 字节，SHA-1
  `984b9ea56b54d8ff72439d580e85452f24aee042`），同时 HiOre 升级到 **26.88.115+26.2**。
- 主客户端日志 20:22–20:24 显示：27.1.6 下先打开 `ClientRenderPanelScreen`（L 面板），
  随后反复打开 `HiOreModHubScreen`（模组中心）、`IrisAddonPanelScreen`（Clair de Mcoo 面板）、
  `HiOreSimpleScreen`、`HardcorePanelScreen`、`AerobaticsScreen` 等。
- 27.1.6 的修复只覆盖本模组两个面板：`ClientRenderPanelScreen` / `SearchlightPanelScreen`
  的 `blurBackground()` 返回 `!IrisCompat.shadersActive()`；其它模组界面仍会调用原版 GUI 模糊。

## 2. 根因扩展：其它界面仍走模糊 pass

- HiOre 26.88.115 源码：`HiOreModHubScreen.extractBackground` 直接调用
  `extractor.blurBeforeThisStratum()`（不经过 `blurBackground()`）。
- 同一版本 `HiOreScreen.extractBackground` 在 `blurBackground()` 为真时调用
  `host.extractBlur()` → `HiOreHost.extractBlur()` → `SceneCompositor.Marker.blur()`；
  `SceneCompositor.blur()` 最终调用 `GameRenderer.processBlurEffect()`。所有未重写背景的
  HiOreScreen 子类（其它模组面板）都走这条路径。
- Clair de Mcoo 6.0.11 的 `IrisAddonPanelScreen` 也直接调用 `blurBeforeThisStratum()`。
- 因此只改本模组两个面板不够：用户从 L 面板进入模组中心、再进入其它 HiOre 面板时，仍会触发
  在 Iris shaderpack 下偶发输出黑背景的模糊 pass。

## 3. 修复

新增 `client/src/main/java/dev/mcoo/lights/mixin/GameRendererBlurMixin.java`：

```java
@Mixin(GameRenderer.class)
public abstract class GameRendererBlurMixin {
    @Inject(method = "processBlurEffect()V", at = @At("HEAD"), cancellable = true)
    private void mcoo$skipModScreenBlurUnderIris(CallbackInfo callback) {
        if (!IrisCompat.shadersActive()) return;
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.gui == null) return;
        Screen screen = minecraft.gui.screen();
        if (screen == null || screen.getClass().getName().startsWith("net.minecraft.")) return;
        callback.cancel();
    }
}
```

- 在 Iris 正在使用 shaderpack 且当前界面是**非原版（模组）界面**时，跳过
  `GameRenderer.processBlurEffect()`。覆盖 `HiOreModHubScreen`、其它模组的 HiOre 面板
  （包括 26.88 的 SceneCompositor 模糊路径）、Clair de Mcoo 面板、模组配置界面等。
- 原版界面（类名以 `net.minecraft.` 开头）和没开光影时行为不变。
- 本模组两个面板仍保留 27.1.6 的 `blurBackground()` 修复（连模糊请求都不发），此 mixin 是全局兜底。
- `mcoo_lights.mixins.json` 增加 `GameRendererBlurMixin`；客户端版本 `27.1.7`；数据包不变。

## 4. 构建与验证

环境：JDK 25、Gradle 9.9.1、MC 26.2 / Fabric；隔离 `_test_lights_iris`，HiOre `26.88.115+26.2`、
Iris `1.11.2+mc26.2`、Sodium `0.9.1+mc26.2`、ComplementaryReimagined_r5.10、Clair de Mcoo `6.0.11+mc26.2`、
本模组 27.1.7。构建日志：`BUILD SUCCESSFUL`，`hioreValidateVue` 通过。

- 产物：`client/build/libs/mcoo-lights-client-27.1.7+mc26.2.jar`
  - 165160 字节
  - SHA-1 `64a2edd3729742ebcc02ae5a49a892b452167fcb`
  - SHA-256 `6af4c007e8b42d305f16e0520032a0a2295f6bbd2285e76232f595d217cb4831`
- 数据包仍 `26.46.1`（dist SHA-1 `d0aaea6059cc700a437de520ff160b8048d2df9d`），未改。

日志与画面：

- 启动日志出现 `Mcoo Lights Client 已加载`、`Using shaderpack: ComplementaryReimagined_r5.10.zip`、
  `Mixing GameRendererBlurMixin from mcoo_lights.mixins.json into net.minecraft.client.renderer.GameRenderer`；
  无 Mixin / 加载报错。
- 27.1.7 下 L 面板、HiOre 模组中心、Clair de Mcoo 面板背景均为清晰画面（菜单压暗仍在），
  说明模组界面的 `processBlurEffect` 已被跳过；对应截图：
  `2027-01-01-mod-hub-sharp-27.1.7.png`、`2027-01-01-clair-panel-sharp-27.1.7.png`。
- 对照：27.1.6 在相同 HiOre 26.88.115 隔离环境中打开模组中心时，背景仍是模糊的
  （`2027-01-01-mod-hub-blur-27.1.6.png`），证明旧版未跳过模组中心的 blur pass。
- 高帧率抓帧（mss，约 38–40 fps，窗口 1540×911）：
  - 27.1.7：L 面板 ↔ 模组中心切换 8 轮，run8 876 帧，0 暗帧；最低整窗平均亮度 84.50（正常面板状态）。
  - 27.1.6 对照组：同类切换 8 轮，run9 831 帧，0 暗帧；最小隔离 profile 中未复现偶发暗帧
    （完整主客户端仍由用户复现，且 27.1.6 的模组中心继续调用模糊已由代码与背景截图确认）。
  - 27.1.6 + Clair：run11 951 帧，0 暗帧（该偶发问题在最小环境未稳定复现）。
- 结论：27.1.7 已将黑帧的触发源（模组界面原版菜单模糊 pass）在 Iris 下统一跳过；
  完整主客户端验证仍需换上 27.1.7 后由用户确认。主 PCL 仍为 27.1.6，本次未换装。

## 5. 变更文件

- `client/src/main/java/dev/mcoo/lights/mixin/GameRendererBlurMixin.java`（新增）
- `client/src/main/resources/mcoo_lights.mixins.json`
- `client/VERSION` → `27.1.7`
- `client/AGENTS.md`、`client/docs/HIORE-UI-CONTRACT.md`、`docs/NEW-SESSION.md`、`PLAN.md`（版本与说明）
