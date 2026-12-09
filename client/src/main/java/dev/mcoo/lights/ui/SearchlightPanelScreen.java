package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreHost;
import dev.hiore.api.SceneSize;
import dev.hiore.components.ControlSize;
import dev.hiore.components.scene.SceneBuilder;
import dev.hiore.theme.ButtonVariant;
import dev.mcoo.lights.client.SearchlightCone;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;

/**
 * 25 号探照灯控制面板（HiOre）。
 *
 * <p>按钮不直接改实体，而是发 {@code /trigger airport.ui set <id>}：数据包 {@code tick} 里轮询
 * 这个 trigger 计分板，按玩家身边最近的探照灯交互箱执行动作并清零。这样非 OP 玩家也能用，
 * 服务端不需要装模组。</p>
 *
 * <p>开关用 HiOre 的拨动开关（toggle），初始位置读灯罩当前亮度；俯仰状态显示在顶部标签。</p>
 */
public final class SearchlightPanelScreen extends Screen {
    private static final int ACTION_TOGGLE = 1;
    private static final int ACTION_ROTATE_CW = 2;
    private static final int ACTION_ROTATE_CCW = 3;
    private static final int ACTION_PITCH_UP = 4;
    private static final int ACTION_PITCH_LEVEL = 5;
    private static final int ACTION_PITCH_DOWN = 6;

    private final int boxEntityId;
    private boolean lampOn = true;
    private String pitchText = "?";

    public SearchlightPanelScreen(int boxEntityId) {
        super(Component.literal("探照灯控制"));
        this.boxEntityId = boxEntityId;
    }

    @Override
    protected void init() {
        readLampState();
        SceneBuilder powerRow = SceneBuilder.column()
                .label("电源")
                .toggle(lampOn, value -> trigger(ACTION_TOGGLE));
        // 注意：SceneBuilder 的 button 只有作为场景直接子项时才撑满宽度；放进 row/group/box
        // 都会塌成 ~0 宽（26.52.60 实测）。旋转按钮并排要用低层 OreBox + OreButton 自绘，
        // 见 client/docs/SEARCHLIGHT-PANEL.md。
        SceneBuilder scene = SceneBuilder.create(SceneSize.MEDIUM)
                .label("当前俯仰：" + pitchText)
                .row(powerRow)
                .button("逆时针旋转", ButtonVariant.SECONDARY, ControlSize.MD,
                        () -> trigger(ACTION_ROTATE_CCW))
                .button("顺时针旋转", ButtonVariant.SECONDARY, ControlSize.MD,
                        () -> trigger(ACTION_ROTATE_CW))
                .button("俯仰：上仰 15°", ButtonVariant.SECONDARY, ControlSize.MD,
                        () -> trigger(ACTION_PITCH_UP))
                .button("俯仰：持平", ButtonVariant.SECONDARY, ControlSize.MD,
                        () -> trigger(ACTION_PITCH_LEVEL))
                .button("俯仰：下压 15°", ButtonVariant.SECONDARY, ControlSize.MD,
                        () -> trigger(ACTION_PITCH_DOWN))
                .button("完成", ButtonVariant.PRIMARY, ControlSize.MD, this::onClose);
        HiOreHost.mount(this, scene.build());
    }

    /** 从被点的交互箱找旁边的灯罩，读灯罩的亮度和俯仰，给拨动开关和顶部标签用。 */
    private void readLampState() {
        try {
            if (this.minecraft == null || this.minecraft.level == null) {
                return;
            }
            Entity box = this.minecraft.level.getEntity(this.boxEntityId);
            if (box == null) {
                return;
            }
            for (Display.BlockDisplay display : this.minecraft.level.getEntitiesOfClass(
                    Display.BlockDisplay.class, box.getBoundingBox().inflate(2.5))) {
                SearchlightCone.BeamState beam = SearchlightCone.extract(display);
                if (beam == null) {
                    continue;
                }
                double pitch = Math.toDegrees(Math.asin(Math.max(-1.0, Math.min(1.0, beam.direction().y))));
                this.lampOn = beam.on();
                this.pitchText = pitch >= 10.0 ? "上仰 15°" : pitch <= -10.0 ? "下压 15°" : "持平";
                return;
            }
        } catch (Throwable throwable) {
            // 面板显示不能因为读状态失败而崩
        }
    }

    private void trigger(int action) {
        if (this.minecraft == null || this.minecraft.player == null) {
            return;
        }
        this.minecraft.player.connection.sendCommand("trigger airport.ui set " + action);
    }
}
