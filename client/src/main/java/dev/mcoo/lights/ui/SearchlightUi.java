package dev.mcoo.lights.ui;

import dev.mcoo.lights.McooLightsClient;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Interaction;

/**
 * 探照灯面板入口：HiOre 是可选依赖，没装时这里静默退回"数据包原生交互"。
 *
 * <p>HiOre 的 class 版本是 69（Java 25），本模组编译目标是 21，所以屏幕类只能反射实例化，
 * 避免没装 HiOre 的玩家在类加载阶段就炸。</p>
 */
public final class SearchlightUi {
    private static final boolean HIORE = FabricLoader.getInstance().isModLoaded("hiore");
    private static final float EPS = 1.0e-3f;

    private SearchlightUi() {
    }

    public static boolean available() {
        return HIORE;
    }

    /** 只认探照灯的三个交互箱尺寸（0.5×0.25 底座 / 0.5×0.5 灯头 / 0.375×0.25 后盖）。 */
    public static boolean isSearchlightBox(Entity entity) {
        if (!(entity instanceof Interaction)) {
            return false;
        }
        float w = entity.getBbWidth();
        float h = entity.getBbHeight();
        return (Math.abs(w - 0.5f) < EPS && (Math.abs(h - 0.25f) < EPS || Math.abs(h - 0.5f) < EPS))
                || (Math.abs(w - 0.375f) < EPS && Math.abs(h - 0.25f) < EPS);
    }

    public static void open(int boxEntityId) {
        if (!HIORE) {
            return;
        }
        try {
            Class<?> type = Class.forName("dev.mcoo.lights.ui.SearchlightPanelScreen");
            Object screen = type.getConstructor(int.class).newInstance(boxEntityId);
            Minecraft.getInstance().setScreenAndShow((Screen) screen);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.error("探照灯面板打开失败（HiOre）", throwable);
        }
    }
}
