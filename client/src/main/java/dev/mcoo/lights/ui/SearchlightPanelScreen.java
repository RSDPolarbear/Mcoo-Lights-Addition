package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreHost;
import dev.hiore.components.ComponentContext;
import dev.hiore.components.ControlSize;
import dev.hiore.components.LabelOverflow;
import dev.hiore.components.LiteralText;
import dev.hiore.components.OreBox;
import dev.hiore.components.OreButton;
import dev.hiore.components.OreLabel;
import dev.hiore.components.OreToggle;
import dev.hiore.components.OreWidget;
import dev.hiore.components.scene.SceneModel;
import dev.hiore.theme.ButtonVariant;
import dev.hiore.theme.OreTokens;
import dev.hiore.theme.SizeToken;
import dev.hiore.theme.Space;
import dev.hiore.theme.TypeRole;
import dev.hiore.components.IWidgetFactory;
import dev.mcoo.lights.client.SearchlightCone;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;

import java.util.ArrayList;
import java.util.List;

/**
 * 25 号探照灯控制面板（HiOre）。
 *
 * <p><b>用的是低层 widget API</b>（{@link SceneModel} 公开构造器 + {@link OreBox}/{@link OreButton}），
 * 不是 SceneBuilder DSL：DSL 的 button 只能作为场景直接子项才撑满宽度，放进 row/group/box 都会塌成
 * ~0 宽（26.46.57 / 26.52.60 实测；作者的 demo 模组也是这样用低层 API 写"一行多个按钮"的）。</p>
 *
 * <p>按钮不直接改实体，而是发 {@code /trigger airport.ui set <id>}：数据包 {@code tick} 里轮询
 * 这个 trigger 计分板，按玩家身边最近的探照灯交互箱执行动作并清零。这样非 OP 玩家也能用，
 * 服务端不需要装模组。</p>
 */
public final class SearchlightPanelScreen extends Screen {
    private static final int ACTION_TOGGLE = 1;
    private static final int ACTION_ROTATE_CW = 2;
    private static final int ACTION_ROTATE_CCW = 3;
    private static final int ACTION_PITCH_UP = 4;
    private static final int ACTION_PITCH_LEVEL = 5;
    private static final int ACTION_PITCH_DOWN = 6;

    /** 面板内容宽 = MODAL_W_MD(320) - 左右 padding(XS=4) × 2。 */
    private static final float CONTENT_W = 312f;
    private static final float ROW_H = 20f;
    private static final float ROTATE_BTN_W = 150f;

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
        List<IWidgetFactory<? extends OreWidget>> widgets = new ArrayList<>();
        widgets.add(context -> label(context, "当前俯仰：" + pitchText, CONTENT_W));
        widgets.add(context -> powerRow(context));
        widgets.add(context -> rotateRow(context));
        widgets.add(context -> button(context, "俯仰：上仰 15°", ButtonVariant.SECONDARY, CONTENT_W,
                () -> trigger(ACTION_PITCH_UP)));
        widgets.add(context -> button(context, "俯仰：持平", ButtonVariant.SECONDARY, CONTENT_W,
                () -> trigger(ACTION_PITCH_LEVEL)));
        widgets.add(context -> button(context, "俯仰：下压 15°", ButtonVariant.SECONDARY, CONTENT_W,
                () -> trigger(ACTION_PITCH_DOWN)));
        widgets.add(context -> button(context, "完成", ButtonVariant.PRIMARY, CONTENT_W, this::onClose));
        HiOreHost.mount(this, new SceneModel(
                SizeToken.MODAL_W_MD, SizeToken.MODAL_W_SM, OreTokens.DARK,
                Space.XS, Space.XXS, widgets));
    }

    /** 「电源」标签 + 右侧拨动开关。 */
    private OreBox powerRow(ComponentContext context) {
        OreBox row = new OreBox(context);
        row.style().width(CONTENT_W).height(ROW_H)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER)
                .gap(4f);
        OreLabel power = label(context, "电源", CONTENT_W - 60f);
        OreToggle toggle = new OreToggle(context);
        toggle.setOn(this.lampOn);
        toggle.setOnChanged(on -> trigger(ACTION_TOGGLE));
        row.addChild(power);
        row.addChild(toggle);
        return row;
    }

    /** 两个水平旋转按钮并排：左「逆时针旋转」、右「顺时针旋转」。 */
    private OreBox rotateRow(ComponentContext context) {
        OreBox row = new OreBox(context);
        row.style().width(CONTENT_W).height(ROW_H)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER)
                .gap(4f);
        row.addChild(button(context, "逆时针旋转", ButtonVariant.SECONDARY, ROTATE_BTN_W,
                () -> trigger(ACTION_ROTATE_CCW)));
        row.addChild(button(context, "顺时针旋转", ButtonVariant.SECONDARY, ROTATE_BTN_W,
                () -> trigger(ACTION_ROTATE_CW)));
        return row;
    }

    private static OreLabel label(ComponentContext context, String text, float width) {
        OreLabel label = new OreLabel(context, new LiteralText(text), TypeRole.BODY,
                LabelOverflow.CLIP, (int) width);
        label.style().width(width);
        return label;
    }

    private static OreButton button(ComponentContext context, String text, ButtonVariant variant,
                                    float width, Runnable action) {
        OreButton button = new OreButton(context, variant, ControlSize.MD, new LiteralText(text), action);
        button.style().width(width);
        return button;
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
