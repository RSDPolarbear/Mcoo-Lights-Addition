package dev.mcoo.lights.ui;

import dev.hiore.adapter262.HiOreHost;
import dev.hiore.components.ComponentContext;
import dev.hiore.components.ControlSize;
import dev.hiore.components.LabelOverflow;
import dev.hiore.components.LiteralText;
import dev.hiore.components.OreBox;
import dev.hiore.components.OreButton;
import dev.hiore.components.OreLabel;
import dev.hiore.components.OreSegmentedControl;
import dev.hiore.components.OreSurface;
import dev.hiore.components.OreToggle;
import dev.hiore.components.OreWidget;
import dev.hiore.components.Orientation;
import dev.hiore.components.SurfaceVariant;
import dev.hiore.components.IWidgetFactory;
import dev.hiore.components.platform.IText;
import dev.hiore.components.scene.SceneModel;
import dev.hiore.theme.ButtonVariant;
import dev.hiore.theme.OreTheme;
import dev.hiore.theme.OreTokens;
import dev.hiore.theme.SizeToken;
import dev.hiore.theme.Space;
import dev.hiore.theme.TypeRole;
import dev.mcoo.lights.McooLightsClient;
import dev.mcoo.lights.client.RenderSettings;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.lang.reflect.Constructor;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;

/**
 * 客户端渲染面板（HiOre）——默认快捷键 {@code L} 打开。
 *
 * <p>和 25 号探照灯的右键面板是**两个独立入口**：右键面板只管“点中的那盏灯”，
 * 本面板管**本机全局渲染设置**，以后新的客户端菜单也加在这里。当前两节：</p>
 * <ul>
 *   <li><b>客户端渲染</b>：两个并排拨动开关——PAPI灯（关 = 不按本地玩家逐帧改灯头颜色，回到数据包
 *       “最近玩家”兜底）、探照灯（关 = 不画锥形光束、不算方块遮挡、不扩展剔除盒）；</li>
 *   <li><b>探照灯</b>：光束精度六档（16/24/32/48/64/128 段），同时决定遮挡射线数和锥面分段数。</li>
 * </ul>
 *
 * <p>设置值立即写 {@link RenderSettings} 并落盘（{@code config/mcoo_lights_render.txt}），
 * 下一帧生效；面板本身不暂停世界（服务器上不影响别人）。</p>
 *
 * <p>实现约束照旧（见 client/AGENTS.md）：HiOre 是 Java 25（class 69），本模组编译到 21，
 * 所以本类只能由 {@link ClientRenderPanelUi} 反射实例化；控件用低层 widget API
 * （{@link SceneModel} 公开构造器 + {@link OreBox}/{@link OreToggle}），不要用 SceneBuilder 的
 * {@code row()} 放按钮（宽度会塌成 0）。</p>
 */
public final class ClientRenderPanelScreen extends Screen {
    /** 面板尺寸：左右/上下留白 SM(8)，行距 XS(4)。两节（客户端渲染 + 探照灯）。 */
    private static final float PANEL_W = 320f;
    private static final float PANEL_H = 224f;
    private static final float PADDING = 8f;
    /** 内容宽 = 320 - 左右 padding × 2。 */
    private static final float CONTENT_W = PANEL_W - 2 * PADDING;
    /** 三行标题/分区/说明的高度（HiOre TypeRole：TITLE 20 / HEADING 16 / LABEL 10）。 */
    private static final float TITLE_H = 20f;
    private static final float HEADING_H = 16f;
    private static final float NOTE_H = 10f;
    private static final float ROW_H = 20f;
    /** 卡片（OreSurface）内边距 = HiOre Space.MD(12)；卡片高 = 上下内边距 + 一行控件。 */
    private static final float CARD_PADDING = 12f;
    private static final float CARD_H = 2 * CARD_PADDING + ROW_H;
    /** 开关宽固定 28（HiOre 的 OreToggle 按 TAB_HEIGHT_LG 居中绘制，见 SEARCHLIGHT-PANEL.md）。 */
    private static final float TOGGLE_W = SizeToken.TAB_HEIGHT_LG.value();
    private static final float CELL_GAP = 8f;
    /** 两个并排单元格各占一半（卡片内容宽 304-24=280）。 */
    private static final float CELL_W = (CONTENT_W - 2 * CARD_PADDING - CELL_GAP) / 2f;
    /** 光束精度行：左标签宽 88，右侧 6 段控件占满剩余宽度（280-88-4=188，每段约 31）。 */
    private static final float SEGMENT_LABEL_W = 88f;
    private static final float SEGMENT_CONTROL_W = CONTENT_W - 2 * CARD_PADDING - SEGMENT_LABEL_W - 4f;

