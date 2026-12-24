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
 * <p>几何：每层是一个"灯口顶点 → 射程处圆周"的锥面，顶点 alpha 高、圆周 alpha 0，
 * 多层嵌套出"中心亮、边缘淡"的体积感；用 QUADS 的退化四边形提交三角形。
 * 圆周每段的长度各自可裁剪（由 {@link BeamOcclusion} 做方块遮挡裁剪，见该类），
 * 段数由 L 键面板「探照灯 → 光束精度」决定（{@link RenderSettings#SEGMENT_OPTIONS}，默认 32）：
 * 没有遮挡数据时每段都走满射程；穿过玻璃的扇区还会按玻璃交界面切成几段、后段乘上玻璃的染色。</p>
 *
 * <p>识别只用客户端同步数据：灯罩 = 黄混凝土（旧 1.0× / 小 0.5×）或白染色玻璃 / 白混凝土
 * （大光束灯 1.3× 移动头）+ 三种模型缩放之一（基准 scale = (0.3125, 0.3125, 0.0625)），
 * 亮度 ≥ 10 视为开着；方向 = 灯罩 left_rotation 的局部 −Z。</p>
 *
 * <p>光影兼容：Iris 正在用 shaderpack 时，自建管线不在 shaderpack 的 program 映射里（日志报
 * “Missing program mcoo_lights:pipeline/searchlight_beam in override list”），画面表现为光束
 * 不画 / 画成怪异半透明块。此时自动改用原版 {@code entity_translucent_emissive}（自发光、
 * shaderpack 认识）并跳过阴影 pass（见 {@link IrisCompat}）；没开光影仍走自建无雾管线。</p>
 */
public final class SearchlightCone {
    public static final float LENS_SCALE_X = 0.3125f;
    public static final float LENS_SCALE_Y = 0.3125f;
    public static final float LENS_SCALE_Z = 0.0625f;
    public static final float SCALE_EPSILON = 0.01f;
    /** 25 号光束灯家族的三种整体缩放：旧光束灯 1.0× / 小光束灯 0.5× / 大光束灯 1.3×。 */
    private static final float[] MODEL_SCALES = {1.0f, 0.5f, 1.3f};
    /**
     * 26 号激光灯（纸名「激光灯」，26.41.0 独立外观）的灯罩：白色石英小灯孔
     * （0.125×0.125×0.0625）；客户端用「quartz_block + 这个小灯孔 scale」区分它和光束灯的白玻璃灯罩。
     * 光束是**无张角、1 像素粗的白色平行光**（宽 0.0625 格），不是锥面。
     */
    // 26.41.0 起激光灯是独立外观：扁灯箱 + 小石英灯孔（0.125×0.125×0.0625）。
    private static final float LASER_LENS_SCALE_X = 0.125f;
    private static final float LASER_LENS_SCALE_Y = 0.125f;
    private static final float LASER_LENS_SCALE_Z = 0.0625f;
    private static final float LASER_MODEL_SCALE = 1.3f;
    /** 平行光束横截面边长 = 1 个 Minecraft 像素（1/16 格）。 */
    private static final float LASER_WIDTH = 0.0625f;
    private static final float LASER_HALF_WIDTH = LASER_WIDTH * 0.5f;
    private static final float LASER_ALPHA = 0.85f;
    private static final int LASER_COLOR = 0xFFFFFF;
    public static final int ON_BLOCK_LIGHT = 10;

    /**
     * 锥面圆周分段数 = 遮挡射线数。**运行时可变**（L 键面板「探照灯 → 光束精度」，六档
     * {@link RenderSettings#SEGMENT_OPTIONS}，默认 32）：渲染和射线都读这个值，必须一致，
     * 否则裁剪点对不上画出来的扇区。
     */
    public static int segments() {
        return RenderSettings.segments();
    }
    /** 旧 1.0× 模型的锥面顶点在灯罩中心后方 0.5 格；小灯按模型缩放同步缩放。 */
    private static final float BEAM_BACK = 0.50f;
    /**
     * 大光束灯（26.36.0 移动头）灯罩内嵌更深，顶点后缩改成 0.32×模型缩放，
     * 让锥面顶点落在灯箱体内部，避免从背面看到光束光源。
     */
    private static final float BEAM_BACK_LARGE = 0.32f;

    private static float beamBack(float modelScale) {
        return modelScale > 1.0f ? BEAM_BACK_LARGE : BEAM_BACK;
    }

    /** 某盏灯的射程/张角；服务端还没给值就是默认值（共享总线缓存见 {@link BeamConfigStore}）。 */
    public static BeamConfigStore.BeamConfig configFor(BlockPos lampPos) {
        return BeamConfigStore.get(lampPos);
    }

    /**
     * 这束光实际使用的参数：光束灯读同格的共享总线（{@link BeamConfigStore}），
     * 激光灯（26 号）用固定细光束参数（100 格 / 0.8° / 100%）。
     */
    public static BeamConfigStore.BeamConfig effectiveConfig(BeamState beam) {
        if (!beam.laser()) {
            return configFor(beam.pos());
        }
        BeamConfigStore.BeamConfig base = configFor(beam.pos());
        // 激光灯没有张角；射程/亮度仍沿用同格共享总线（面板里只有射程/亮度两行可调）。
        return new BeamConfigStore.BeamConfig(base.range(), 0.0f, base.brightness());
    }

    /**
     * 面板调参后的乐观写入（射程 10..200 格、张角 5..80°、亮度 10..150%）：本机光柱立刻按新值画，
     * 权威值仍由数据包写进交互箱 {@code CustomName}（见 {@link BeamConfigStore}、D61/D63）。
     */
    public static void setConfig(BlockPos lampPos, float range, float angleDeg, float brightness) {
        BeamConfigStore.setLocal(lampPos, range, angleDeg, brightness);
    }

    /** 光源顶点相对灯罩中心的轴向后缩量：光束灯在灯罩后方，激光灯从灯罩中心直接射出。 */
    private static float backOffset(BeamState beam) {
        return beam.laser() ? 0.0f : beamBack(beam.modelScale()) * beam.modelScale();
    }

    /** 轴向长度 {@code axialLength} 处的锥面半径 = tan(半角) ×（长度 + 顶点后缩量）。 */
    static float radiusAt(BeamConfigStore.BeamConfig config, float axialLength, float backOffset) {
        return (float) (Math.tan(Math.toRadians(config.angleDeg() * 0.5f))
                * (axialLength + backOffset));
    }

    /** 远端圆环半径 = tan(半角) ×（射程 + 顶点后缩量）；旧/小灯与 26.26.0 的几何一致。 */
    private static float outerRadius(BeamConfigStore.BeamConfig config, BeamState beam) {
        return radiusAt(config, config.range(), backOffset(beam));
    }

    /**
     * 锥面圆周的 {@link #segments()} 个径向单位向量（{@code radial[i] = side·cosθ + side2·sinθ}）。
     *
     * <p>渲染的 rim 和 {@link BeamOcclusion} 的射线方向用的是**同一组**径向，所以每条射线都精确
     * 落在画出来的锥面母线上：改了段数/角度起点/旋转方向，遮挡会跟着对齐，不用两边各改一遍。</p>
     */
    static Vector3f[] radials(Vector3f direction) {
        int segments = segments();
        Vector3f axis = new Vector3f(direction).normalize();
        Vector3f up = Math.abs(axis.y) > 0.9f ? new Vector3f(1.0f, 0.0f, 0.0f) : new Vector3f(0.0f, 1.0f, 0.0f);
        Vector3f side = new Vector3f(axis).cross(up).normalize();
        Vector3f side2 = new Vector3f(axis).cross(side).normalize();
        Vector3f[] radials = new Vector3f[segments];
        for (int i = 0; i < segments; i++) {
            double angle = Math.PI * 2.0 * i / segments;
            radials[i] = new Vector3f(side).mul((float) Math.cos(angle))
                    .fma((float) Math.sin(angle), side2);
        }
        return radials;
    }

    /** 每层：远端半径系数、灯口 alpha。 */
    private static final float[][] LAYERS = {
            {1.00f, 0.10f},
            {0.88f, 0.11f},
            {0.74f, 0.12f},
    };
    /** 激光颜色：白（0xFFFFFF）；过染色玻璃时按现有规则相乘。 */
    /** 没有遮挡数据（或该扇区没有玻璃）时用的空交界面、纯白颜色。 */
    private static final float[] NO_CROSSINGS = new float[0];
    private static final int[] WHITE_ONLY = {BeamOcclusion.WHITE};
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
    /**
     * 光影兼容：Iris 开了 shaderpack 时自建管线没有 program，改用原版
     * {@code entity_translucent_emissive}（自发光、不吃光照；shaderpack 认识这条管线，
     * Complementary 之类的包还会给它 bloom）。顶点格式与 entityTranslucent 相同。
     */
    private static final RenderType SHADER_SAFE_TYPE = RenderTypes.entityTranslucentEmissive(FLASH_TEXTURE, false);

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
    /** 光影回退提示只打一次，避免切光影时刷日志。 */
    private static boolean shaderFallbackAnnounced;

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
     * 光束 RenderType。三种情况：
     * ① Iris 正在用 shaderpack → {@link #SHADER_SAFE_TYPE}（自建管线不被 shaderpack 支持）；
     * ② 没开光影 → 自建无雾管线（首次调用时创建，失败永久回退 entityTranslucent）；
     * ③ 自建管线不可用 → {@link #FALLBACK_TYPE}。
     *
     * <p>每帧都判断，所以运行中开关光影能立即切换；{@link #customActive} 决定顶点要不要写
     * UV/overlay/光照/法线，必须和返回的 RenderType 一致。</p>
     */
    private static RenderType renderType() {
        if (IrisCompat.shadersActive()) {
            customActive = false;
            announceShaderFallback();
            return SHADER_SAFE_TYPE;
        }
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
        } else {
            customActive = customType != null;
        }
        return customType != null ? customType : FALLBACK_TYPE;
    }

    private static void announceShaderFallback() {
        if (!shaderFallbackAnnounced) {
            shaderFallbackAnnounced = true;
            McooLightsClient.LOGGER.info(
                    "探照灯光束：检测到 Iris 光影，改用原版自发光半透明 RenderType（自建管线不兼容 shaderpack）");
        }
    }

    private SearchlightCone() {
    }

    /** 由实体状态算出光束参数（实体局部坐标）；不是灯罩返回 null。 */
    public static BeamState extract(Display display) {
        if (!(display instanceof Display.BlockDisplay blockDisplay))
            return null;
        // tick 路径（残留清理）可能在实体刚同步、首帧渲染还没跑时调用，renderState 可能还没建好。
        Display.RenderState renderState = display.renderState();
        if (renderState == null)
            return null;
        Display.BlockDisplay.BlockRenderState state = blockDisplay.blockRenderState();
        if (state == null)
            return null;
        Transformation transformation = transformation(renderState);
        if (transformation == null)
            return null;
        Vector3fc scale = transformation.scale();
        BlockState block = state.blockState();
        boolean laser = isLaserLens(block, scale);
        float modelScale = laser ? LASER_MODEL_SCALE : modelScaleOf(scale);
        if (modelScale == 0.0f && !laser)
            return null;
        boolean yellow = block.is(Blocks.CONCRETE.yellow());
        // 大光束灯（26.36.0 移动头模型）灯罩用白染色玻璃；白混凝土是同一版旧材质，保留兼容。
        // 两者都只认 1.3× 这一档，避免误认其它白灯。
        boolean whiteLarge = (block.is(Blocks.STAINED_GLASS.white()) || block.is(Blocks.CONCRETE.white()))
                && modelScale > 1.0f;
        if (!yellow && !whiteLarge && !laser)
            return null;
        int packed = renderState.brightnessOverride();
        boolean on = packed >= 0 && Brightness.unpack(packed).block() >= ON_BLOCK_LIGHT;

        Quaternionf rotation = new Quaternionf(transformation.leftRotation());
        Vector3fc translation = transformation.translation();
        Vector3f half = rotation.transform(new Vector3f(scale).mul(0.5f));
        Vector3f origin = new Vector3f(
                translation.x() + half.x,
                translation.y() + half.y,
                translation.z() + half.z);
        Vector3f direction = rotation.transform(new Vector3f(0.0f, 0.0f, -1.0f)).normalize();
        return new BeamState(origin, direction, on, display.blockPosition(), modelScale, laser);
    }

    /** 26 号激光灯灯罩：白色石英 + 小灯孔 scale (0.125, 0.125, 0.0625)。 */
    private static boolean isLaserLens(BlockState block, Vector3fc scale) {
        return block.is(Blocks.QUARTZ_BLOCK)
                && Math.abs(scale.x() - LASER_LENS_SCALE_X) <= SCALE_EPSILON
                && Math.abs(scale.y() - LASER_LENS_SCALE_Y) <= SCALE_EPSILON
                && Math.abs(scale.z() - LASER_LENS_SCALE_Z) <= SCALE_EPSILON;
    }

    /** 灯罩 scale → 模型整体缩放（1.0× / 0.5× / 1.3×）；不是光束灯返回 0。 */
    private static float modelScaleOf(Vector3fc scale) {
        for (float modelScale : MODEL_SCALES) {
            if (Math.abs(scale.x() - LENS_SCALE_X * modelScale) <= SCALE_EPSILON
                    && Math.abs(scale.y() - LENS_SCALE_Y * modelScale) <= SCALE_EPSILON
                    && Math.abs(scale.z() - LENS_SCALE_Z * modelScale) <= SCALE_EPSILON) {
                return modelScale;
            }
        }
        return 0.0f;
    }

    /** 灯罩的剔除包围盒扩成整条光束，避免灯在身后时光束被剔除（见 DisplayCullingMixin）。
     *  L 键面板「探照灯」关掉时不扩（不画光束，也就没必要多渲染这盏灯）。 */
    public static AABB cullingBox(Display display) {
        if (!RenderSettings.isSearchlightEnabled())
            return null;
        BeamState beam = extract(display);
        if (beam == null)
            return null;
        BeamConfigStore.BeamConfig config = effectiveConfig(beam);
        Vector3f start = beam.origin();
        Vector3f end = new Vector3f(start).fma(config.range(), beam.direction());
        // cullingBox 的坐标系是"世界坐标"：extract 给的是实体局部坐标，这里补上实体位置
        double ex = display.getX();
        double ey = display.getY();
        double ez = display.getZ();
        float radius = outerRadius(config, beam);
        double minX = ex + Math.min(start.x, end.x) - CULL_PADDING - radius;
        double minY = ey + Math.min(start.y, end.y) - CULL_PADDING - radius;
        double minZ = ez + Math.min(start.z, end.z) - CULL_PADDING - radius;
        double maxX = ex + Math.max(start.x, end.x) + CULL_PADDING + radius;
        double maxY = ey + Math.max(start.y, end.y) + CULL_PADDING + radius;
        double maxZ = ez + Math.max(start.z, end.z) + CULL_PADDING + radius;
        return new AABB(minX, minY, minZ, maxX, maxY, maxZ);
    }

    public static void submit(DisplayEntityRenderState state, PoseStack poseStack, SubmitNodeCollector collector) {
        if (!RenderSettings.isSearchlightEnabled())
            return;
        if (!(state instanceof BlockDisplayEntityRenderState))
            return;
        if (!(state instanceof BeamCarrier carrier))
            return;
        // Iris 的阴影贴图 pass 不画光束：既避免"自建管线没有 program"的报错，也避免巨大的锥面投影。
        if (IrisCompat.shadowPass())
            return;
        BeamState beam = carrier.mcoo$beamState();
        if (beam == null || !beam.on())
            return;
        try {
            if (beam.laser()) {
                collector.submitCustomGeometry(poseStack, renderType(),
                        (pose, consumer) -> emitLaser(pose, consumer, beam));
            } else {
                collector.submitCustomGeometry(poseStack, renderType(),
                        (pose, consumer) -> emitCone(pose, consumer, beam));
            }
            if (!announced) {
                announced = true;
                McooLightsClient.LOGGER.info("探照灯锥形光束已绘制（{}）",
                        customActive ? "自建无雾 position_color 管线"
                                : IrisCompat.shadersActive() ? "光影兼容：原版自发光半透明" : "entityTranslucent 回退");
            }
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.error("探照灯光束提交失败", throwable);
        }
    }

    private static void emitCone(PoseStack.Pose pose, VertexConsumer consumer, BeamState beam) {
        Vector3f direction = new Vector3f(beam.direction());
        BeamConfigStore.BeamConfig config = effectiveConfig(beam);
        // 方块遮挡 + 玻璃透光/染色：N 个扇区的裁剪结果，由 BeamOcclusion 每 4 tick 算一次；
        // null = 满射程的白色光柱（26.26.0 的老行为）。
        BeamOcclusion.Sector[] sectors = BeamOcclusion.sectorsFor(beam.pos(), config);
        Vector3f[] radials = radials(direction);
        int segments = radials.length;
        float range = config.range();
        float tanHalf = (float) Math.tan(Math.toRadians(config.angleDeg() * 0.5f));
        float beamStart = -backOffset(beam);
        // 亮度是全服共享的每灯参数（D63）：直接乘在灯口 alpha 上，10..150%（100 = 原效果）。
        float brightness = config.brightness() / 100.0f;
        if (brightness <= 0.0f || Float.isNaN(brightness)) {
            return;
        }

        for (float[] layer : LAYERS) {
            float layerFactor = layer[0];
            float apexAlpha = Math.min(1.0f, layer[1] * ALPHA_SCALE * brightness);
            for (int i = 0; i < segments; i++) {
                BeamOcclusion.Sector sector = sectors == null ? null : sectors[i];
                float cut = sector == null ? range : sector.length();
                if (cut <= beamStart) {
                    continue;
                }
                // 这个扇区的凸面按玻璃交界面切成几段：玻璃前白色，过后乘上玻璃颜色。
                float[] crossings = sector == null ? NO_CROSSINGS : sector.crossings();
                int[] colors = sector == null ? WHITE_ONLY : sector.colors();
                Vector3f right = radials[i];
                Vector3f left = radials[(i + segments - 1) % segments];
                float t0 = beamStart;
                for (int k = 0; k < colors.length; k++) {
                    float t1 = k < crossings.length ? crossings[k] : cut;
                    if (t1 > t0) {
                        band(consumer, pose, beam.origin(), direction, right, left, tanHalf, layerFactor,
                                apexAlpha, cut, t0, t1, beamStart, colors[k]);
                        t0 = t1;
                    }
                }
            }
        }
    }

    /**
     * 26 号激光灯：无张角、1 像素粗的平行光束。
     *
     * <p>不是锥面：用 4 个侧面拼成横截面 0.0625×0.0625 格的细方柱，从灯罩前表面沿方向延伸到
     * 共享射程；遮挡/玻璃交界面/染色读 {@link BeamOcclusion} 的单射线结果（激光灯的
     * {@link BeamOcclusion} 路径只做 1 条沿轴射线，不再按锥面扇区采样）。</p>
     */
    private static void emitLaser(PoseStack.Pose pose, VertexConsumer consumer, BeamState beam) {
        BeamConfigStore.BeamConfig config = effectiveConfig(beam);
        BeamOcclusion.Sector[] sectors = BeamOcclusion.sectorsFor(beam.pos(), config);
        BeamOcclusion.Sector sector = sectors == null || sectors.length == 0 ? null : sectors[0];
        float range = config.range();
        float cut = sector == null ? range : sector.length();
        float brightness = config.brightness() / 100.0f;
        float start = LASER_LENS_SCALE_Z * 0.5f;
        if (cut <= start || brightness <= 0.0f || Float.isNaN(brightness)) {
            return;
        }
        float alpha = Math.min(1.0f, LASER_ALPHA * ALPHA_SCALE * brightness);
        Vector3f axis = new Vector3f(beam.direction()).normalize();
        Vector3f up = Math.abs(axis.y) > 0.9f ? new Vector3f(1.0f, 0.0f, 0.0f) : new Vector3f(0.0f, 1.0f, 0.0f);
        Vector3f side = new Vector3f(axis).cross(up).normalize();
        Vector3f side2 = new Vector3f(axis).cross(side).normalize();
        float[] crossings = sector == null ? NO_CROSSINGS : sector.crossings();
        int[] colors = sector == null ? WHITE_ONLY : sector.colors();
        float t0 = start;
        for (int k = 0; k < colors.length; k++) {
            float t1 = k < crossings.length ? crossings[k] : cut;
            if (t1 > t0) {
                prism(consumer, pose, beam.origin(), axis, side, side2, t0, t1, alpha,
                        multiplyColor(colors[k], LASER_COLOR));
                t0 = t1;
            }
        }
    }

    private static void prism(VertexConsumer consumer, PoseStack.Pose pose, Vector3f origin, Vector3f axis,
                              Vector3f side, Vector3f side2, float t0, float t1, float alpha, int rgb) {
        Vector3f a0 = corner(origin, axis, side, side2, t0, 1f, 1f);
        Vector3f b0 = corner(origin, axis, side, side2, t0, 1f, -1f);
        Vector3f c0 = corner(origin, axis, side, side2, t0, -1f, -1f);
        Vector3f d0 = corner(origin, axis, side, side2, t0, -1f, 1f);
        Vector3f a1 = corner(origin, axis, side, side2, t1, 1f, 1f);
        Vector3f b1 = corner(origin, axis, side, side2, t1, 1f, -1f);
        Vector3f c1 = corner(origin, axis, side, side2, t1, -1f, -1f);
        Vector3f d1 = corner(origin, axis, side, side2, t1, -1f, 1f);
        Vector3f negativeSide = new Vector3f(side).negate();
        Vector3f negativeSide2 = new Vector3f(side2).negate();
        quad(consumer, pose, a0, b0, b1, a1, side, rgb, alpha);
        quad(consumer, pose, b0, c0, c1, b1, side2, rgb, alpha);
        quad(consumer, pose, c0, d0, d1, c1, negativeSide, rgb, alpha);
        quad(consumer, pose, d0, a0, a1, d1, negativeSide2, rgb, alpha);
    }

    private static Vector3f corner(Vector3f origin, Vector3f axis, Vector3f side, Vector3f side2,
                                   float t, float sideSign, float side2Sign) {
        return new Vector3f(origin)
                .fma(t, axis)
                .fma(LASER_HALF_WIDTH * sideSign, side)
                .fma(LASER_HALF_WIDTH * side2Sign, side2);
    }

    private static void quad(VertexConsumer consumer, PoseStack.Pose pose,
                             Vector3f a, Vector3f b, Vector3f c, Vector3f d,
                             Vector3f normal, int rgb, float alpha) {
        vertex(consumer, pose, a, normal, rgb, alpha);
        vertex(consumer, pose, b, normal, rgb, alpha);
        vertex(consumer, pose, c, normal, rgb, alpha);
        vertex(consumer, pose, d, normal, rgb, alpha);
    }

    /** 两个 0xRRGGBB 颜色逐通道相乘；白光（0xFFFFFF）与任何色相乘不变。 */
    private static int multiplyColor(int a, int b) {
        int r = ((a >> 16) & 0xFF) * ((b >> 16) & 0xFF) / 255;
        int g = ((a >> 8) & 0xFF) * ((b >> 8) & 0xFF) / 255;
        int bl = (a & 0xFF) * (b & 0xFF) / 255;
        return (r << 16) | (g << 8) | bl;
    }

    /** 锥面上的一个轴向区间（t0→t1）在角度 left→right 之间的一小片；t = 顶点后缩量时收敛到灯口顶点。 */
    private static void band(VertexConsumer consumer, PoseStack.Pose pose, Vector3f origin, Vector3f axis,
                             Vector3f right, Vector3f left, float tanHalf, float layerFactor,
                             float apexAlpha, float cut, float t0, float t1, float beamStart, int rgb) {
        float alpha0 = alphaAt(apexAlpha, cut, t0, beamStart);
        float alpha1 = alphaAt(apexAlpha, cut, t1, beamStart);
        vertex(consumer, pose, conePoint(origin, axis, right, tanHalf, layerFactor, t0, beamStart),
                axis, rgb, alpha0);
        vertex(consumer, pose, conePoint(origin, axis, left, tanHalf, layerFactor, t0, beamStart),
                axis, rgb, alpha0);
        vertex(consumer, pose, conePoint(origin, axis, left, tanHalf, layerFactor, t1, beamStart),
                axis, rgb, alpha1);
        vertex(consumer, pose, conePoint(origin, axis, right, tanHalf, layerFactor, t1, beamStart),
                axis, rgb, alpha1);
    }

    /** 轴向长度 axial 处的锥面点：origin + axis*t + radial*tan(半角)*(t+顶点后缩量)*层系数。 */
    private static Vector3f conePoint(Vector3f origin, Vector3f axis, Vector3f radial,
                                      float tanHalf, float layerFactor, float axial, float beamStart) {
        float radius = tanHalf * (axial - beamStart) * layerFactor;
        return new Vector3f(origin).fma(axial, axis).fma(radius, radial);
    }

    /** 灯口 alpha 到该扇区末端 0 的线性衰减（和 26.26.0 的单三角形插值一致）。 */
    private static float alphaAt(float apexAlpha, float cut, float axial, float beamStart) {
        float alpha = apexAlpha * (cut - axial) / (cut - beamStart);
        return Math.max(0.0f, Math.min(1.0f, alpha));
    }

    private static void vertex(VertexConsumer consumer, PoseStack.Pose pose, Vector3f p, Vector3f normal,
                               int rgb, float alpha) {
        VertexConsumer vertex = consumer.addVertex(pose, p.x, p.y, p.z)
                .setColor(((rgb >> 16) & 0xFF) / 255.0f, ((rgb >> 8) & 0xFF) / 255.0f,
                        (rgb & 0xFF) / 255.0f, Math.max(0.0f, Math.min(1.0f, alpha)));
        if (!customActive) {
            // 回退的 entityTranslucent 需要 UV / overlay / 光照 / 法线；自建管线只有 Position + Color，
            // 多写的属性会被 BufferBuilder 当成不存在而跳过（这里直接不写，省一次判空）。
            vertex.setUv(0.5f, 0.5f)
                    .setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(FULL_BRIGHT)
                    .setNormal(pose, normal.x, normal.y, normal.z);
        }
    }

    private static Transformation transformation(Display.RenderState renderState) {
        try {
            return renderState.transformation().get(1.0f);
        } catch (RuntimeException exception) {
            return null;
        }
    }

    /**
     * 实体局部坐标下的光束参数。
     *
     * @param laser true = 26 号激光灯（固定细红光束、不走共享总线）；false = 25 号光束灯家族
     */
    public record BeamState(Vector3f origin, Vector3f direction, boolean on, BlockPos pos,
                            float modelScale, boolean laser) {
    }

    /** 由 {@code DisplayEntityRenderStateMixin} 实现，用来把 extract 结果带到 submit。 */
    public interface BeamCarrier {
        BeamState mcoo$beamState();

        void mcoo$setBeamState(BeamState state);
    }
}
