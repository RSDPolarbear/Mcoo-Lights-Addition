package dev.mcoo.lights.ui;

import dev.mcoo.lights.McooLightsClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;

/**
 * 客户端渲染面板入口：反射打开带 Vue AOT 场景的 {@link ClientRenderPanelScreen}。
 *
 * <p>按键 {@code L}（{@link dev.mcoo.lights.client.McooLightsKeys#OPEN_RENDER_PANEL}）在
 * {@code KeyboardHandler} 层被拦截后调到这里。HiOre 是可选客户端前置：没装时只记一次日志、
 * L 键放行给原版；装了但版本低于 26.74.100 时启动阶段已由
 * {@link SearchlightUi#checkRequirementOrCrash()} 终止游戏。</p>
 *
 * <p>屏幕类仍只能反射实例化：HiOre 2.0 是 Java 25（class 69），本模组编译目标 21，直接
 * {@code new} 会在未安装 HiOre 的客户端类加载阶段失败。面板实现本身使用 HiOre 2.0 公开 API。</p>
 */
public final class ClientRenderPanelUi {
    private static boolean unavailableLogged;

    private ClientRenderPanelUi() {
    }

    /** 尝试打开面板；HiOre 不可用/打开失败返回 false（调用方据此决定是否放行这个按键）。 */
    public static boolean open() {
        if (!SearchlightUi.available()) {
            if (!unavailableLogged) {
                unavailableLogged = true;
                McooLightsClient.LOGGER.info("客户端渲染面板需要 HiOre >= 26.74.100，本次已跳过（L 键不弹面板）");
            }
            return false;
        }
        Minecraft minecraft = Minecraft.getInstance();
        Screen parent = minecraft.gui.screen();
        try {
            Class<?> type = Class.forName("dev.mcoo.lights.ui.ClientRenderPanelScreen");
            Object screen = type.getConstructor(Screen.class).newInstance(parent);
            ScreenSwitch.show(minecraft, (Screen) screen);
            return true;
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.error("客户端渲染面板打开失败（HiOre）", throwable);
            return false;
        }
    }
}
