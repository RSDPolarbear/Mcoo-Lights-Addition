package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreModHubScreen;
import dev.hiore.adapter262.HiOreScreen;
import dev.hiore.adapter262.OreFonts;
import dev.hiore.api.FitPolicy;
import dev.hiore.components.KeyCodes;
import dev.hiore.components.OreWidget;
import dev.hiore.theme.Space;
import dev.mcoo.lights.McooLightsClient;
import dev.mcoo.lights.client.IrisCompat;
import dev.mcoo.lights.client.RenderSettings;
import dev.mcoo.lights.ui.vue.ClientRenderPanelAotScene;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.util.ArrayList;
import java.util.List;

/**
 * 客户端渲染面板（L 键全局面板）。
 *
 * <p>界面由 {@code ClientRenderPanel.vue} 经 HiOre 2.0 Vue AOT 生成，使用深海军蓝 / 信号绿
 * 的自定义 SOFT 主题与 512×288 侧栏布局。面板提供两个本机渲染开关和光束精度六档；
 * 「关于」页展示版本与说明，侧栏的「模组中心」按钮打开 HiOre 内置模组中心。</p>
 *
 * <p>HiOre 仍是可选客户端前置：本类只在 HiOre 2.0 可用时被
 * {@link ClientRenderPanelUi} 反射实例化，未安装 HiOre 的玩家不会加载任何 HiOre 类。</p>
 */
public final class ClientRenderPanelScreen extends HiOreScreen {
    private final ClientRenderPanelAotScene page;
    private final HostImpl host;
    private OreFonts.Snapshot fontSnapshot;
    private boolean initialized;

    public ClientRenderPanelScreen() {
        this((Screen) null);
    }

    public ClientRenderPanelScreen(Screen parent) {
        this(parent, create());
    }

    private ClientRenderPanelScreen(Screen parent, Loaded loaded) {
        super(Component.literal("Mcoo Lights Client"), parent,
                loaded.page.scene().withFit(FitPolicy.NONE, Space.NONE),
                LightsPanelTheme.THEME);
        this.page = loaded.page;
        this.host = loaded.host;
        this.host.setCloseAction(this::onClose);
    }

    private static Loaded create() {
        HostImpl host = new HostImpl();
        List<String> segmentLabels = new ArrayList<>();
        for (int option : RenderSettings.SEGMENT_OPTIONS) {
            segmentLabels.add(option + " 段");
        }
        ClientRenderPanelAotScene page = new ClientRenderPanelAotScene(
                RenderSettings.isPapiEnabled(),
                RenderSettings.isSearchlightEnabled(),
                segmentIndexOf(RenderSettings.segments()),
                segmentLabels,
                modVersion(),
                host);
        return new Loaded(page, host);
    }

    private static int segmentIndexOf(int value) {
        for (int i = 0; i < RenderSettings.SEGMENT_OPTIONS.length; i++) {
            if (RenderSettings.SEGMENT_OPTIONS[i] == value) {
                return i;
            }
        }
        return 2;
    }

    private static String modVersion() {
        return FabricLoader.getInstance().getModContainer(McooLightsClient.MOD_ID)
                .map(container -> container.getMetadata().getVersion().getFriendlyString())
                .orElse("unknown");
    }

    @Override
    protected void init() {
        boolean reentering = this.initialized;
        enterHdFont();
        super.init();
        syncPage();
        if (reentering) {
            resyncConditionalContent();
        }
        this.initialized = true;
    }

    /**
     * Iris 开光影时跳过原版菜单背景模糊：使用光影包时，26.2 的 GUI 模糊 pass 偶尔会把
     * 面板背后的整片背景渲染成黑色（表现为打开面板时闪一帧黑屏），面板本身不受影响。
     * 没开光影时保持原来的模糊背景。
     */
    @Override
    protected boolean blurBackground() {
        return !IrisCompat.shadersActive();
    }

    @Override
    public void tick() {
        super.tick();
        syncPage();
    }

    private void syncPage() {
        if (host() != null && host().isMounted()) {
            this.page.sync(host().scene().tree());
        }
    }

    @Override
    public void onClose() {
        if (host() != null) {
            host().unmount();
        }
        leaveHdFont();
        super.onClose();
    }

    @Override
    public void removed() {
        leaveHdFont();
        super.removed();
    }

    private void enterHdFont() {
        if (this.fontSnapshot == null) {
            this.fontSnapshot = OreFonts.snapshot();
        }
        if (!OreFonts.isHdFontActive()) {
            OreFonts.setBodyFamily(OreFonts.Family.HARMONY);
        }
    }

    private void leaveHdFont() {
        if (this.fontSnapshot != null) {
            OreFonts.restore(this.fontSnapshot);
            this.fontSnapshot = null;
        }
    }

    /**
     * HiOre 26.74.100+26.2 的 AOT 条件组在同一个场景重新挂载后不会自动填回。
     * 切到另一页再切回原页，强制条件可见性缓存重建；没有这个步骤时，从模组中心回来后
     * 再关闭上一层面板会只剩静态侧栏。
     */
    private void resyncConditionalContent() {
        int target = this.host.currentTab();
        pressTab((target + 1) % 2);
        pressTab(target);
        syncPage();
    }

    private void pressTab(int index) {
        String id = index == 0 ? "tab-render" : "tab-about";
        OreWidget button = this.page.control(id);
        if (button != null) {
            button.keyPressed(KeyCodes.ENTER, 0);
        }
    }

    private record Loaded(ClientRenderPanelAotScene page, HostImpl host) {
    }

    /**
     * Vue 页回传到 Java 的宿主。设置值直接写入 {@link RenderSettings}，由它即时生效并落盘。
     */
    private static final class HostImpl implements ClientRenderPanelAotScene.Host {
        private Runnable closeAction = () -> Minecraft.getInstance().setScreenAndShow(null);
        private int currentTab;

        void setCloseAction(Runnable closeAction) {
            this.closeAction = closeAction;
        }

        @Override
        public void setPapi(boolean value) {
            RenderSettings.setPapi(value);
        }

        @Override
        public void setSearchlight(boolean value) {
            RenderSettings.setSearchlight(value);
        }

        @Override
        public void setSegment(int index) {
            if (index < 0 || index >= RenderSettings.SEGMENT_OPTIONS.length) {
                return;
            }
            RenderSettings.setSegments(RenderSettings.SEGMENT_OPTIONS[index]);
        }

        @Override
        public void setTab(int index) {
            this.currentTab = index == 1 ? 1 : 0;
        }

        int currentTab() {
            return this.currentTab;
        }

        @Override
        public void openModHub() {
            Minecraft minecraft = Minecraft.getInstance();
            if (minecraft != null) {
                HiOreModHubScreen.open(minecraft.gui.screen());
            }
        }

        @Override
        public void close() {
            this.closeAction.run();
        }
    }
}
