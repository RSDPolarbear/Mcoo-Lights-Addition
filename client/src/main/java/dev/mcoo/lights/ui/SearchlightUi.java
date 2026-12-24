package dev.mcoo.lights.ui;

import dev.mcoo.lights.McooLightsClient;
import dev.mcoo.lights.client.SearchlightCone;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.phys.AABB;

/**
 * 探照灯面板入口：HiOre 是可选依赖，**没装**时退回"数据包原生交互"（不弹面板、不报错）。
 *
 * <p>但**装了旧版 HiOre**（低于面板要求）时不再静默跳过：客户端启动阶段直接抛错终止游戏，
 * 并给出"更新 HiOre"的明确提示。原因：旧版（如 26.46.57）没有 {@code OreBox}，面板类根本
 * 加载不了，静默跳过只会表现为"右键没反应"，排查成本很高。</p>
 *
 * <p>HiOre 的 class 版本是 69（Java 25），本模组编译目标是 21，所以屏幕类只能反射实例化，
 * 避免没装 HiOre 的玩家在类加载阶段就炸。</p>
 */
public final class SearchlightUi {
    /** 面板用低层 OreBox/OreButton 拼"一行两个按钮"，需要 HiOre >= 26.52.57。 */
    private static final int[] MIN_HIORE = {26, 52, 57};
    /** 已装 HiOre 的版本号（未装 = null）。 */
    private static final String HIORE_VERSION = detectHioreVersion();
    /** 面板可用（没装 HiOre，或版本够）。 */
    private static final boolean HIORE = HIORE_VERSION != null && versionAtLeast(HIORE_VERSION, MIN_HIORE);
    /** 装了 HiOre 但版本太低 → 启动时直接崩。 */
    private static final boolean HIORE_TOO_OLD = HIORE_VERSION != null && !HIORE;
    private static final float EPS = 1.0e-3f;

    private SearchlightUi() {
    }

    private static String detectHioreVersion() {
        if (!FabricLoader.getInstance().isModLoaded("hiore")) {
            return null;
        }
        return FabricLoader.getInstance().getModContainer("hiore")
                .map(container -> container.getMetadata().getVersion().getFriendlyString())
                .orElse("");
    }

    private static boolean versionAtLeast(String raw, int[] minimum) {
        int[] version = parseVersion(raw);
        for (int i = 0; i < 3; i++) {
            if (version[i] != minimum[i]) {
                return version[i] > minimum[i];
            }
        }
        return true;
    }

    /**
     * 客户端启动时调用：**装了 HiOre 但版本低于面板要求** → 抛异常终止游戏。
     *
     * <p>26.46.57 及更旧的版本没有 {@code OreBox}，面板类无法加载；静默跳过会让玩家只看到
     * "右键没反应"。这里硬失败，日志/崩溃报告里能直接看到要更新 HiOre。没装 HiOre 不触发
     * （面板是可选功能，数据包原生开关照常可用）。</p>
     */
    public static void checkRequirementOrCrash() {
        if (!HIORE_TOO_OLD) {
            return;
        }
        String message = "Mcoo Lights 面板（光束灯控制 / 客户端渲染）需要 HiOre >= " + minVersionText()
                + "，当前安装的是 " + HIORE_VERSION
                + "。请更新 HiOre（或删除 mcoo_lights 客户端模组）。";
        McooLightsClient.LOGGER.error(message);
        throw new IllegalStateException(message);
    }

    private static String minVersionText() {
        return MIN_HIORE[0] + "." + MIN_HIORE[1] + "." + MIN_HIORE[2];
    }

    private static int[] parseVersion(String raw) {
        int[] out = {0, 0, 0};
        String numeric = raw.split("[+-]")[0];
        String[] parts = numeric.split("\\.");
        for (int i = 0; i < 3 && i < parts.length; i++) {
            try {
                out[i] = Integer.parseInt(parts[i].trim());
            } catch (NumberFormatException ignored) {
                out[i] = 0;
            }
        }
        return out;
    }

    public static boolean available() {
        return HIORE;
    }

