package dev.mcoo.lights.client;

import com.mojang.blaze3d.PrimitiveTopology;
import com.mojang.blaze3d.pipeline.BlendFunction;
import com.mojang.blaze3d.pipeline.ColorTargetState;
import com.mojang.blaze3d.pipeline.DepthStencilState;
import com.mojang.blaze3d.pipeline.RenderPipeline;
import com.mojang.blaze3d.platform.CompareOp;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Transformation;
import dev.mcoo.lights.McooLightsClient;
import net.fabricmc.loader.api.FabricLoader;
import dev.mcoo.lights.mixin.RenderPipelinesInvoker;
import dev.mcoo.lights.mixin.RenderTypeInvoker;
import net.minecraft.client.renderer.BindGroupLayouts;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.core.BlockPos;
import net.minecraft.client.renderer.entity.state.BlockDisplayEntityRenderState;
import net.minecraft.client.renderer.entity.state.DisplayEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Brightness;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector3fc;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * 探照灯的客户端锥形光束：从灯口一点向远端张开的"发光锥面"。
 *
 * <p>渲染走**自建无雾管线**：自带的 {@code core/searchlight_beam} 顶点/片元着色器（内容与
 * 原版 {@code core/position_color} 等价：只用 Position + Color，不采样材质、不加光照、不加雾），
 * 管线只绑原版 {@link BindGroupLayouts#MATRICES_PROJECTION}（DynamicTransforms + Projection
 * 同一 bind group，和原版 {@code SUNRISE_SUNSET} / {@code DEBUG_*} 一致），顶点格式
 * {@link DefaultVertexFormat#POSITION_COLOR}、QUADS 拓扑、半透明混合、深度测试开 / 深度写关。</p>
 *
 * <p>两个必须记住的点（2026-12-09 实机踩过）：
 * ① {@code ShaderManager} 只给**登记过**的管线编译 program，所以管线在客户端 init 里用
 * {@link RenderPipelinesInvoker} 登记，且必须早于首次资源重载；
 * ② 26.2 的深度是 **reverse-Z**（{@code DepthStencilState.DEFAULT} = {@code GREATER_THAN_OR_EQUAL}），
 * 深度比较写成 {@code LESS_THAN_OR_EQUAL} 会让整条光束被深度测试丢掉。</p>
 *
 * <p>自建管线创建失败时回退到原来的 {@code entityTranslucent}（有雾/有光照，能看但发灰）。</p>
 *
 * <p>几何：每层是一个"灯口顶点 → 30 格处圆周"的锥面，顶点 alpha 高、圆周 alpha 0，
 * 多层嵌套出"中心亮、边缘淡"的体积感；用 QUADS 的退化四边形提交三角形。</p>
 *
 * <p>识别只用客户端同步数据：灯罩 = 黄混凝土 + scale ≈ (0.3125, 0.3125, 0.0625)，
 * 亮度 ≥ 10 视为开着；方向 = 灯罩 left_rotation 的局部 −Z。</p>
 */
public final class SearchlightCone {
    public static final float LENS_SCALE_X = 0.3125f;
    public static final float LENS_SCALE_Y = 0.3125f;
    public static final float LENS_SCALE_Z = 0.0625f;
    public static final float SCALE_EPSILON = 0.01f;
    public static final int ON_BLOCK_LIGHT = 10;

    private static final int SEGMENTS = 32;
    private static final float BEAM_START = -0.50f;
    /** 没单独配置过的灯用这套默认值（射程格 / 外锥全角）。 */
    public static final float DEFAULT_RANGE = 50.0f;
    public static final float DEFAULT_ANGLE = 45.0f;
    /** 每盏灯按方块位置记一份（射程, 张角），只存客户端，不同步。 */
    private static final Map<Long, BeamConfig> CONFIGS = new ConcurrentHashMap<>();

    /** 某盏灯的射程/张角；没配过就是默认值。 */
    public static BeamConfig configFor(BlockPos lampPos) {
        if (lampPos == null) {
            return new BeamConfig(DEFAULT_RANGE, DEFAULT_ANGLE);
        }
        return CONFIGS.getOrDefault(lampPos.asLong(), new BeamConfig(DEFAULT_RANGE, DEFAULT_ANGLE));
    }

    /** 面板调参：射程 10..100 格（无极）、张角 5..80°（面板给 15/30/45/60 四档），按灯存。 */
    public static void setConfig(BlockPos lampPos, float range, float angleDeg) {
        if (lampPos == null) {
            return;
        }
        float clampedRange = Math.max(10.0f, Math.min(100.0f, range));
        float clampedAngle = Math.max(5.0f, Math.min(80.0f, angleDeg));
        CONFIGS.put(lampPos.asLong(), new BeamConfig(clampedRange, clampedAngle));
        saveConfigs();
    }

    /** 远端圆环半径 = tan(半角) ×（射程 + 顶点后缩量）。 */
    private static float outerRadius(BeamConfig config) {
        return (float) (Math.tan(Math.toRadians(config.angleDeg() * 0.5f))
                * (config.range() + Math.abs(BEAM_START)));
    }

    private static Path configFile() {
        return FabricLoader.getInstance().getConfigDir().resolve("mcoo_lights_beam.txt");
    }

    /** 客户端启动时读回上次的每灯配置（格式：每行 "x y z range angle"）。 */
    public static synchronized void loadConfigs() {
        Path path = configFile();
        if (!Files.isRegularFile(path)) {
            return;
        }
        try {
            for (String line : Files.readAllLines(path, StandardCharsets.UTF_8)) {
                String[] parts = line.trim().split("\\s+");
                if (parts.length != 5) {
                    continue;
                }
                BlockPos pos = new BlockPos(Integer.parseInt(parts[0]), Integer.parseInt(parts[1]),
                        Integer.parseInt(parts[2]));
                CONFIGS.put(pos.asLong(), new BeamConfig(Float.parseFloat(parts[3]),
                        Float.parseFloat(parts[4])));
            }
            McooLightsClient.LOGGER.info("探照灯光束配置已读取 {} 盏", CONFIGS.size());
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("探照灯光束配置读取失败", throwable);
        }
    }

    private static synchronized void saveConfigs() {
        try {
            StringBuilder out = new StringBuilder();
            CONFIGS.forEach((key, config) -> {
                BlockPos pos = BlockPos.of(key);
                out.append(pos.getX()).append(' ').append(pos.getY()).append(' ').append(pos.getZ())
                        .append(' ').append(config.range()).append(' ').append(config.angleDeg())
                        .append('\n');
            });
            Files.writeString(configFile(), out.toString(), StandardCharsets.UTF_8);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("探照灯光束配置保存失败", throwable);
        }
    }

    /** 每层：远端半径系数、灯口 alpha。 */
    private static final float[][] LAYERS = {
            {1.00f, 0.10f},
            {0.88f, 0.11f},
            {0.74f, 0.12f},
    };
    private static final float CULL_PADDING = 4.5f;
    private static final int FULL_BRIGHT = 0xF000F0;

    private static final Identifier CUSTOM_PIPELINE =
            Identifier.fromNamespaceAndPath(McooLightsClient.MOD_ID, "pipeline/searchlight_beam");
    private static final Identifier CUSTOM_SHADER =
            Identifier.fromNamespaceAndPath(McooLightsClient.MOD_ID, "core/searchlight_beam");

    private static final Identifier FLASH_TEXTURE =
            Identifier.fromNamespaceAndPath("minecraft", "textures/particle/flash.png");
    /** 回退：原版实体半透明（有雾/有光照，发灰但一定能画）。 */
    private static final RenderType FALLBACK_TYPE = RenderTypes.entityTranslucent(FLASH_TEXTURE);

    /** 开发开关：-Dmcoo.searchlight.custom=false 强制走 entityTranslucent 回退（A/B 对比用）。 */
    private static final boolean USE_CUSTOM =
            !"false".equalsIgnoreCase(System.getProperty("mcoo.searchlight.custom", "true"));
    /** 开发开关：-Dmcoo.searchlight.alpha=N 把三层灯口 alpha 乘 N（调试可见性用）。 */
    private static final float ALPHA_SCALE = alphaScale();

    private static RenderType customType;
    private static RenderPipeline pipeline;
    private static boolean customTried;
    private static boolean customActive;
    private static boolean announced;

    private static float alphaScale() {
        String raw = System.getProperty("mcoo.searchlight.alpha", "1.0");
        try {
            return Math.max(0.0f, Math.min(16.0f, Float.parseFloat(raw)));
        } catch (NumberFormatException exception) {
            return 1.0f;
        }
    }

    /**
     * 启动时（客户端 init）构建并**登记**无雾管线。
     *
     * <p>登记是必须的：{@code ShaderManager} 只给 {@code RenderPipelines.getStaticPipelines()}
     * 里的管线编译 shader program；运行时临时 build 而不登记的管线，画的时候没有 program，
     * 表现就是"提交了但什么都不显示"。</p>
     */
    public static void registerPipeline() {
        if (!USE_CUSTOM) {
            McooLightsClient.LOGGER.info("探照灯光束：按 -Dmcoo.searchlight.custom=false 保持 entityTranslucent 回退");
            return;
        }
        try {
            pipeline = RenderPipeline.builder()
                    .withLocation(CUSTOM_PIPELINE)
                    .withVertexShader(CUSTOM_SHADER)
                    .withFragmentShader(CUSTOM_SHADER)
                    .withBindGroupLayout(BindGroupLayouts.MATRICES_PROJECTION)
                    .withVertexBinding(0, DefaultVertexFormat.POSITION_COLOR)
                    .withPrimitiveTopology(PrimitiveTopology.QUADS)
                    .withCull(false)
                    // 26.2 用 reverse-Z：DepthStencilState.DEFAULT 就是 GREATER_THAN_OR_EQUAL + 深度写。
                    // 光束半透明不写深度，但比较方向必须是 GREATER（否则整个光束被深度测试丢掉）。
                    .withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false))
                    .withColorTargetState(new ColorTargetState(BlendFunction.TRANSLUCENT))
                    .build();
            RenderPipelinesInvoker.mcoo$register(pipeline);
            McooLightsClient.LOGGER.info(
                    "探照灯自建无雾管线已登记（mcoo_lights:core/searchlight_beam + MATRICES_PROJECTION）");
        } catch (Throwable throwable) {
            pipeline = null;
            McooLightsClient.LOGGER.error("探照灯自建无雾管线登记失败，回退 entityTranslucent", throwable);
        }
    }

    /**
     * 自建无雾管线的 RenderType。首次调用时创建；失败则永久回退 {@link #FALLBACK_TYPE}。
     */
    private static RenderType renderType() {
        if (!customTried) {
            customTried = true;
            if (!USE_CUSTOM || pipeline == null) {
                customActive = false;
                return FALLBACK_TYPE;
            }
            try {
                customType = RenderTypeInvoker.mcoo$create("mcoo_lights_searchlight_beam",
                        RenderSetup.builder(pipeline).createRenderSetup());
                customActive = true;
            } catch (Throwable throwable) {
                McooLightsClient.LOGGER.error("探照灯自建无雾管线创建失败，回退 entityTranslucent", throwable);
                customType = null;
                customActive = false;
            }
        }
        return customType != null ? customType : FALLBACK_TYPE;
    }

    private SearchlightCone() {
    }

    /** 由实体状态算出光束参数（实体局部坐标）；不是灯罩返回 null。 */
    public static BeamState extract(Display display) {
        if (!(display instanceof Display.BlockDisplay blockDisplay))
            return null;
        Display.BlockDisplay.BlockRenderState state = blockDisplay.blockRenderState();
        if (state == null)
            return null;
        BlockState block = state.blockState();
        if (!block.is(Blocks.CONCRETE.yellow()))
            return null;
        Transformation transformation = transformation(display);
        if (transformation == null)
            return null;
        Vector3fc scale = transformation.scale();
        if (Math.abs(scale.x() - LENS_SCALE_X) > SCALE_EPSILON
                || Math.abs(scale.y() - LENS_SCALE_Y) > SCALE_EPSILON
                || Math.abs(scale.z() - LENS_SCALE_Z) > SCALE_EPSILON)
            return null;
        int packed = display.renderState().brightnessOverride();
        boolean on = packed >= 0 && Brightness.unpack(packed).block() >= ON_BLOCK_LIGHT;

        Quaternionf rotation = new Quaternionf(transformation.leftRotation());
        Vector3fc translation = transformation.translation();
        Vector3f half = rotation.transform(new Vector3f(scale).mul(0.5f));
        Vector3f origin = new Vector3f(
                translation.x() + half.x,
                translation.y() + half.y,
                translation.z() + half.z);
        Vector3f direction = rotation.transform(new Vector3f(0.0f, 0.0f, -1.0f)).normalize();
        return new BeamState(origin, direction, on, display.blockPosition());
    }

    /** 灯罩的剔除包围盒扩成整条光束，避免灯在身后时光束被剔除（见 DisplayCullingMixin）。 */
    public static AABB cullingBox(Display display) {
        BeamState beam = extract(display);
        if (beam == null)
            return null;
        BeamConfig config = configFor(display.blockPosition());
        Vector3f start = beam.origin();
        Vector3f end = new Vector3f(start).fma(config.range(), beam.direction());
        // cullingBox 的坐标系是"世界坐标"：extract 给的是实体局部坐标，这里补上实体位置
        double ex = display.getX();
        double ey = display.getY();
        double ez = display.getZ();
        double minX = ex + Math.min(start.x, end.x) - CULL_PADDING - outerRadius(config);
        double minY = ey + Math.min(start.y, end.y) - CULL_PADDING - outerRadius(config);
        double minZ = ez + Math.min(start.z, end.z) - CULL_PADDING - outerRadius(config);
        double maxX = ex + Math.max(start.x, end.x) + CULL_PADDING + outerRadius(config);
        double maxY = ey + Math.max(start.y, end.y) + CULL_PADDING + outerRadius(config);
        double maxZ = ez + Math.max(start.z, end.z) + CULL_PADDING + outerRadius(config);
        return new AABB(minX, minY, minZ, maxX, maxY, maxZ);
    }

    public static void submit(DisplayEntityRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        if (!(state instanceof BlockDisplayEntityRenderState))
            return;
        if (!(state instanceof BeamCarrier carrier))
            return;
        BeamState beam = carrier.mcoo$beamState();
        if (beam == null || !beam.on())
            return;
        try {
            collector.submitCustomGeometry(poseStack, renderType(),
                    (pose, consumer) -> emitCone(pose, consumer, beam));
            if (!announced) {
                announced = true;
                McooLightsClient.LOGGER.info("探照灯锥形光束已绘制（{}）",
                        customActive ? "自建无雾 position_color 管线" : "entityTranslucent 回退");
            }
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.error("探照灯光束提交失败", throwable);
        }
    }

    private static void emitCone(PoseStack.Pose pose, VertexConsumer consumer, BeamState beam) {
        Vector3f direction = new Vector3f(beam.direction());
        Vector3f up = Math.abs(direction.y) > 0.9f ? new Vector3f(1.0f, 0.0f, 0.0f) : new Vector3f(0.0f, 1.0f, 0.0f);
        Vector3f side = new Vector3f(direction).cross(up).normalize();
        Vector3f side2 = new Vector3f(direction).cross(side).normalize();
        Vector3f apex = new Vector3f(beam.origin()).fma(BEAM_START, direction);
        BeamConfig config = configFor(beam.pos());
        Vector3f rimCenter = new Vector3f(beam.origin()).fma(config.range(), direction);

        for (float[] layer : LAYERS) {
            float radius = outerRadius(config) * layer[0];
            float apexAlpha = Math.min(1.0f, layer[1] * ALPHA_SCALE);
            Vector3f prev = null;
            for (int i = 0; i <= SEGMENTS; i++) {
                double angle = Math.PI * 2.0 * i / SEGMENTS;
                Vector3f radial = new Vector3f(side).mul((float) Math.cos(angle))
                        .fma((float) Math.sin(angle), side2);
                Vector3f rim = new Vector3f(rimCenter).fma(radius, radial);
                if (prev != null) {
                    // 退化四边形：三角形 (apex, apex, prev) 不可见，另一三角形 (apex, prev, rim) 可见
                    vertex(consumer, pose, apex, direction, apexAlpha);
                    vertex(consumer, pose, apex, direction, apexAlpha);
                    vertex(consumer, pose, prev, direction, 0.0f);
                    vertex(consumer, pose, rim, direction, 0.0f);
                }
                prev = rim;
            }
        }
    }

    private static void vertex(VertexConsumer consumer, PoseStack.Pose pose, Vector3f p, Vector3f normal,
                               float alpha) {
        VertexConsumer vertex = consumer.addVertex(pose, p.x, p.y, p.z)
                .setColor(1.0f, 1.0f, 1.0f, Math.max(0.0f, Math.min(1.0f, alpha)));
        if (!customActive) {
            // 回退的 entityTranslucent 需要 UV / overlay / 光照 / 法线；自建管线只有 Position + Color，
            // 多写的属性会被 BufferBuilder 当成不存在而跳过（这里直接不写，省一次判空）。
            vertex.setUv(0.5f, 0.5f)
                    .setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(FULL_BRIGHT)
                    .setNormal(pose, normal.x, normal.y, normal.z);
        }
    }

    private static Transformation transformation(Display display) {
        try {
            return display.renderState().transformation().get(1.0f);
        } catch (RuntimeException exception) {
            return null;
        }
    }

    /** 实体局部坐标下的光束参数。 */
    /** 每盏灯的光束参数（射程格 / 外锥全角）。 */
    public record BeamConfig(float range, float angleDeg) {
    }

    public record BeamState(Vector3f origin, Vector3f direction, boolean on, BlockPos pos) {
    }

    /** 由 {@code DisplayEntityRenderStateMixin} 实现，用来把 extract 结果带到 submit。 */
    public interface BeamCarrier {
        BeamState mcoo$beamState();

        void mcoo$setBeamState(BeamState state);
    }
}
