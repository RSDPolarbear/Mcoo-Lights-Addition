package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreHost;
import dev.hiore.components.ComponentContext;
import dev.hiore.components.ControlSize;
import dev.hiore.components.LabelOverflow;
import dev.hiore.components.LiteralText;
import dev.hiore.components.OreBox;
import dev.hiore.components.OreButton;
import dev.hiore.components.OreLabel;
import dev.hiore.components.OreSlider;
import dev.hiore.components.OreToggle;
import dev.hiore.components.OreWidget;
import dev.hiore.components.SliderMode;
import dev.hiore.components.IWidgetFactory;
import dev.hiore.components.scene.SceneModel;
import dev.hiore.theme.ButtonVariant;
import dev.hiore.theme.OreTokens;
import dev.hiore.theme.SizeToken;
import dev.hiore.theme.Space;
import dev.hiore.theme.TypeRole;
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
    /** 俯仰直接设档：10..14 = 下压 30° / 下压 15° / 持平 / 上仰 15° / 上仰 30°。 */
    private static final int ACTION_TILT_BASE = 10;
    /** 俯仰档位（-30° .. +30°，每 15° 一档），与数据包 airport_tilt_0..4 一一对应。 */
    private static final float[] TILT_DEGREES = {-30f, -15f, 0f, 15f, 30f};

    /** 面板内容宽 = MODAL_W_MD(320) - 左右 padding(XS=4) × 2。 */
    private static final float CONTENT_W = 312f;
    private static final float ROW_H = 20f;
    private static final float ROTATE_BTN_W = 150f;
    private static final float SLIDER_W = 250f;

    private final int boxEntityId;
    private boolean lampOn = true;
    private int tiltIndex = 3;
    private OreLabel statusLabel;

    public SearchlightPanelScreen(int boxEntityId) {
        super(Component.literal("探照灯控制"));
        this.boxEntityId = boxEntityId;
    }

    @Override
    protected void init() {
        readLampState();
        List<IWidgetFactory<? extends OreWidget>> widgets = new ArrayList<>();
        widgets.add(context -> {
            this.statusLabel = label(context, "当前俯仰：" + tiltText(), CONTENT_W);
            return this.statusLabel;
        });
        widgets.add(this::powerRow);
        widgets.add(this::rotateRow);
        widgets.add(this::tiltRow);
        widgets.add(context -> button(context, "完成", ButtonVariant.PRIMARY, CONTENT_W, this::onClose));
        HiOreHost.mount(this, new SceneModel(
                SizeToken.MODAL_W_MD, SizeToken.TAB_WIDTH_LG, OreTokens.DARK,
                Space.XS, Space.XXS, widgets));
    }

    /** 「电源」标签 + 右侧拨动开关。 */
    private OreBox powerRow(ComponentContext context) {
        OreBox row = row(context);
        OreToggle toggle = new OreToggle(context);
        toggle.setOn(this.lampOn);
        toggle.setOnChanged(on -> trigger(ACTION_TOGGLE));
        row.addChild(label(context, "电源", CONTENT_W - 60f));
        row.addChild(toggle);
        return row;
    }

    /** 两个水平旋转按钮并排：左「逆时针旋转」、右「顺时针旋转」。 */
    private OreBox rotateRow(ComponentContext context) {
        OreBox row = row(context);
        row.addChild(button(context, "逆时针旋转", ButtonVariant.SECONDARY, ROTATE_BTN_W,
                () -> trigger(ACTION_ROTATE_CCW)));
        row.addChild(button(context, "顺时针旋转", ButtonVariant.SECONDARY, ROTATE_BTN_W,
                () -> trigger(ACTION_ROTATE_CW)));
        return row;
    }

    /** 「俯仰」标签 + 滑条（5 档：-30° / -15° / 0° / 15° / 30°）。 */
    private OreBox tiltRow(ComponentContext context) {
        OreBox row = row(context);
        OreSlider slider = new OreSlider(context, SliderMode.CONTINUOUS);
        slider.setValue(this.tiltIndex / (float) (TILT_DEGREES.length - 1));
        slider.setOnChanged(value -> {
            int index = Math.round(value * (TILT_DEGREES.length - 1));
            if (index == this.tiltIndex) {
                return;
            }
            this.tiltIndex = index;
            slider.setValue(index / (float) (TILT_DEGREES.length - 1));
            if (this.statusLabel != null) {
                this.statusLabel.setText(new LiteralText("当前俯仰：" + tiltText()));
            }
            trigger(ACTION_TILT_BASE + index);
        });
        slider.style().width(SLIDER_W);
        row.addChild(label(context, "俯仰", CONTENT_W - SLIDER_W - 8f));
        row.addChild(slider);
        return row;
    }

    private static OreBox row(ComponentContext context) {
        OreBox row = new OreBox(context);
        row.style().width(CONTENT_W).height(ROW_H)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER)
                .gap(4f);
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

    private String tiltText() {
        int degree = (int) TILT_DEGREES[this.tiltIndex];
        return (degree > 0 ? "+" : "") + degree + "°";
    }

    /** 从被点的交互箱找旁边的灯罩，读灯罩的亮度和俯仰，给拨动开关和滑条用。 */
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
                int index = (int) Math.round(pitch / 15.0) + 2;
                this.tiltIndex = Math.max(0, Math.min(TILT_DEGREES.length - 1, index));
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
