package dev.mcoo.lights.mixin;

import dev.mcoo.lights.ui.SearchlightUi;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.EntityHitResult;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * 客户端右键探照灯的交互箱 → 打开 HiOre 面板（不发交互包，服务端不会同时跑原生交互）。
 *
 * <p>潜行右键放行：那是数据包的回收路径。没装 HiOre 时也放行，退回数据包原生的
 * 开关/转向/俯仰交互。</p>
 */
@Mixin(MultiPlayerGameMode.class)
public abstract class SearchlightPanelMixin {
    @Inject(
            method = "interact(Lnet/minecraft/world/entity/player/Player;"
                    + "Lnet/minecraft/world/entity/Entity;"
                    + "Lnet/minecraft/world/phys/EntityHitResult;"
                    + "Lnet/minecraft/world/InteractionHand;)Lnet/minecraft/world/InteractionResult;",
            at = @At("HEAD"),
            cancellable = true)
    private void mcoo$openSearchlightPanel(Player player, Entity entity, EntityHitResult hit,
                                           InteractionHand hand,
                                           CallbackInfoReturnable<InteractionResult> callback) {
        if (!(player instanceof LocalPlayer localPlayer) || localPlayer.isShiftKeyDown()) {
            return;
        }
        if (entity instanceof net.minecraft.world.entity.Interaction) {
            dev.mcoo.lights.McooLightsClient.LOGGER.info(
                    "右键交互箱 id={} 尺寸={}x{} 探照灯={} hiore={}",
                    entity.getId(), entity.getBbWidth(), entity.getBbHeight(),
                    SearchlightUi.isSearchlightBox(entity), SearchlightUi.available());
        }
        if (!SearchlightUi.available() || !SearchlightUi.isSearchlightBox(entity)) {
            return;
        }
        SearchlightUi.open(entity.getId());
        callback.setReturnValue(InteractionResult.SUCCESS);
    }
}
