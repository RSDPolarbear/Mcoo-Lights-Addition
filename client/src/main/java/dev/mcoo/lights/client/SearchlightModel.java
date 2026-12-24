package dev.mcoo.lights.client;

import java.util.List;

/**
 * 光束灯家族在客户端发 trigger 时的型号规格：型号 → 俯仰档位表（角度 + {@code airport.ui} 动作号）。
 *
 * <p>面板生成按钮、面板读回选中档位、复制器把剪贴板角度贴到目标灯，都只查这一张表；
 * 不再各自维护动作起始号、中点档、档数或 {@code round(角度 / 15) + 中点}。改档位或动作号时，
 * 这里与数据包 {@code ui_apply.mcfunction} 一起改。旧 1.0× 与小 0.5× 共用 7 档表，
 * 大 1.3× 与 26 号激光灯共用 13 档表；激光灯没有张角。</p>
 *
 * <p>这里只放客户端发命令所需的规格，不读取实体、不参与渲染；调用方先用
 * {@link SearchlightCone.BeamState} 识别灯罩，再用 {@link #fromLens(float, boolean)} 选型号。</p>
 */
public enum SearchlightModel {
    LEGACY(true, PitchScale.SEVEN),
    SMALL(true, PitchScale.SEVEN),
    LARGE(true, PitchScale.THIRTEEN),
    LASER(false, PitchScale.THIRTEEN);

    private final boolean hasCone;
    private final PitchScale pitch;

    SearchlightModel(boolean hasCone, PitchScale pitch) {
        this.hasCone = hasCone;
        this.pitch = pitch;
    }

    /** 是否有张角这个参数；26 号激光灯固定为无张角（面板隐藏张角行）。 */
    public boolean hasCone() {
        return this.hasCone;
    }

    /** 俯仰档位表（角度与动作号为一一对应）。 */
    public PitchScale pitch() {
        return this.pitch;
    }

    /**
     * 从灯罩识别结果选型号。沿用 26.12.25 复制器的判断：只有 1.3× 算大灯 13 档；
     * 老 1.0× 与小 0.5× 都走 7 档。激光灯必须显式传入，不能只靠 1.3× 与普通大灯混用。
     */
    public static SearchlightModel fromLens(float modelScale, boolean laser) {
        if (laser) {
            return LASER;
        }
        if (modelScale > 1.0f) {
            return LARGE;
        }
        if (modelScale < 0.75f) {
            return SMALL;
        }
        return LEGACY;
    }

    /**
     * 一组固定俯仰档位。
     *
     * <p>角度按升序排列。{@link #nearest(float)} 按绝对差取最近档；等距时取较高的角度，
     * 与旧实现 {@code Math.round(角度 / 15) + 中点} 的取整方向一致。</p>
     */
    public enum PitchScale {
        SEVEN(
                new PitchStop(-45, 10),
                new PitchStop(-30, 11),
                new PitchStop(-15, 12),
                new PitchStop(0, 13),
                new PitchStop(15, 14),
                new PitchStop(30, 15),
                new PitchStop(45, 16)),
        THIRTEEN(
                new PitchStop(-90, 17),
                new PitchStop(-75, 18),
                new PitchStop(-60, 19),
                new PitchStop(-45, 20),
                new PitchStop(-30, 21),
                new PitchStop(-15, 22),
                new PitchStop(0, 23),
                new PitchStop(15, 24),
                new PitchStop(30, 25),
                new PitchStop(45, 26),
                new PitchStop(60, 27),
                new PitchStop(75, 28),
                new PitchStop(90, 29));

        private final List<PitchStop> stops;

        PitchScale(PitchStop... stops) {
            this.stops = List.of(stops);
        }

        /** 档位按角度升序；用于面板生成按钮。 */
        public List<PitchStop> stops() {
            return this.stops;
        }

        /** 角度所在的最近档位下标；越界自动夹到首/末档。 */
        public int nearestIndex(float degrees) {
            int best = 0;
            float bestDiff = Float.MAX_VALUE;
            for (int i = 0; i < this.stops.size(); i++) {
                float diff = Math.abs(this.stops.get(i).degrees() - degrees);
                if (diff <= bestDiff) {
                    bestDiff = diff;
                    best = i;
                }
            }
            return best;
        }

        /** 角度所在的最近档位；用于复制器按目标灯规格量化/夹取。 */
        public PitchStop nearest(float degrees) {
            return this.stops.get(nearestIndex(degrees));
        }
    }

    /** 一个俯仰档位：显示角度与该档对应的 {@code airport.ui} 动作号。 */
    public record PitchStop(int degrees, int action) {
    }
}
