package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreModHubScreen;
import dev.hiore.adapter262.HiOreScreen;
import dev.hiore.adapter262.OreFonts;
import dev.hiore.api.FitPolicy;
import dev.hiore.components.KeyCodes;
import dev.hiore.components.LabelOverflow;
import dev.hiore.components.LiteralText;
import dev.hiore.components.OreLabel;
import dev.hiore.components.OreToggle;
import dev.hiore.components.OreWidget;
import dev.hiore.components.TextAlign;
import dev.hiore.theme.Space;
import dev.hiore.theme.SizeToken;
import dev.hiore.theme.TypeRole;
import dev.mcoo.lights.McooLightsClient;
import dev.mcoo.lights.client.BeamConfigStore;
import dev.mcoo.lights.client.IrisCompat;
import dev.mcoo.lights.client.SearchlightCone;
import dev.mcoo.lights.client.SearchlightCommands;
import dev.mcoo.lights.client.SearchlightModel;
import dev.mcoo.lights.ui.vue.SearchlightPanelAotScene;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.List;

/**
 * 单盏光束灯的控制面板（右键交互箱打开）。
 *
 * <p>界面由 {@code SearchlightPanel.vue} 经 HiOre 2.0 Vue AOT 生成，使用深海军蓝 / 信号绿
 * 的自定义 SOFT 主题与 512×288 侧栏布局。所有型号共用同一页面；大灯/激光灯按规格显示 13 档俯仰，激光灯隐藏张角行。
 * 面板仍通过数据包的 {@code /trigger} 协议执行：电源/转向/俯仰走 {@code airport.ui}，
 * 张角+射程走 {@code airport.fov}→{@code airport.range}，亮度走 {@code airport.beamlight}。</p>
 *
 * <p>HiOre 是可选客户端前置：只在 HiOre 2.0 可用时由 {@link SearchlightUi} 反射实例化。
 * 页面回传的射程/亮度会先乐观更新本机光束，停手 10 tick 后再发给服务端（与旧面板一致）。
 * 面板显示期间每 {@value #WORLD_REFRESH_TICKS} tick 回读灯罩与共享总线，Host 用 getter
 * 把最新状态提供给 Vue AOT 的同步绑定；正在编辑或等待服务器回声的字段有短暂宽限，避免被旧值抢回。</p>
 */
public final class SearchlightPanelScreen extends HiOreScreen {
    private static final int ACTION_TOGGLE = 1;
    private static final int ACTION_ROTATE_CW = 2;
    private static final int ACTION_ROTATE_CCW = 3;

    /** 张角四档（外锥全角，度）。 */
    private static final float[] CONE_ANGLES = {15f, 30f, 45f, 60f};
    private static final float RANGE_MIN = 10f;
    private static final float RANGE_MAX = 200f;
    private static final float BRIGHTNESS_MIN = 10f;
    private static final float BRIGHTNESS_MAX = 150f;
    private static final int BEAM_DEBOUNCE_TICKS = 10;
    private static final int WORLD_REFRESH_TICKS = 10;
    private static final int LOCAL_SETTLE_TICKS = 10;

    private final LampSession session;
    private OreFonts.Snapshot fontSnapshot;
    private boolean initialized;

    public SearchlightPanelScreen(int boxEntityId) {
        this((Screen) null, boxEntityId);
    }

    public SearchlightPanelScreen(Screen parent, int boxEntityId) {
        this(parent, LampSession.open(boxEntityId));
    }

    private SearchlightPanelScreen(Screen parent, LampSession session) {
        super(Component.literal(session.title), parent,
                session.page.scene().withFit(FitPolicy.NONE, Space.NONE),
                LightsPanelTheme.THEME);
        this.session = session;
        session.setCloseAction(this::onClose);
    }

