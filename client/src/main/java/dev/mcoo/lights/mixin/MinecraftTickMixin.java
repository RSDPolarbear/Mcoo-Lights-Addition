package dev.mcoo.lights.mixin;

import dev.mcoo.lights.client.SearchlightBeam;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 客户端每 tick 驱动一次探照灯光束（不依赖 Fabric API）。
 */
@Mixin(Minecraft.class)
public abstract class MinecraftTickMixin {
    @Inject(method = "tick", at = @At("TAIL"))
    private void mcoo$searchlightBeam(CallbackInfo callback) {
        SearchlightBeam.clientTick((Minecraft) (Object) this);
    }
}