    private OreSegmentedControl segmentControl;
    private int segmentIndex;
    private OreLabel segmentNote;

    public ClientRenderPanelScreen() {
        super(Component.literal("灯光设置"));
    }

    @Override
    protected void init() {
        List<IWidgetFactory<? extends OreWidget>> widgets = new ArrayList<>();
        widgets.add(this::titleRow);
        widgets.add(this::headingRow);
        widgets.add(this::toggleCard);
        widgets.add(context -> noteRow(context, "关 = 未启用模组的效果（仅影响本机）"));
        widgets.add(this::beamHeadingRow);
        widgets.add(this::segmentCard);
        widgets.add(this::segmentNoteRow);
        widgets.add(context -> button(context, "完成", ButtonVariant.PRIMARY, CONTENT_W, this::onClose));
        HiOreHost.mount(this, sceneModel(widgets));
    }

    /**
     * HiOre 的 {@link OreSegmentedControl} 没有 onChanged 回调，这里每 tick 轮询一次选中项
     * （点中即生效，最迟下一 tick 应用）；只在值变化时写盘/清缓存，不会每 tick 重复触发。
     */
    @Override
    public void tick() {
        super.tick();
        if (this.segmentControl == null) {
            return;
        }
        int selected = this.segmentControl.selected();
        if (selected == this.segmentIndex) {
            return;
        }
        this.segmentIndex = selected;
        RenderSettings.setSegments(RenderSettings.SEGMENT_OPTIONS[selected]);
        if (this.segmentNote != null) {
            this.segmentNote.setText(new LiteralText(segmentNoteText()));
        }
    }

    /** 面板标题行：「灯光设置」。 */
    private OreBox titleRow(ComponentContext context) {
        OreBox row = row(context, CONTENT_W, TITLE_H);
        row.addChild(label(context, "灯光设置", TypeRole.TITLE, CONTENT_W));
        return row;
    }

    /** 分区标题行：「客户端渲染」（以后加别的菜单就再加一行 + 一张卡片）。 */
    private OreBox headingRow(ComponentContext context) {
        OreBox row = row(context, CONTENT_W, HEADING_H);
        row.addChild(label(context, "客户端渲染", TypeRole.HEADING, CONTENT_W));
        return row;
    }

    /** 分区标题行：「探照灯」。 */
    private OreBox beamHeadingRow(ComponentContext context) {
        OreBox row = row(context, CONTENT_W, HEADING_H);
        row.addChild(label(context, "探照灯", TypeRole.HEADING, CONTENT_W));
        return row;
    }

    /** 卡片里一行：左「光束精度」+ 右侧六档分段控件（16/24/32/48/64/128）。 */
    private OreSurface segmentCard(ComponentContext context) {
        OreSurface card = new OreSurface(context, SurfaceVariant.CARD);
        card.style().width(CONTENT_W).height(CARD_H);
        OreBox row = row(context, CONTENT_W - 2 * CARD_PADDING, ROW_H);
        row.addChild(label(context, "光束精度", TypeRole.BODY, SEGMENT_LABEL_W));
        List<IText> labels = new ArrayList<>();
        for (int option : RenderSettings.SEGMENT_OPTIONS) {
            labels.add(new LiteralText(Integer.toString(option)));
        }
        OreSegmentedControl control = new OreSegmentedControl(context, Orientation.HORIZONTAL, labels);
        control.style().width(SEGMENT_CONTROL_W).height(ROW_H);
        this.segmentIndex = segmentIndexOf(RenderSettings.segments());
        control.select(this.segmentIndex);
        this.segmentControl = control;
        row.addChild(control);
        card.addChild(row);
        return card;
    }

