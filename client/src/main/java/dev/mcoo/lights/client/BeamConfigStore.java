package dev.mcoo.lights.client;

import dev.mcoo.lights.McooLightsClient;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 探照灯「每盏灯的射程 / 张角」客户端存储 + 残留条目清理。
 *
 * <p>配置按**灯的方块坐标**存 {@code config/mcoo_lights_beam.txt}（每行 {@code x y z 射程 张角}）。
 * 回收灯时数据包只删实体、不会通知客户端，所以条目会一直堆积，同坐标放新灯会继承旧值。
 * 这里用「客户端看得见的灯罩」反查每个条目还有没有主：</p>
 *
 * <ul>
 *   <li><b>面板打开时</b>：校验当前这盏灯，灯罩不在就立即删条目（{@link #validateAt}）；</li>
 *   <li><b>每 3 秒</b>：只扫玩家 64 格内、区块已加载的条目，用灯罩是否还在判断；
 *       连续 {@value #MISS_THRESHOLD} 次找不到才删（区块刚加载 / 实体还没同步时给一次机会）。
 *       远处和未加载区块的条目一律保留，<b>绝不为了校验加载区块</b>；</li>
 *   <li>删除后立即 {@link #save()} 落盘，保留现有 {@link #load()}。</li>
 * </ul>
 *
 * <p>客户端读不到实体 Tag（见 client/AGENTS.md 铁律二），所以"这里还有没有灯罩"用的是
 * {@link SearchlightCone#extract} 的识别条件：黄混凝土 + scale ≈ (0.3125, 0.3125, 0.0625)，
 * 且 {@code blockPosition()} 与条目坐标相等——同一格还有底座/立柱等其它展示实体，不能只看类型。</p>
 */
public final class BeamConfigStore {
    /** 默认射程（格）与张角（外锥全角）。没单独配置过的灯用这套默认值。 */
    public static final float DEFAULT_RANGE = 100.0f;
    public static final float DEFAULT_ANGLE = 45.0f;
    public static final float MIN_RANGE = 10.0f;
    public static final float MAX_RANGE = 200.0f;
    public static final float MIN_ANGLE = 5.0f;
    public static final float MAX_ANGLE = 80.0f;

    private static final BeamConfig DEFAULTS = new BeamConfig(DEFAULT_RANGE, DEFAULT_ANGLE);
    private static final String FILE_NAME = "mcoo_lights_beam.txt";
    /** 3 秒（20 tps）扫一次。 */
    private static final int SCAN_INTERVAL_TICKS = 60;
    /** 只校验玩家周围 64 格内的条目；远处条目等玩家走近再验。 */
    private static final double SCAN_RADIUS = 64.0;
    /** 连续 2 次找不到灯罩才删（一次可能是区块刚加载、实体还没同步）。 */
    private static final int MISS_THRESHOLD = 2;
    /** 灯罩 display 在方块角，包围盒可能为 0；给 1 格余量再按 blockPosition 精确过滤。 */
    private static final double LENS_SEARCH_INFLATE = 1.0;

    /** 每盏灯（方块坐标）一份，只存客户端，不同步。渲染线程会并发读，用 ConcurrentHashMap。 */
    private static final Map<Long, BeamConfig> CONFIGS = new ConcurrentHashMap<>();
    /** 每个条目当前"连续找不到灯罩"的次数；找到 / 离开范围 / 区块未加载时清零。 */
    private static final Map<Long, Integer> MISSES = new ConcurrentHashMap<>();

    private static int tickCounter;
    private static ClientLevel lastLevel;
    private static boolean tickFailureLogged;

    private BeamConfigStore() {
    }

    /** 某盏灯的射程/张角；没配过（或 pos 为空）就是默认值。渲染每帧调用，必须便宜。 */
    public static BeamConfig get(BlockPos lampPos) {
        if (lampPos == null) {
            return DEFAULTS;
        }
        return CONFIGS.getOrDefault(lampPos.asLong(), DEFAULTS);
    }

    /** 面板调参：射程 10..200 格（无极）、张角 5..80°（面板给 15/30/45/60 四档），按灯存并立即落盘。 */
    public static void set(BlockPos lampPos, float range, float angleDeg) {
        if (lampPos == null) {
            return;
        }
        long key = lampPos.asLong();
        CONFIGS.put(key, new BeamConfig(
                Math.max(MIN_RANGE, Math.min(MAX_RANGE, range)),
                Math.max(MIN_ANGLE, Math.min(MAX_ANGLE, angleDeg))));
        MISSES.remove(key);
        save();
    }

    /** 面板打开时校验"当前这盏灯"：灯罩不在就删掉残留条目（否则同坐标重放的新灯会继承旧值）。 */
    public static void validateAt(Level level, BlockPos lampPos) {
        if (level == null || lampPos == null) {
            return;
        }
        long key = lampPos.asLong();
        if (!CONFIGS.containsKey(key)) {
            return;
        }
        // 面板只可能对着已加载区块里的灯打开；万一没加载，不在这里冒险删。
        if (!level.isLoaded(lampPos)) {
            return;
        }
        if (hasLens(level, lampPos)) {
            MISSES.remove(key);
            return;
        }
        if (CONFIGS.remove(key) != null) {
            MISSES.remove(key);
            save();
            McooLightsClient.LOGGER.info("探照灯光束配置：删除 {} 的残留条目（面板打开时未找到灯罩）",
                    lampPos.toShortString());
        }
    }

    /** 客户端每 tick 调用（由 MinecraftTickMixin 注入），内部按 3 秒节流。 */
    public static void tick(Minecraft minecraft) {
        try {
            tickInternal(minecraft);
        } catch (Throwable throwable) {
            // 清理是后台兜底，绝不能因为一次异常把客户端 tick 打断；同样的错误只记一次。
            if (!tickFailureLogged) {
                tickFailureLogged = true;
                McooLightsClient.LOGGER.warn("探照灯光束配置清理 tick 失败（后续相同错误不再记录）", throwable);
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
            return;
        }
        if (level != lastLevel) {
            // 换维度/换服务器：旧维度的缺失计数作废。
            lastLevel = level;
            MISSES.clear();
            tickCounter = 0;
        }
        if (CONFIGS.isEmpty()) {
            return;
        }
        if (++tickCounter < SCAN_INTERVAL_TICKS) {
            return;
        }
        tickCounter = 0;
        scan(level, player);
    }

    private static void scan(ClientLevel level, LocalPlayer player) {
        BlockPos playerPos = player.blockPosition();
        List<Long> stale = new ArrayList<>();
        for (long key : CONFIGS.keySet()) {
            BlockPos pos = BlockPos.of(key);
            if (!isNear(playerPos, pos) || !level.isLoaded(pos)) {
                // 远处/未加载：先保留，也不为校验去加载区块；计数清零避免跨范围累计。
                MISSES.remove(key);
                continue;
            }
            if (hasLens(level, pos)) {
                MISSES.remove(key);
                continue;
            }
            int misses = MISSES.merge(key, 1, Integer::sum);
            if (misses >= MISS_THRESHOLD) {
                stale.add(key);
            }
        }
        if (stale.isEmpty()) {
            return;
        }
        boolean changed = false;
        for (long key : stale) {
            if (CONFIGS.remove(key) != null) {
                MISSES.remove(key);
                changed = true;
                McooLightsClient.LOGGER.info("探照灯光束配置：清理残留条目 {}（连续 {} 次未找到灯罩）",
                        BlockPos.of(key).toShortString(), MISS_THRESHOLD);
            }
        }
        if (changed) {
            save();
        }
    }

    private static boolean isNear(BlockPos playerPos, BlockPos pos) {
        double dx = pos.getX() - playerPos.getX();
        double dy = pos.getY() - playerPos.getY();
        double dz = pos.getZ() - playerPos.getZ();
        return dx * dx + dy * dy + dz * dz <= SCAN_RADIUS * SCAN_RADIUS;
    }

    /** 该方块坐标上还有没有探照灯灯罩（客户端可见特征，见类注释）。 */
    private static boolean hasLens(Level level, BlockPos lampPos) {
        for (Display.BlockDisplay display : level.getEntitiesOfClass(Display.BlockDisplay.class,
                new AABB(lampPos).inflate(LENS_SEARCH_INFLATE))) {
            try {
                if (!lampPos.equals(display.blockPosition())) {
                    continue;
                }
                if (SearchlightCone.extract(display) != null) {
                    return true;
                }
            } catch (Throwable throwable) {
                // 单个实体读失败（同步中断等）不能影响其它条目。
            }
        }
        return false;
    }

    private static Path configFile() {
        return FabricLoader.getInstance().getConfigDir().resolve(FILE_NAME);
    }

    /** 客户端启动时读回上次的每灯配置（格式：每行 "x y z range angle"）。坏行跳过，不影响其它行。 */
    public static synchronized void load() {
        CONFIGS.clear();
        MISSES.clear();
        Path path = configFile();
        if (!Files.isRegularFile(path)) {
            return;
        }
        try {
            int loaded = 0;
            for (String line : Files.readAllLines(path, StandardCharsets.UTF_8)) {
                String[] parts = line.trim().split("\\s+");
                if (parts.length != 5) {
                    continue;
                }
                try {
                    BlockPos pos = new BlockPos(Integer.parseInt(parts[0]), Integer.parseInt(parts[1]),
                            Integer.parseInt(parts[2]));
                    CONFIGS.put(pos.asLong(), new BeamConfig(Float.parseFloat(parts[3]),
                            Float.parseFloat(parts[4])));
                    loaded++;
                } catch (NumberFormatException ignored) {
                    // 坏行跳过
                }
            }
            McooLightsClient.LOGGER.info("探照灯光束配置已读取 {} 盏", loaded);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("探照灯光束配置读取失败", throwable);
        }
    }

    /** 落盘（按坐标排序，方便看文件和比对）。 */
    private static synchronized void save() {
        try {
            List<BlockPos> positions = new ArrayList<>(CONFIGS.size());
            for (long key : CONFIGS.keySet()) {
                positions.add(BlockPos.of(key));
            }
            positions.sort(Comparator.<BlockPos>comparingInt(BlockPos::getX)
                    .thenComparingInt(BlockPos::getY)
                    .thenComparingInt(BlockPos::getZ));
            StringBuilder out = new StringBuilder();
            for (BlockPos pos : positions) {
                BeamConfig config = CONFIGS.get(pos.asLong());
                if (config == null) {
                    continue;
                }
                out.append(pos.getX()).append(' ').append(pos.getY()).append(' ').append(pos.getZ())
                        .append(' ').append(config.range()).append(' ').append(config.angleDeg())
                        .append('\n');
            }
            Files.writeString(configFile(), out.toString(), StandardCharsets.UTF_8);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("探照灯光束配置保存失败", throwable);
        }
    }

    /** 每盏灯的光束参数（射程格 / 外锥全角，度）。 */
    public record BeamConfig(float range, float angleDeg) {
    }
}
