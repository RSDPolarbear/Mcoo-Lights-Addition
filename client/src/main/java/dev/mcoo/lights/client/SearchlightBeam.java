package dev.mcoo.lights.client;

import com.mojang.math.Transformation;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.util.Brightness;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.joml.Vector3fc;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import java.util.UUID;

/**
 * 探照灯的客户端长光束。
 *
 * <p>数据包每 2 tick 只撒 11.2 格的服务端粒子（所有玩家可见）；装了本模组的客户端在这里
 * 额外画一条 <b>30 格</b>的暖白光束，每 2 tick 沿灯面方向补间撒点，看起来更连续、更远。</p>
 *
 * <p>识别（只用客户端同步得到的数据）：</p>
 * <ul>
 *   <li>灯罩 = 黄混凝土方块 + {@code transformation.scale ≈ (0.3125, 0.3125, 0.0625)}；</li>
 *   <li>开/关 = 灯罩的 {@code brightnessOverride}（开 15 / 关 2，服务端改后客户端同步）；</li>
 *   <li>方向 = 灯罩的 {@code left_rotation}，局部 −Z 是灯面法线。</li>
 * </ul>
 */
public final class SearchlightBeam {
    private static final float LENS_SCALE_X = 0.3125f;
    private static final float LENS_SCALE_Y = 0.3125f;
    private static final float LENS_SCALE_Z = 0.0625f;
    private static final float SCALE_EPSILON = 0.01f;
    private static final int ON_BLOCK_LIGHT = 10;
    private static final double SCAN_RADIUS = 96.0;
    private static final double BEAM_LENGTH = 30.0;
    private static final double BEAM_START = 2.0;
    private static final int STEPS = 9;
    private static final int DUST_COLOR = 0xFFF2D0;
    private static final int REFRESH_TICKS = 10;
    private static final int EMIT_EVERY = 2;

    private static final Map<UUID, Display.BlockDisplay> LENSES = new HashMap<>();
    private static final Random RANDOM = new Random();
    private static int ticks;
    private static boolean announced;

    private SearchlightBeam() {
    }

    public static void clientTick(Minecraft minecraft) {
        ClientLevel level = minecraft.level;
        if (level == null || minecraft.player == null) {
            LENSES.clear();
            return;
        }
        ticks++;
        if (ticks % REFRESH_TICKS == 0) {
            refresh(level, minecraft);
        }
        if (ticks % EMIT_EVERY != 0) {
            return;
        }
        Iterator<Map.Entry<UUID, Display.BlockDisplay>> iterator = LENSES.entrySet().iterator();
        while (iterator.hasNext()) {
            Display.BlockDisplay lens = iterator.next().getValue();
            if (lens.isRemoved() || lens.level() != level) {
                iterator.remove();
                continue;
            }
            emit(level, lens);
        }
    }

    private static void refresh(ClientLevel level, Minecraft minecraft) {
        AABB area = minecraft.player.getBoundingBox().inflate(SCAN_RADIUS);
        List<Display.BlockDisplay> found =
                level.getEntitiesOfClass(Display.BlockDisplay.class, area, SearchlightBeam::isLens);
        Set<UUID> alive = new HashSet<>();
        for (Display.BlockDisplay display : found) {
            LENSES.put(display.getUUID(), display);
            alive.add(display.getUUID());
        }
        LENSES.keySet().retainAll(alive);
    }

    private static boolean isLens(Display.BlockDisplay display) {
        Display.BlockDisplay.BlockRenderState state = display.blockRenderState();
        if (state == null) {
            return false;
        }
        BlockState block = state.blockState();
        if (!block.is(Blocks.CONCRETE.yellow())) {
            return false;
        }
        Transformation transformation = transformation(display);
        if (transformation == null) {
            return false;
        }
        Vector3fc scale = transformation.scale();
        return Math.abs(scale.x() - LENS_SCALE_X) <= SCALE_EPSILON
                && Math.abs(scale.y() - LENS_SCALE_Y) <= SCALE_EPSILON
                && Math.abs(scale.z() - LENS_SCALE_Z) <= SCALE_EPSILON;
    }

    private static void emit(ClientLevel level, Display.BlockDisplay lens) {
        int packed = lens.renderState().brightnessOverride();
        if (packed < 0 || Brightness.unpack(packed).block() < ON_BLOCK_LIGHT) {
            return;
        }
        Transformation transformation = transformation(lens);
        if (transformation == null) {
            return;
        }
        Vector3f scale = new Vector3f(transformation.scale());
        Quaternionf rotation = new Quaternionf(transformation.leftRotation());
        Vector3fc translation = transformation.translation();
        Vector3f half = rotation.transform(new Vector3f(scale).mul(0.5f));
        double originX = lens.getX() + translation.x() + half.x;
        double originY = lens.getY() + translation.y() + half.y;
        double originZ = lens.getZ() + translation.z() + half.z;

        Vector3f direction = rotation.transform(new Vector3f(0.0f, 0.0f, -1.0f)).normalize();
        Vector3f up = Math.abs(direction.y) > 0.9f ? new Vector3f(1.0f, 0.0f, 0.0f) : new Vector3f(0.0f, 1.0f, 0.0f);
        Vector3f side = new Vector3f(direction).cross(up).normalize();
        Vector3f side2 = new Vector3f(direction).cross(side).normalize();

        // 灯口火星：每拍 2 颗
        level.addAlwaysVisibleParticle(ParticleTypes.END_ROD, originX, originY, originZ, 0.0, 0.0, 0.0);
        level.addAlwaysVisibleParticle(ParticleTypes.END_ROD,
                originX + direction.x * 0.6, originY + direction.y * 0.6, originZ + direction.z * 0.6,
                0.0, 0.0, 0.0);

        // 光束：越远越粗、越淡（scale 变大）
        for (int i = 1; i <= STEPS; i++) {
            double distance = BEAM_START + (BEAM_LENGTH - BEAM_START) * (i - 1) / (STEPS - 1);
            double radius = 0.05 + 0.03 * distance;
            double angle = RANDOM.nextDouble() * Math.PI * 2.0;
            double lateral = radius * Math.sqrt(RANDOM.nextDouble());
            double offsetX = side.x * Math.cos(angle) * lateral + side2.x * Math.sin(angle) * lateral;
            double offsetY = side.y * Math.cos(angle) * lateral + side2.y * Math.sin(angle) * lateral;
            double offsetZ = side.z * Math.cos(angle) * lateral + side2.z * Math.sin(angle) * lateral;
            float dustScale = (float) (0.7 + 0.05 * distance);
            level.addAlwaysVisibleParticle(new DustParticleOptions(DUST_COLOR, dustScale),
                    originX + direction.x * distance + offsetX,
                    originY + direction.y * distance + offsetY,
                    originZ + direction.z * distance + offsetZ,
                    0.0, 0.0, 0.0);
        }

        if (!announced) {
            announced = true;
            dev.mcoo.lights.McooLightsClient.LOGGER.info("探照灯客户端光束已激活（30 格）");
        }
    }

    private static Transformation transformation(Display.BlockDisplay display) {
        try {
            return display.renderState().transformation().get(1.0f);
        } catch (RuntimeException exception) {
            return null;
        }
    }
}