    /** 光束精度下方的动态小字：当前段数 + 含义。 */
    private OreBox segmentNoteRow(ComponentContext context) {
        OreBox row = new OreBox(context);
        row.style().width(CONTENT_W).height(NOTE_H)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER);
        OreLabel label = label(context, segmentNoteText(), TypeRole.LABEL, CONTENT_W);
        this.segmentNote = label;
        row.addChild(label);
        return row;
    }

    private static String segmentNoteText() {
        int segments = RenderSettings.segments();
        return segments + " 段 = " + segments + " 条遮挡射线；越高越细，越吃 CPU";
    }

    private static int segmentIndexOf(int value) {
        int[] options = RenderSettings.SEGMENT_OPTIONS;
        for (int i = 0; i < options.length; i++) {
            if (options[i] == value) {
                return i;
            }
        }
        return 2;
    }

    /** 卡片里一行两个拨动开关：PAPI灯 | 探照灯（开关在各自格子的右侧，两格并排）。 */
    private OreSurface toggleCard(ComponentContext context) {
        OreSurface card = new OreSurface(context, SurfaceVariant.CARD);
        card.style().width(CONTENT_W).height(CARD_H);
        OreBox row = row(context, CONTENT_W - 2 * CARD_PADDING, ROW_H);
        row.style().gap(CELL_GAP);
        row.addChild(toggleCell(context, "PAPI灯",
                RenderSettings.isPapiEnabled(), RenderSettings::setPapi));
        row.addChild(toggleCell(context, "探照灯",
                RenderSettings.isSearchlightEnabled(), RenderSettings::setSearchlight));
        card.addChild(row);
        return card;
    }

    /** 半格：左标签 + 右拨动开关（开关垂直居中，和右键面板的电源行同一视觉语言）。 */
    private static OreBox toggleCell(ComponentContext context, String text, boolean on,
                                     Consumer<Boolean> onChanged) {
        OreBox cell = new OreBox(context);
        cell.style().width(CELL_W).height(ROW_H)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER)
                .justifyContent(dev.hiore.layout.LayoutStyle.Justify.SPACE_BETWEEN);
        cell.addChild(label(context, text, TypeRole.BODY, CELL_W - TOGGLE_W));
        OreToggle toggle = new OreToggle(context);
        toggle.setOn(on);
        toggle.setOnChanged(onChanged);
        toggle.style().width(TOGGLE_W);
        cell.addChild(toggle);
        return cell;
    }

    private static OreBox row(ComponentContext context, float width, float height) {
        OreBox row = new OreBox(context);
        row.style().width(width).height(height)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER)
                .gap(4f);
        return row;
    }

    /** 小字注释行（LABEL = 次要色小字，比正文矮一行）。 */
    private static OreBox noteRow(ComponentContext context, String text) {
        OreBox row = new OreBox(context);
        row.style().width(CONTENT_W).height(NOTE_H)
                .direction(dev.hiore.layout.LayoutStyle.Direction.ROW)
                .alignItems(dev.hiore.layout.LayoutStyle.Align.CENTER);
        row.addChild(label(context, text, TypeRole.LABEL, CONTENT_W));
        return row;
    }

    private static OreLabel label(ComponentContext context, String text, TypeRole role, float width) {
        OreLabel label = new OreLabel(context, new LiteralText(text), role, LabelOverflow.CLIP, (int) width);
        label.style().width(width);
        return label;
    }

    private static OreButton button(ComponentContext context, String text, ButtonVariant variant,
                                    float width, Runnable action) {
        OreButton button = new OreButton(context, variant, ControlSize.MD, new LiteralText(text), action);
        button.style().width(width);
        return button;
    }

    /**
     * HiOre 公开构造器只接受 {@link SizeToken}（高度没有 142 这种值），所以用包私有 float 构造器
     * 精确给出面板尺寸；失败时回退到公开 token（320×200，内容不会被裁掉）。
     */
    private static SceneModel sceneModel(List<IWidgetFactory<? extends OreWidget>> widgets) {
        try {
            Constructor<SceneModel> constructor = SceneModel.class.getDeclaredConstructor(
                    float.class, float.class, OreTheme.class, Space.class, Space.class, List.class);
            constructor.setAccessible(true);
            return constructor.newInstance(PANEL_W, PANEL_H, OreTokens.DARK, Space.SM, Space.XS, widgets);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("客户端渲染面板自定义尺寸不可用，回退 320×200", throwable);
            return new SceneModel(SizeToken.MODAL_W_MD, SizeToken.TOOLTIP_MAX_WIDTH, OreTokens.DARK,
                    Space.SM, Space.XS, widgets);
        }
    }
}
