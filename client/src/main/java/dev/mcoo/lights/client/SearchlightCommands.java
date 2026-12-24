package dev.mcoo.lights.client;

import java.util.List;

/**
 * 光束灯面板与复制器共用的 {@code /trigger} 命令生成。
 *
 * <p>这里只负责“发什么”；什么时候发（面板防抖、复制器跳过同值字段）由调用方决定。
 * 张角/射程必须成对且 {@code fov} 在前：数据包只按 {@code airport.range} 轮询，
 * {@code fov} 单独到达时不会被消费（D61）。顺序由 {@link #beam(int, int)} 统一保证。</p>
 */
public final class SearchlightCommands {
    public static final String OBJECTIVE_UI = "airport.ui";
    public static final String OBJECTIVE_FOV = "airport.fov";
    public static final String OBJECTIVE_RANGE = "airport.range";
    public static final String OBJECTIVE_BRIGHTNESS = "airport.beamlight";

    private SearchlightCommands() {
    }

    /** 一条绝对动作命令（开关 / 转向等直接动作号）。 */
    public static String trigger(String objective, int value) {
        return "trigger " + objective + " set " + value;
    }

    /** 按型号的档位表把角度量化/夹取，再生成对应的俯仰动作命令。 */
    public static String tilt(SearchlightModel model, float degrees) {
        return trigger(OBJECTIVE_UI, model.pitch().nearest(degrees).action());
    }

    /**
     * 生成张角/射程两条命令：**先 fov 后 range**。
     *
     * <p>调用方必须先判断这两个字段至少有一个需要发送；返回列表始终是两条，因为数据包
     * 只按 range 消费，单独发 fov 不会生效。</p>
     */
    public static List<String> beam(int angleDegrees, int rangeBlocks) {
        return List.of(
                trigger(OBJECTIVE_FOV, angleDegrees),
                trigger(OBJECTIVE_RANGE, rangeBlocks));
    }

    /** 亮度独立通道（不影响张角/射程的轮询）。 */
    public static String brightness(int percent) {
        return trigger(OBJECTIVE_BRIGHTNESS, percent);
    }
}
