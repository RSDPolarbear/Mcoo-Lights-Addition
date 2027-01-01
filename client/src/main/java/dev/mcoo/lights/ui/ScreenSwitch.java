package dev.mcoo.lights.ui;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;

/**
 * 客户端界面切换统一入口。
 *
 * <p>Minecraft 26.2 的 {@link Minecraft#setScreenAndShow(Screen)} 在 {@code Gui.setScreen} 之后
 * 立即强制调用 {@code renderFrame(false)}；这一帧的 {@code advanceGameTime} 为 false，
 * {@code GameRenderer.extract} 跳过世界提取，只画界面，于是半透明/透明模组界面会露出一帧
 * 纯黑背景。改走 {@link net.minecraft.client.gui.Gui#setScreen(Screen)} 后，界面在下一帧正常
 * 世界渲染时一起画出，不再有这次强制帧。参见 MFS #1315 / Clair #1266 / HiOre #1336。</p>
 */
public final class ScreenSwitch {
    private ScreenSwitch() {
    }

    /** 在客户端线程切换当前界面（{@code screen} 为 null 表示关闭界面）。 */
    public static void show(Minecraft minecraft, Screen screen) {
        if (minecraft == null) {
            return;
        }
        minecraft.gui.setScreen(screen);
    }
}
