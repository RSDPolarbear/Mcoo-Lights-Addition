package dev.mcoo.lights.mixin;

import dev.mcoo.lights.client.BeamConfigStore;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 客户端每 tick 的探照灯配置清理入口。
 *
 * <p>本模组不依赖 Fabric API（client/AGENTS.md 铁律一），所以 tick 事件不用
 * {@code ClientTickEvents}，而是注入 {@link Minecraft#tick()} 的 TAIL。节流（每 3 秒）
 * 和真正的清理逻辑都在 {@link BeamConfigStore#tick}，这里只做转发。</p>
 */
@Mixin(Minecraft.class)
public abstract class MinecraftTickMixin {
    @Inject(method = "tick()V", at = @At("TAIL"))
    private void mcoo$tickBeamConfig(CallbackInfo callback) {
        BeamConfigStore.tick(Minecraft.getInstance());
    }
}
