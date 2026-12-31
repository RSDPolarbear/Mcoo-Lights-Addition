package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreModCatalog;
import dev.hiore.adapter262.HiOreScreenRegistry;
import dev.hiore.components.LiteralText;
import dev.mcoo.lights.McooLightsClient;

/**
 * 把 MLA 的主界面接入 HiOre 2.0：跨模组切换器和内置模组中心（聚合页）。
 *
 * <p>{@link HiOreScreenRegistry} 保留旧的跨模组切换入口，{@link HiOreModCatalog} 让模组中心的
 * 卡片可以点击打开 L 键全局面板。模组卡片的名称/简介来自 {@code fabric.mod.json} 顶层字段，
 * 本类不维护第二份目录。HiOre 未安装时由 {@link SearchlightUi#available()} 拦住，不加载这里的类。</p>
 */
public final class HiOreModSwitcher {
    /** 旧跨模组切换器的注册 id；模组中心卡片使用模组 id（{@link McooLightsClient#MOD_ID}）。 */
    public static final String SCREEN_ID = McooLightsClient.MOD_ID + ":panel";
    /** HiOre 菜单行使用模组 logo，而不是默认的 OreIcons.MENU 三条杠。 */
    private static final String MENU_ICON_TEXTURE = McooLightsClient.MOD_ID + ":textures/gui/icon.png";

    private HiOreModSwitcher() {
    }

    /** 客户端 init 调用一次；失败只记日志，不影响面板/渲染的其它功能。 */
    public static void register() {
        if (!SearchlightUi.available()) {
            return;
        }
        try {
            HiOreScreenRegistry.register(new HiOreScreenRegistry.Entry(
                    SCREEN_ID,
                    new LiteralText("Mcoo Lights"),
                    null,
                    MENU_ICON_TEXTURE,
                    100,
                    SearchlightUi::available,
                    () -> ClientRenderPanelUi.open()
            ));
            HiOreModCatalog.registerLauncher(McooLightsClient.MOD_ID, () -> ClientRenderPanelUi.open());
            McooLightsClient.LOGGER.info("HiOre 跨模组切换与模组中心入口已注册：{}", SCREEN_ID);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("HiOre 跨模组切换/模组中心入口注册失败（不影响其它功能）", throwable);
        }
    }
}
