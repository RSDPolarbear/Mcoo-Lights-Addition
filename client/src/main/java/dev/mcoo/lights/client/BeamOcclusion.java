package dev.mcoo.lights.client;

import dev.mcoo.lights.McooLightsClient;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import org.joml.Vector3f;

import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 探照灯光柱的**方块遮挡**：CPU 射线裁剪（客户端 26.12.11，D52）。
 *
 * <p>问题：{@link SearchlightCone} 画的是固定射程（默认 50 格）的锥面，深度测试只保证"不画在墙里"，
 * 锥面会在墙后继续延伸满射程，从墙后/侧面看就像"穿墙"。这里把锥面在**第一个碰撞方块处切断**。</p>
 *
 * <p>算法（每盏灯、每 {@value #UPDATE_INTERVAL_TICKS} tick = 0.2s）：</p>
 * <ol>
 *   <li>取玩家 {@value #LAMP_RADIUS} 格内、开着（{@code brightness >= 10}）的探照灯灯罩；</li>
 *   <li>沿锥面圆周 {@link SearchlightCone#SEGMENTS} 个方向（与渲染锥面共用
 *       {@link SearchlightCone#radials}，所以裁剪点正好落在画出来的锥面上）从灯口做
 *       {@code ClientLevel.clip(ClipContext.Block.COLLIDER, Fluid.NONE)}，取首个碰撞方块的
 *       **轴向长度** {@code L_i = dot(hit - origin, axis)}；没打到就是射程；</li>
 *   <li>缓存 {@code pos → float[32]}（{@link Entry}，数组发布后不再修改，渲染线程只读）；
 *       {@link SearchlightCone#emitCone} 每个扇区用 {@code L_i}，三层共用同一组长度。</li>
 * </ol>
 *
 * <p><b>只算已加载区块、绝不加载区块</b>：只处理 {@code level.isLoaded(pos)} 的灯；
 * 射线程里 {@code getBlockState} 对未加载区块返回空区块（空气），不会触发加载（见
 * {@code ClientChunkCache#getChunk} 的 emptyChunk 分支），所以射线进未加载区就是"没打到"，
 * 该扇区保持满射程——不闪、不卡。</p>
 *
 * <p><b>纯客户端</b>：不发网络包、不加数据包逻辑、服务器零开销。玩家离开 96 格或灯灭后条目会被
 * 清掉（下次靠近/开灯在 0.2s 内重算）；射程/张角在面板改过但还没重算时 {@link #lengthsFor} 返回
 * {@code null}，光柱按新参数满射程画（最多 0.2s）。</p>
 *
 * <p>已知限制（见 {@code client/docs/SEARCHLIGHT-BEAM.md} §2.3）：
 * ① {@code Block.COLLIDER} 只认碰撞方块（水不挡；草丛/花这类无碰撞的不挡）；
 * ② 只采样本锥面外围 32 条射线，锥体内部不开洞、细柱子挡不住整个锥面；
 * ③ 射线从灯口出发，与被采样的锥面母线相差 {@code tan(半角)×0.5} 格（默认约 0.2 格）；</p>
 *
 * <p>调试开关：{@code -Dmcoo.searchlight.occlusion=false} 关闭遮挡（A/B 对比用）。</p>
 */
public final class BeamOcclusion {
    /** 更新间隔：4 tick = 0.2s。墙面变化最多滞后这么久。 */
    private static final int UPDATE_INTERVAL_TICKS = 4;
    /** 只算玩家周围这么多格内的灯（更远的灯保持满射程：视觉上本来就看不清，也不为它花 CPU）。 */
    private static final double LAMP_RADIUS = 96.0;
    /** 射程/张角比较容差：面板写的是 float，没改过时应当完全相等。 */
    private static final float CONFIG_EPSILON = 1.0E-3f;
    /** 方向与轴向的夹角余弦下限；低于它说明方向退化（数学上不会发生）。 */
    private static final double MIN_AXIS_COS = 1.0E-4;

    /** 开发开关：-Dmcoo.searchlight.occlusion=false 关闭遮挡（A/B 对比用）。 */
    private static final boolean ENABLED =
            !"false".equalsIgnoreCase(System.getProperty("mcoo.searchlight.occlusion", "true"));

    /** 每盏灯（方块坐标）一份 32 个扇区的轴向长度；渲染线程并发读。 */
    private static final Map<Long, Entry> CACHE = new ConcurrentHashMap<>();

    private static int tickCounter;
    private static ClientLevel lastLevel;
    private static boolean failureLogged;
    private static boolean announced;

    private BeamOcclusion() {
    }

    /**
     * 渲染线程读：这盏灯当前 32 个扇区的可画长度（轴向格数，已钳到 {@code [0, range]}）。
     * 没有缓存、或缓存的射程/张角与当前配置不符时返回 {@code null}（= 满射程，26.26.0 的老行为）。
     *
     * <p>返回的数组只读：发布后不再修改，所以渲染线程可以安全地共享。</p>
     */
    public static float[] lengthsFor(BlockPos lampPos, BeamConfigStore.BeamConfig config) {
        if (!ENABLED || lampPos == null || config == null) {
            return null;
        }
        Entry entry = CACHE.get(lampPos.asLong());
        if (entry == null) {
            return null;
        }
        if (Math.abs(entry.range() - config.range()) > CONFIG_EPSILON
                || Math.abs(entry.angleDeg() - config.angleDeg()) > CONFIG_EPSILON) {
            return null;
        }
        return entry.lengths();
    }

    /** 客户端每 tick 调用（由 {@code MinecraftTickMixin} 注入），内部按 4 tick 节流。 */
    public static void tick(Minecraft minecraft) {
        if (!ENABLED) {
            return;
        }
        try {
            tickInternal(minecraft);
        } catch (Throwable throwable) {
            // 遮挡是观感增强，绝不能因为一次异常把客户端 tick 打断；同样的错误只记一次。
            if (!failureLogged) {
                failureLogged = true;
                McooLightsClient.LOGGER.warn("探照灯光柱遮挡 tick 失败（后续相同错误不再记录）", throwable);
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
            CACHE.clear();
            return;
        }
        if (level != lastLevel) {
            // 换维度/换服务器：别的维度的命中长度全部作废。
            lastLevel = level;
            tickCounter = 0;
            CACHE.clear();
        }
        if (++tickCounter < UPDATE_INTERVAL_TICKS) {
            return;
        }
        tickCounter = 0;
        update(level, player);
    }

    private static void update(ClientLevel level, LocalPlayer player) {
        List<Display.BlockDisplay> displays = level.getEntitiesOfClass(Display.BlockDisplay.class,
                new AABB(player.blockPosition()).inflate(LAMP_RADIUS));
        Set<Long> nearby = new HashSet<>();
        for (Display.BlockDisplay display : displays) {
            try {
                SearchlightCone.BeamState beam = SearchlightCone.extract(display);
                if (beam == null || !beam.on()) {
                    continue;
                }
                BlockPos pos = beam.pos();
                if (!level.isLoaded(pos)) {
                    // 灯所在的区块都没加载：不冒险算，也不为它加载区块。
                    continue;
                }
                long key = pos.asLong();
                nearby.add(key);
                BeamConfigStore.BeamConfig config = SearchlightCone.configFor(pos);
                CACHE.put(key, new Entry(cast(level, display, beam, config), config.range(), config.angleDeg()));
            } catch (Throwable throwable) {
                // 单盏灯读失败（实体同步中断等）不能影响其它灯，也不能让旧条目被误删。
            }
        }
        // 离开范围的灯（或已经灭了的灯）没有再算的意义：删掉条目 = 恢复满射程，避免拿旧数据乱裁。
        for (Long key : CACHE.keySet()) {
            if (!nearby.contains(key)) {
                CACHE.remove(key);
            }
        }
        if (!announced && !nearby.isEmpty()) {
            announced = true;
            McooLightsClient.LOGGER.info("探照灯光柱方块遮挡已启用：{} 格内每盏灯每 {} tick 做 {} 条射线裁剪",
                    (int) LAMP_RADIUS, UPDATE_INTERVAL_TICKS, SearchlightCone.SEGMENTS);
        }
    }

    /** 对一盏灯做 32 条射线，返回每个扇区的可画轴向长度（格）。 */
    private static float[] cast(ClientLevel level, Display.BlockDisplay display,
                                SearchlightCone.BeamState beam, BeamConfigStore.BeamConfig config) {
        Vector3f axis = new Vector3f(beam.direction()).normalize();
        Vector3f[] radials = SearchlightCone.radials(axis);
        float tanHalf = (float) Math.tan(Math.toRadians(config.angleDeg() * 0.5f));
        float range = config.range();
        // 灯罩实体在方块角，BeamState.origin 是实体局部坐标 → 加上实体位置才是世界坐标。
        Vec3 from = new Vec3(
                display.getX() + beam.origin().x(),
                display.getY() + beam.origin().y(),
                display.getZ() + beam.origin().z());
        float[] lengths = new float[SearchlightCone.SEGMENTS];
        for (int i = 0; i < lengths.length; i++) {
            lengths[i] = castRay(level, from, axis, radials[i], tanHalf, range);
        }
        return lengths;
    }

    private static float castRay(ClientLevel level, Vec3 from, Vector3f axis, Vector3f radial,
                                 float tanHalf, float range) {
        // 锥面母线方向：从灯口出发的这条射线正好和渲染出来的锥面同向（见 SearchlightCone#radials）。
        Vector3f direction = new Vector3f(axis).fma(tanHalf, radial).normalize();
        double axisCos = direction.dot(axis);
        if (axisCos < MIN_AXIS_COS) {
            return range;
        }
        // 轴向走满 range 需要多长的射线；未加载区块里的方块读作空气，所以这里不会加载区块。
        double reach = range / axisCos;
        Vec3 to = from.add(direction.x() * reach, direction.y() * reach, direction.z() * reach);
        BlockHitResult hit = level.clip(new ClipContext(from, to,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
        if (hit.getType() != HitResult.Type.BLOCK) {
            return range;
        }
        double axial = hit.getLocation().distanceTo(from) * axisCos;
        return (float) Math.max(0.0, Math.min(range, axial));
    }

    /** 某盏灯一次采样的结果：32 个扇区的轴向长度 + 生成时的射程/张角（配置变了就作废）。 */
    private record Entry(float[] lengths, float range, float angleDeg) {
    }
}