    /**
     * 只认光束灯家族的交互箱，并且要求同格确实有光束灯灯罩：
     * 旧 1.0× 底座 0.5×0.25（老灯另有灯头 0.5×0.5、后盖 0.375×0.25）；
     * 新小 0.5× 底座 0.25×0.125；新大 1.3× 底座 0.65×0.325（26.36.0 起大灯为移动头模型）。
     *
     * <p><b>尺寸不能单独作为身份</b>：普通机场灯 / PAPI 的通用交互箱也是 0.5×0.5，与老灯灯头箱同尺寸；
     * 只看尺寸会在普通灯上误弹光束灯面板（D72）。同格灯罩用
     * {@link SearchlightCone#extract} 识别（黄混凝土 / 白染色玻璃 + 三档灯罩 scale），只有光束灯家族会命中。
     * 交互箱与灯罩都召唤在方块角，`blockPosition` 一致。</p>
     */
    public static boolean isSearchlightBox(Entity entity) {
        if (!(entity instanceof Interaction)) {
            return false;
        }
        float w = entity.getBbWidth();
        float h = entity.getBbHeight();
        boolean sizeMatch = size(w, 0.5f) && (size(h, 0.25f) || size(h, 0.5f))
                || size(w, 0.375f) && size(h, 0.25f)
                || size(w, 0.25f) && size(h, 0.125f)
                || size(w, 0.65f) && size(h, 0.325f);
        return sizeMatch && hasSearchlightLampInBlock(entity);
    }

    /** 与被点交互箱同格是否真有光束灯灯罩（排除普通灯同尺寸的 0.5×0.5 通用箱）。 */
    private static boolean hasSearchlightLampInBlock(Entity box) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.level == null) {
            return false;
        }
        BlockPos pos = box.blockPosition();
        for (Display.BlockDisplay display : minecraft.level.getEntitiesOfClass(
                Display.BlockDisplay.class, new AABB(pos).inflate(1.0))) {
            if (display.blockPosition().equals(pos)) {
                SearchlightCone.BeamState beam = SearchlightCone.extract(display);
                // 光束灯家族与 26 号激光灯都用同一个光束渲染器/面板；普通灯/PAPI 不会命中。
                if (beam != null) {
                    return true;
                }
            }
        }
        return false;
    }

    /** 单灯面板标题：小/大光束灯按底座箱尺寸区分；旧 1.0× 与老灯保持通用「光束灯控制」。 */
    public static String panelTitle(int boxEntityId) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.level == null) {
            return "光束灯控制";
        }
        Entity entity = minecraft.level.getEntity(boxEntityId);
        if (entity instanceof Interaction) {
            if (hasLaserLampInBlock(entity)) {
                return "激光灯控制";
            }
            float w = entity.getBbWidth();
            float h = entity.getBbHeight();
            if (size(w, 0.25f) && size(h, 0.125f)) {
                return "小光束灯控制";
            }
            if (size(w, 0.65f) && size(h, 0.325f)) {
                return "大光束灯控制";
            }
        }
        return "光束灯控制";
    }

    /** 与被点交互箱同格是否有 26 号激光灯（白色石英灯罩）。 */
    private static boolean hasLaserLampInBlock(Entity box) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.level == null) {
            return false;
        }
        BlockPos pos = box.blockPosition();
        for (Display.BlockDisplay display : minecraft.level.getEntitiesOfClass(
                Display.BlockDisplay.class, new AABB(pos).inflate(1.0))) {
            if (display.blockPosition().equals(pos)) {
                SearchlightCone.BeamState beam = SearchlightCone.extract(display);
                if (beam != null && beam.laser()) {
                    return true;
                }
            }
        }
        return false;
    }

    /** 大光束灯（26.36.0 移动头模型，26.37.0 起俯仰 ±90° 每 15° 共 13 档）的底座箱是 0.65×0.325。 */
    public static boolean isLargeBox(int boxEntityId) {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft == null || minecraft.level == null) {
            return false;
        }
        Entity entity = minecraft.level.getEntity(boxEntityId);
        if (!(entity instanceof Interaction)) {
            return false;
        }
        return size(entity.getBbWidth(), 0.65f) && size(entity.getBbHeight(), 0.325f);
    }

    private static boolean size(float actual, float expected) {
        return Math.abs(actual - expected) < EPS;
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
