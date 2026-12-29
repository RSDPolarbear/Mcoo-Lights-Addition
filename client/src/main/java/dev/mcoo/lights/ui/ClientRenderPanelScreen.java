package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreModHubScreen;
import dev.hiore.adapter262.HiOreScreen;
import dev.hiore.api.FitPolicy;
import dev.hiore.theme.Space;
import dev.mcoo.lights.McooLightsClient;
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
 * <p>界面由 {@code ClientRenderPanel.vue} 经 HiOre 2.0 Vue AOT 生成，使用 Modern 主题与
 * 512×288 卡片布局。面板提供两个本机渲染开关和光束精度六档；「关于」页展示版本与说明，
 * 标题栏的「模组中心」按钮打开 HiOre 内置模组中心。</p>
 *
 * <p>HiOre 仍是可选客户端前置：本类只在 HiOre 2.0 可用时被
 * {@link ClientRenderPanelUi} 反射实例化，未安装 HiOre 的玩家不会加载任何 HiOre 类。</p>
 */
public final class ClientRenderPanelScreen extends HiOreScreen {
    private final ClientRenderPanelAotScene page;
    private final HostImpl host;

    public ClientRenderPanelScreen() {
        this((Screen) null);
    }

    public ClientRenderPanelScreen(Screen parent) {
        this(parent, create());
    }

    private ClientRenderPanelScreen(Screen parent, Loaded loaded) {
        super(Component.literal("Mcoo Lights Client"), parent,
                loaded.page.scene().withFit(FitPolicy.NONE, Space.NONE));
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
        super.init();
        syncPage();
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
        super.onClose();
    }

    private record Loaded(ClientRenderPanelAotScene page, HostImpl host) {
    }

    /**
     * Vue 页回传到 Java 的宿主。设置值直接写入 {@link RenderSettings}，由它即时生效并落盘。
     */
    private static final class HostImpl implements ClientRenderPanelAotScene.Host {
        private Runnable closeAction = () -> Minecraft.getInstance().setScreenAndShow(null);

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
