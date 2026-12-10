package dev.mcoo.lights.client;

import dev.mcoo.lights.McooLightsClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 探照灯「每盏灯的射程 / 张角」客户端缓存 —— 数据来自**服务端共享总线**（D61）。
 *
 * <p>数据包把张角/射程写进**底座交互箱的 {@code CustomName}**（{@code "mcoo_beam <射程> <张角>"}，
 * 见 {@code search_beam_name.mcfunction}），这是原版协议本来就会同步的实体元数据，所以**所有玩家
 * 看到同一份值**；纯原版客户端看不到任何东西（interaction 没有渲染器，名字也不会画出来）。</p>
 *
 * <p>这里只做缓存：渲染每帧按灯的方块坐标查 {@link #get(BlockPos)}（{@code ConcurrentHashMap}，
 * 渲染线程并发读），缓存由客户端 tick 每 {@value #SCAN_INTERVAL_TICKS} tick 扫一次玩家
 * {@value #SCAN_RADIUS} 格内的 interaction 刷新（射程/张角改动很少，1 秒延迟足够；本地改值时面板会
 * 先 {@link #setLocal} 写成乐观值，观感即时）。</p>
 *
 * <p>回收灯时数据包把交互箱一起删掉，同一格重放的新灯箱子没有名字 → 扫描到"无名箱"就把旧条目清掉，
 * 新灯自动回到默认 100 格 / 45°（不再有旧版本地文件那种残留继承问题）。</p>
 */
public final class BeamConfigStore {
    /** 默认射程（格）与张角（外锥全角）。灯上还没有共享值（新灯/旧数据包）时用这套。 */
    public static final float DEFAULT_RANGE = 100.0f;
    public static final float DEFAULT_ANGLE = 45.0f;
    public static final float MIN_RANGE = 10.0f;
    public static final float MAX_RANGE = 200.0f;
    public static final float MIN_ANGLE = 5.0f;
    public static final float MAX_ANGLE = 80.0f;

    /** 共享总线的字符串前缀，与数据包 {@code search_beam_name.mcfunction} 一致。 */
    public static final String BUS_PREFIX = "mcoo_beam";
    private static final BeamConfig DEFAULTS = new BeamConfig(DEFAULT_RANGE, DEFAULT_ANGLE);
    /** 1 秒扫一次玩家周围的总线（光束遮挡是每 0.2s，这里改值频率低得多）。 */
    private static final int SCAN_INTERVAL_TICKS = 20;
    /** 扫描半径与遮挡一致（覆盖 200 格最大射程），超出范围的灯本来就看不到。 */
    private static final double SCAN_RADIUS = MAX_RANGE + 8.0;
    /** 面板打开时找"这一格"的箱子：箱子与灯罩同在灯的方块内，给 1 格余量再按 blockPosition 精确过滤。 */
    private static final double BOX_SEARCH_INFLATE = 1.0;

    /** 每盏灯（方块坐标）一份，渲染线程会并发读，用 ConcurrentHashMap。 */
    private static final Map<Long, BeamConfig> CONFIGS = new ConcurrentHashMap<>();

    private static int tickCounter;
    private static ClientLevel lastLevel;
    private static boolean tickFailureLogged;

    private BeamConfigStore() {
    }

    /** 某盏灯当前的射程/张角；服务端还没给值（或 pos 为空）就是默认值。渲染每帧调用，必须便宜。 */
    public static BeamConfig get(BlockPos lampPos) {
        if (lampPos == null) {
            return DEFAULTS;
        }
        return CONFIGS.getOrDefault(lampPos.asLong(), DEFAULTS);
    }

    /**
     * 面板改值后的**乐观**缓存：让本机光柱立刻按新参数画，不必等下一轮扫描。
     * 真正的权威值仍由数据包写进交互箱；扫描到箱子后会用服务端值覆盖这里。
     */
    public static void setLocal(BlockPos lampPos, float range, float angleDeg) {
        if (lampPos == null) {
            return;
        }
        CONFIGS.put(lampPos.asLong(), clamp(range, angleDeg));
    }

    /** 面板打开时立刻读一次"这一格"的箱子（不等 1 秒扫描），保证面板显示的是最新共享值。 */
    public static void refreshAt(Level level, BlockPos lampPos) {
        if (level == null || lampPos == null) {
            return;
        }
        long key = lampPos.asLong();
        BeamConfig payload = null;
        boolean sawBox = false;
        for (Interaction box : level.getEntitiesOfClass(Interaction.class,
                new AABB(lampPos).inflate(BOX_SEARCH_INFLATE))) {
            if (!lampPos.equals(box.blockPosition())) {
                continue;
            }
            sawBox = true;
            BeamConfig parsed = parse(box.getCustomName());
            if (parsed != null) {
                payload = parsed;
            }
        }
        if (payload != null) {
            CONFIGS.put(key, payload);
        } else if (sawBox) {
            // 箱子在但没有名字 = 新灯（回收重放/修复），旧条目作废，回到默认值。
            CONFIGS.remove(key);
        }
    }

    /** 客户端每 tick 调用（由 MinecraftTickMixin 注入），内部按 1 秒节流。 */
    public static void tick(Minecraft minecraft) {
        if (!RenderSettings.isSearchlightEnabled()) {
            return;
        }
        try {
            tickInternal(minecraft);
        } catch (Throwable throwable) {
            // 缓存刷新是观感增强，绝不能因为一次异常把客户端 tick 打断；同样的错误只记一次。
            if (!tickFailureLogged) {
                tickFailureLogged = true;
                McooLightsClient.LOGGER.warn("探照灯光束共享值扫描 tick 失败（后续相同错误不再记录）", throwable);
            }
        }
    }

    private static void tickInternal(Minecraft minecraft) {
        if (minecraft == null) {
            return;
        }
        ClientLevel level = minecraft.level;
        LocalPlayer player = minecraft.player;
        if (level == null || player == null) {
            lastLevel = null;
            tickCounter = 0;
            CONFIGS.clear();
            return;
        }
        if (level != lastLevel) {
            // 换维度/换服务器：别的维度的共享值作废。
            lastLevel = level;
            tickCounter = 0;
            CONFIGS.clear();
        }
        if (++tickCounter < SCAN_INTERVAL_TICKS) {
            return;
        }
        tickCounter = 0;
        scan(level, player);
    }

    private static void scan(ClientLevel level, LocalPlayer player) {
        List<Interaction> boxes = level.getEntitiesOfClass(Interaction.class,
                new AABB(player.blockPosition()).inflate(SCAN_RADIUS));
        if (boxes.isEmpty()) {
            return;
        }
        Map<Long, BeamConfig> found = new HashMap<>();
        Map<Long, Boolean> seen = new HashMap<>();
        for (Interaction box : boxes) {
            long key = box.blockPosition().asLong();
            seen.put(key, Boolean.TRUE);
            BeamConfig parsed = parse(box.getCustomName());
            if (parsed != null) {
                found.put(key, parsed);
            }
        }
        for (Long key : seen.keySet()) {
            BeamConfig payload = found.get(key);
            if (payload != null) {
                CONFIGS.put(key, payload);
            } else {
                CONFIGS.remove(key);
            }
        }
    }

    /** 解析总线字符串 {@code "mcoo_beam <射程> <张角>"}；不是本模组的名字 / 格式不对就返回 {@code null}。 */
    static BeamConfig parse(Component name) {
        if (name == null) {
            return null;
        }
        String text = name.getString().trim();
        if (!text.startsWith(BUS_PREFIX)) {
            return null;
        }
        String[] parts = text.substring(BUS_PREFIX.length()).trim().split("\\s+");
        if (parts.length != 2) {
            return null;
        }
        try {
            return clamp(Float.parseFloat(parts[0]), Float.parseFloat(parts[1]));
        } catch (NumberFormatException exception) {
            return null;
        }
    }

    private static BeamConfig clamp(float range, float angleDeg) {
        return new BeamConfig(
                Math.max(MIN_RANGE, Math.min(MAX_RANGE, range)),
                Math.max(MIN_ANGLE, Math.min(MAX_ANGLE, angleDeg)));
    }

    /** 每盏灯的光束参数（射程格 / 外锥全角，度）。 */
    public record BeamConfig(float range, float angleDeg) {
    }
}
