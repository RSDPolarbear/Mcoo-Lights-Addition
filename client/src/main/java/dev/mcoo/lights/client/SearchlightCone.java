package dev.mcoo.lights.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Transformation;
import dev.mcoo.lights.McooLightsClient;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.BlockDisplayEntityRenderState;
import net.minecraft.client.renderer.entity.state.DisplayEntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Brightness;
import net.minecraft.client.renderer.texture.OverlayTexture;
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
 * <p>技术路线与参考模组（Handheld Moon 的 ray cone）同类：客户端自建三角网格 +
 * 半透明混合 + 深度测试。区别是不自建 pipeline（26.2 里自建管线在实体提交阶段
 * 会被静默丢弃），而是复用原版 {@code RenderTypes.entityTranslucent}，贴图取
 * {@code particle/flash.png} 的正中心一个像素（纯白），透明度完全由顶点 alpha 控制。</p>
 *
 * <p>几何：每层是一个"灯口顶点 → 30 格处圆周"的锥面，顶点 alpha 高、圆周 alpha 0，
 * 多层嵌套出"中心亮、边缘淡"的体积感；用 QUADS 的退化四边形提交三角形，
 * 不依赖自定义 pipeline 的 TRIANGLES 拓扑。</p>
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
    private static final float BEAM_LENGTH = 30.0f;
    private static final float END_RADIUS = 4.20f;
    /** 每层：远端半径系数、灯口 alpha。 */
    private static final float[][] LAYERS = {
            {1.00f, 0.10f},
            {0.78f, 0.12f},
            {0.55f, 0.14f},
    };
    private static final float CULL_PADDING = 4.5f;
    private static final int FULL_BRIGHT = 0xF000F0;

    private static final Identifier FLASH_TEXTURE =
            Identifier.fromNamespaceAndPath("minecraft", "textures/particle/flash.png");
    private static final RenderType RENDER_TYPE = RenderTypes.entityTranslucent(FLASH_TEXTURE);
    private static boolean announced;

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
        return new BeamState(origin, direction, on);
    }

    /** 灯罩的剔除包围盒扩成整条光束，避免灯在身后时光束被剔除（见 DisplayCullingMixin）。 */
    public static AABB cullingBox(Display display) {
        BeamState beam = extract(display);
        if (beam == null)
            return null;
        Vector3f start = beam.origin();
        Vector3f end = new Vector3f(start).fma(BEAM_LENGTH, beam.direction());
        // cullingBox 的坐标系是"世界坐标"：extract 给的是实体局部坐标，这里补上实体位置
        double ex = display.getX();
        double ey = display.getY();
        double ez = display.getZ();
        double minX = ex + Math.min(start.x, end.x) - CULL_PADDING - END_RADIUS;
        double minY = ey + Math.min(start.y, end.y) - CULL_PADDING - END_RADIUS;
        double minZ = ez + Math.min(start.z, end.z) - CULL_PADDING - END_RADIUS;
        double maxX = ex + Math.max(start.x, end.x) + CULL_PADDING + END_RADIUS;
        double maxY = ey + Math.max(start.y, end.y) + CULL_PADDING + END_RADIUS;
        double maxZ = ez + Math.max(start.z, end.z) + CULL_PADDING + END_RADIUS;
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
            collector.submitCustomGeometry(poseStack, RENDER_TYPE,
                    (pose, consumer) -> emitCone(pose, consumer, beam));
            if (!announced) {
                announced = true;
                McooLightsClient.LOGGER.info("探照灯锥形光束已绘制（entityTranslucent）");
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
        Vector3f rimCenter = new Vector3f(beam.origin()).fma(BEAM_LENGTH, direction);

        for (float[] layer : LAYERS) {
            float radius = END_RADIUS * layer[0];
            float apexAlpha = layer[1];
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
        consumer.addVertex(pose, p.x, p.y, p.z)
                .setColor(1.0f, 1.0f, 1.0f, Math.max(0.0f, Math.min(1.0f, alpha)))
                .setUv(0.5f, 0.5f)
                .setOverlay(OverlayTexture.NO_OVERLAY)
                .setLight(FULL_BRIGHT)
                .setNormal(pose, normal.x, normal.y, normal.z);
    }

    private static Transformation transformation(Display display) {
        try {
            return display.renderState().transformation().get(1.0f);
        } catch (RuntimeException exception) {
            return null;
        }
    }

    /** 实体局部坐标下的光束参数。 */
    public record BeamState(Vector3f origin, Vector3f direction, boolean on) {
    }

    /** 由 {@code DisplayEntityRenderStateMixin} 实现，用来把 extract 结果带到 submit。 */
    public interface BeamCarrier {
        BeamState mcoo$beamState();

        void mcoo$setBeamState(BeamState state);
    }
}
