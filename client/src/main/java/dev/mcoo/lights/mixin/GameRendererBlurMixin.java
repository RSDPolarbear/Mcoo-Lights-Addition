package dev.mcoo.lights.mixin;

import dev.mcoo.lights.client.IrisCompat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Iris 光影下的模组界面黑帧兜底。
 *
 * <p>26.2 的 GUI 背景模糊由 {@link GameRenderer#processBlurEffect()} 执行；开 Iris shaderpack
 * 时，这个模糊 pass 偶尔会把模组界面的整片背景输出成黑色一帧。本模组自己的 L 面板和单灯面板
 * 已经在 {@code blurBackground()} 中不请求模糊；这里再兜底所有非原版（模组）界面：HiOre 自带
 * 模组中心、其他模组的 HiOre 面板（26.88 的 SceneCompositor 模糊同样走此方法）以及直接用
 * {@code blurBeforeThisStratum()} 的模组界面。原版界面与没开光影时保持原行为。</p>
 */
@Mixin(GameRenderer.class)
public abstract class GameRendererBlurMixin {
    @Inject(method = "processBlurEffect()V", at = @At("HEAD"), cancellable = true)
    private void mcoo$skipModScreenBlurUnderIris(CallbackInfo callback) {
        if (!IrisCompat.shadersActive()) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.gui == null) {
            return;
        }
        Screen screen = minecraft.gui.screen();
        if (screen == null || screen.getClass().getName().startsWith("net.minecraft.")) {
            return;
        }
        callback.cancel();
    }
}