    @Override
    protected void init() {
        boolean reentering = this.initialized;
        enterHdFont();
        super.init();
        syncPage();
        if (reentering) {
            this.session.resyncConditionalContent();
            syncPage();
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
        this.session.tick();
        syncPage();
    }

    private void syncPage() {
        if (host() != null && host().isMounted()) {
            this.session.page.sync(host().scene().tree());
        }
    }

    @Override
    public void onClose() {
        this.session.flush();
        if (host() != null) {
            host().unmount();
        }
        leaveHdFont();
        super.onClose();
    }

    @Override
    public void removed() {
        this.session.flush();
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
     * 单灯面板的状态与回调。构造时读取同格灯罩和共享总线；之后只通过 {@code /trigger} 改服务端，
     * 并在本机先写配置以保持即时观感。显示期间每半秒对一次权威状态，Host getter 兼作 Vue 绑定数据源。
     */
    private static final class LampSession implements SearchlightPanelAotScene.Host {
        private final String title;
        private final int boxEntityId;
        private final BlockPos lampPos;
        private final SearchlightModel model;
        private final SearchlightPanelAotScene page;
        private OreLabel pitchReadout;
        private Runnable closeAction = () -> Minecraft.getInstance().setScreenAndShow(null);

        private boolean lampOn;
        private int tiltIndex;
        private int coneIndex;
        private int rangeBlocks;
        private int brightnessPercent;
        private boolean tiltDirty;
        private int tiltStableTicks;
        private int tiltSettleTicks;
        private boolean beamDirty;
        private int beamStableTicks;
        private int beamSettleTicks;
        private boolean lightDirty;
        private int lightStableTicks;
        private int lightSettleTicks;
        private int powerSettleTicks;
        private int refreshTicks;

        private LampSession(String title, int boxEntityId, BlockPos lampPos, SearchlightModel model,
                            boolean lampOn, int tiltIndex, int coneIndex,
                            int rangeBlocks, int brightnessPercent) {
            this.title = title;
            this.boxEntityId = boxEntityId;
            this.lampPos = lampPos;
            this.model = model;
            this.lampOn = lampOn;
            this.tiltIndex = tiltIndex;
            this.coneIndex = coneIndex;
            this.rangeBlocks = rangeBlocks;
            this.brightnessPercent = brightnessPercent;
            this.page = new SearchlightPanelAotScene(
                    title,
                    lampOn,
                    pitchLabels(model),
                    tiltIndex,
                    coneLabels(),
                    coneIndex,
                    model.hasCone(),
                    normalizeRange(rangeBlocks),
                    normalizeBrightness(brightnessPercent),
                    modVersion(),
                    this);
            this.page.slot("pitch-value", context -> {
                this.pitchReadout = new OreLabel(context,
                        new LiteralText(pitchLabel(this.tiltIndex)),
                        TypeRole.LABEL, LabelOverflow.ELLIPSIS,
                        SizeToken.MODAL_OK_W.value(), 1, TextAlign.CENTER);
                return this.pitchReadout;
            });
        }

        private static LampSession open(int boxEntityId) {
            Minecraft minecraft = Minecraft.getInstance();
            if (minecraft == null || minecraft.level == null) {
                throw new IllegalStateException("没有可用世界");
            }
            Entity box = minecraft.level.getEntity(boxEntityId);
            if (box == null) {
                throw new IllegalStateException("找不到光束灯交互箱");
            }
            BlockPos lampPos = box.blockPosition();
            BeamConfigStore.refreshAt(minecraft.level, lampPos);
            SearchlightCone.BeamState beam = findBeam(minecraft, box, lampPos);
            if (beam == null) {
                throw new IllegalStateException("同格没有可识别的光束灯灯罩");
            }
            SearchlightModel model = SearchlightModel.fromLens(beam.modelScale(), beam.laser());
            double pitch = Math.toDegrees(Math.asin(Math.max(-1.0, Math.min(1.0, beam.direction().y))));
            BeamConfigStore.BeamConfig config = SearchlightCone.configFor(lampPos);
            int rangeBlocks = clamp(Math.round(config.range()), (int) RANGE_MIN, (int) RANGE_MAX);
            int brightness = clamp(Math.round(config.brightness()), (int) BRIGHTNESS_MIN, (int) BRIGHTNESS_MAX);
            int coneIndex = nearestConeIndex(config.angleDeg());
            String title = SearchlightUi.panelTitle(boxEntityId);
            return new LampSession(title, boxEntityId, lampPos, model, beam.on(),
                    model.pitch().nearestIndex((float) pitch), coneIndex, rangeBlocks, brightness);
        }

        private static SearchlightCone.BeamState findBeam(Minecraft minecraft, Entity box, BlockPos lampPos) {
            Display.BlockDisplay best = null;
            Display.BlockDisplay nearest = null;
            double bestDist = Double.MAX_VALUE;
            double nearestDist = Double.MAX_VALUE;
            for (Display.BlockDisplay display : minecraft.level.getEntitiesOfClass(
                    Display.BlockDisplay.class, new AABB(lampPos).inflate(2.5))) {
                SearchlightCone.BeamState beam = SearchlightCone.extract(display);
                if (beam == null) {
                    continue;
                }
                double dist = display.position().distanceToSqr(box.position());
                if (dist < nearestDist) {
                    nearestDist = dist;
                    nearest = display;
                }
                if (display.blockPosition().equals(lampPos) && dist < bestDist) {
                    bestDist = dist;
                    best = display;
                }
            }
            if (best == null) {
                best = nearest;
            }
            return best == null ? null : SearchlightCone.extract(best);
        }

        private static List<String> pitchLabels(SearchlightModel model) {
            List<String> labels = new ArrayList<>();
            for (SearchlightModel.PitchStop stop : model.pitch().stops()) {
                labels.add(degreeLabel(stop.degrees()));
            }
            return labels;
        }

        private static List<String> coneLabels() {
            List<String> labels = new ArrayList<>();
            for (float angle : CONE_ANGLES) {
                labels.add((int) angle + "°");
            }
            return labels;
        }

        private static String degreeLabel(int degree) {
            return (degree > 0 ? "+" : "") + degree + "°";
        }

        private static String modVersion() {
            return FabricLoader.getInstance().getModContainer(McooLightsClient.MOD_ID)
                    .map(container -> container.getMetadata().getVersion().getFriendlyString())
                    .orElse("unknown");
        }

        private static int nearestConeIndex(float angle) {
            int best = 0;
            float bestDiff = Float.MAX_VALUE;
            for (int i = 0; i < CONE_ANGLES.length; i++) {
                float diff = Math.abs(CONE_ANGLES[i] - angle);
                if (diff < bestDiff) {
                    bestDiff = diff;
                    best = i;
                }
            }
            return best;
        }

        private static int clamp(int value, int min, int max) {
            return Math.max(min, Math.min(max, value));
        }

        private static float normalizeRange(int blocks) {
            return (blocks - RANGE_MIN) / (RANGE_MAX - RANGE_MIN);
        }

        private static float normalizeBrightness(int percent) {
            return (percent - BRIGHTNESS_MIN) / (BRIGHTNESS_MAX - BRIGHTNESS_MIN);
        }

        private static int rangeFromSlider(float value) {
            float clamped = Math.max(0f, Math.min(1f, value));
            return clamp(Math.round(RANGE_MIN + clamped * (RANGE_MAX - RANGE_MIN)),
                    (int) RANGE_MIN, (int) RANGE_MAX);
        }

        private static int brightnessFromSlider(float value) {
            float clamped = Math.max(0f, Math.min(1f, value));
            return clamp(Math.round(BRIGHTNESS_MIN + clamped * (BRIGHTNESS_MAX - BRIGHTNESS_MIN)),
                    (int) BRIGHTNESS_MIN, (int) BRIGHTNESS_MAX);
        }

        private void setCloseAction(Runnable closeAction) {
            this.closeAction = closeAction;
        }

        /**
         * 同一场景重新挂载后，通过侧栏的唯一按钮切换一次内部脉冲条件并切回，
         * 让 AOT 条件组重新填回（面板内容没有可见或协议变化）。
         */
        private void resyncConditionalContent() {
            pressPanelButton();
            pressPanelButton();
        }

        private void pressPanelButton() {
            OreWidget button = this.page.control("lamp-nav-active");
            if (button != null) {
                button.keyPressed(KeyCodes.ENTER, 0);
            }
        }

        @Override
        public void setPower(boolean value) {
            if (value == this.lampOn) {
                return;
            }
            this.lampOn = value;
            this.powerSettleTicks = LOCAL_SETTLE_TICKS;
            trigger(ACTION_TOGGLE);
        }

        @Override
        public void rotateCcw() {
            trigger(ACTION_ROTATE_CCW);
        }

        @Override
        public void rotateCw() {
            trigger(ACTION_ROTATE_CW);
        }

        @Override
        public void nudgePitch(int direction) {
            List<SearchlightModel.PitchStop> stops = this.model.pitch().stops();
            int next = clamp(this.tiltIndex + (direction > 0 ? 1 : -1), 0, stops.size() - 1);
            if (next == this.tiltIndex) {
                return;
            }
            this.tiltIndex = next;
            syncPitchReadout();
            this.tiltDirty = true;
            this.tiltStableTicks = 0;
        }

        private void syncPitchReadout() {
            if (this.pitchReadout != null) {
                this.pitchReadout.setText(new LiteralText(pitchLabel(this.tiltIndex)));
            }
        }

        @Override
        public String pitchText() {
            return pitchLabel(this.tiltIndex);
        }

        private String pitchLabel(int index) {
            List<SearchlightModel.PitchStop> stops = this.model.pitch().stops();
            if (index < 0 || index >= stops.size()) {
                return "0°";
            }
            return degreeLabel(stops.get(index).degrees());
        }

        @Override
        public boolean powerState() {
            return this.lampOn;
        }

        @Override
        public int coneState() {
            return this.coneIndex;
        }

        @Override
        public void setCone(int index) {
            if (index < 0 || index >= CONE_ANGLES.length || index == this.coneIndex) {
                return;
            }
            this.coneIndex = index;
            applyBeamConfig();
        }

        @Override
        public void setRange(float value) {
            int blocks = rangeFromSlider(value);
            if (blocks == this.rangeBlocks) {
                return;
            }
            this.rangeBlocks = blocks;
            applyBeamConfig();
        }

        @Override
        public void setBrightness(float value) {
            int percent = brightnessFromSlider(value);
            if (percent == this.brightnessPercent) {
                return;
            }
            this.brightnessPercent = percent;
            applyLightConfig();
        }

        @Override
        public float rangeValue() {
            return normalizeRange(this.rangeBlocks);
        }

        @Override
        public String rangeText() {
            return this.rangeBlocks + " 格";
        }

        @Override
        public float brightnessValue() {
            return normalizeBrightness(this.brightnessPercent);
        }

        @Override
        public String brightnessText() {
            return this.brightnessPercent + "%";
        }

        @Override
        public void openModHub() {
            flush();
            Minecraft minecraft = Minecraft.getInstance();
            if (minecraft != null) {
                HiOreModHubScreen.open(minecraft.gui.screen());
            }
        }

        @Override
        public void close() {
            this.closeAction.run();
        }

        private void applyBeamConfig() {
            SearchlightCone.setConfig(this.lampPos, this.rangeBlocks, CONE_ANGLES[this.coneIndex],
                    this.brightnessPercent);
            this.beamDirty = true;
            this.beamStableTicks = 0;
        }

        private void applyLightConfig() {
            SearchlightCone.setConfig(this.lampPos, this.rangeBlocks, CONE_ANGLES[this.coneIndex],
                    this.brightnessPercent);
            this.lightDirty = true;
            this.lightStableTicks = 0;
        }

        private void tick() {
            if (this.powerSettleTicks > 0) {
                this.powerSettleTicks--;
            }
            if (this.tiltSettleTicks > 0) {
                this.tiltSettleTicks--;
            }
            if (this.beamSettleTicks > 0) {
                this.beamSettleTicks--;
            }
            if (this.lightSettleTicks > 0) {
                this.lightSettleTicks--;
            }
            if (this.tiltDirty && ++this.tiltStableTicks >= BEAM_DEBOUNCE_TICKS) {
                flushTilt();
            }
            if (this.beamDirty && ++this.beamStableTicks >= BEAM_DEBOUNCE_TICKS) {
                flushBeam();
            }
            if (this.lightDirty && ++this.lightStableTicks >= BEAM_DEBOUNCE_TICKS) {
                flushLight();
            }
            if (++this.refreshTicks >= WORLD_REFRESH_TICKS) {
                this.refreshTicks = 0;
                refreshFromWorld();
            }
        }

        /**
         * 面板打开期间每半秒对一次客户端可见的权威状态：灯罩亮度/俯仰、两条共享总线。
         * 本地正在编辑或刚发出但仍在等服务器回声的字段不读回，避免滑条被旧值抢回；
         * 本地值真正写入总线/灯罩后再按实际状态刷新。注意 {@code refreshAt} 会更新全局光束缓存，
         * 因此任一共享参数尚未落稳时整组延后，不调用它。
         */
        private void refreshFromWorld() {
            Minecraft minecraft = Minecraft.getInstance();
            if (minecraft == null || minecraft.level == null) {
                return;
            }
            Entity box = minecraft.level.getEntity(this.boxEntityId);
            if (box == null) {
                return;
            }
            SearchlightCone.BeamState beam = findBeam(minecraft, box, this.lampPos);
            if (beam == null) {
                return;
            }
            if (this.powerSettleTicks == 0 && beam.on() != this.lampOn) {
                this.lampOn = beam.on();
                syncPowerWidget();
            }
            if (!this.tiltDirty && this.tiltSettleTicks == 0) {
                double pitch = Math.toDegrees(Math.asin(Math.max(-1.0, Math.min(1.0, beam.direction().y))));
                int observedTilt = this.model.pitch().nearestIndex((float) pitch);
                if (observedTilt != this.tiltIndex) {
                    this.tiltIndex = observedTilt;
                    syncPitchReadout();
                }
            }
            if (this.beamDirty || this.beamSettleTicks > 0
                    || this.lightDirty || this.lightSettleTicks > 0) {
                return;
            }
            BeamConfigStore.refreshAt(minecraft.level, this.lampPos);
            BeamConfigStore.BeamConfig config = BeamConfigStore.get(this.lampPos);
            int observedRange = clamp(Math.round(config.range()), (int) RANGE_MIN, (int) RANGE_MAX);
            int observedCone = nearestConeIndex(config.angleDeg());
            int observedBrightness = clamp(Math.round(config.brightness()),
                    (int) BRIGHTNESS_MIN, (int) BRIGHTNESS_MAX);
            this.rangeBlocks = observedRange;
            this.coneIndex = observedCone;
            this.brightnessPercent = observedBrightness;
        }

        private void syncPowerWidget() {
            OreWidget widget = this.page.control("lamp-power");
            if (widget instanceof OreToggle toggle && toggle.isOn() != this.lampOn) {
                toggle.setOn(this.lampOn);
            }
        }

        private void flush() {
            flushTilt();
            flushBeam();
            flushLight();
        }

        private void flushTilt() {
            if (!this.tiltDirty) {
                return;
            }
            this.tiltDirty = false;
            this.tiltStableTicks = 0;
            this.tiltSettleTicks = LOCAL_SETTLE_TICKS;
            List<SearchlightModel.PitchStop> stops = this.model.pitch().stops();
            if (this.tiltIndex >= 0 && this.tiltIndex < stops.size()) {
                send(SearchlightCommands.tilt(this.model, stops.get(this.tiltIndex).degrees()));
            }
        }

        private void flushBeam() {
            if (!this.beamDirty) {
                return;
            }
            this.beamDirty = false;
            this.beamStableTicks = 0;
            this.beamSettleTicks = LOCAL_SETTLE_TICKS;
            int angle = (int) CONE_ANGLES[this.coneIndex];
            for (String command : SearchlightCommands.beam(angle, this.rangeBlocks)) {
                send(command);
            }
        }

        private void flushLight() {
            if (!this.lightDirty) {
                return;
            }
            this.lightDirty = false;
            this.lightStableTicks = 0;
            this.lightSettleTicks = LOCAL_SETTLE_TICKS;
            send(SearchlightCommands.brightness(this.brightnessPercent));
        }

        private void trigger(int action) {
            send(SearchlightCommands.trigger(SearchlightCommands.OBJECTIVE_UI, action));
        }

        private void send(String command) {
            Minecraft minecraft = Minecraft.getInstance();
            if (minecraft == null || minecraft.player == null) {
                return;
            }
            minecraft.player.connection.sendCommand(command);
        }
    }
}
