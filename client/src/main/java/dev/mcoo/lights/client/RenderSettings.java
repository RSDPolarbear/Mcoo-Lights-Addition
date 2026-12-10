package dev.mcoo.lights.client;

import dev.mcoo.lights.McooLightsClient;
import net.fabricmc.loader.api.FabricLoader;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;

/**
 * 客户端渲染开关（L 键面板里的「客户端渲染」菜单）。
 *
 * <p>两个开关都只影响**本机画面**，语义统一为“关 = 与没装本模组时完全一样”：</p>
 * <ul>
 *   <li>{@link #isPapiEnabled() PAPI 灯}：关掉后 {@code PapiDisplayMixin} 不再按本地玩家改灯头颜色，
 *       灯头回到服务端同步的红/白（数据包“最近玩家”兜底，也就是没装模组的玩家看到的效果）；</li>
 *   <li>{@link #isSearchlightEnabled() 探照灯}：关掉后不画锥形光束、不算方块遮挡、不扩展剔除盒，
 *       没装模组的玩家看到的就是这种“只有灯体、没有光柱”的效果。</li>
 * </ul>
 *
 * <p>开关存在客户端 {@code config/mcoo_lights_render.txt}（每行 {@code key=true|false}），
 * 启动时读回；没文件或坏行一律按默认值（全开）。渲染线程每帧读，字段用 {@code volatile}。</p>
 *
 * <p>注意：本类**不依赖 Fabric API**，也不和 HiOre 绑定——没装 HiOre 时面板打不开，
 * 但开关值仍然有效（默认全开，通常不需要手动改）。</p>
 */
public final class RenderSettings {
    private static final String FILE_NAME = "mcoo_lights_render.txt";
    private static final String KEY_PAPI = "papi";
    private static final String KEY_SEARCHLIGHT = "searchlight";

    /** PAPI 灯头逐人着色（默认开）。 */
    private static volatile boolean papi = true;
    /** 探照灯锥形光束 + 方块遮挡（默认开）。 */
    private static volatile boolean searchlight = true;

    private RenderSettings() {
    }

    public static boolean isPapiEnabled() {
        return papi;
    }

    public static boolean isSearchlightEnabled() {
        return searchlight;
    }

    /** 面板拨动开关：立即生效并落盘。 */
    public static void setPapi(boolean enabled) {
        if (papi == enabled) {
            return;
        }
        papi = enabled;
        save();
    }

    /** 面板拨动开关：立即生效并落盘。 */
    public static void setSearchlight(boolean enabled) {
        if (searchlight == enabled) {
            return;
        }
        searchlight = enabled;
        save();
    }

    /** 客户端启动时读回上次的开关（坏行/缺项按默认 true）。 */
    public static synchronized void load() {
        Path path = configFile();
        if (!Files.isRegularFile(path)) {
            return;
        }
        try {
            for (String line : Files.readAllLines(path, StandardCharsets.UTF_8)) {
                String trimmed = line.trim();
                if (trimmed.isEmpty() || trimmed.startsWith("#")) {
                    continue;
                }
                int split = trimmed.indexOf('=');
                if (split <= 0) {
                    continue;
                }
                String key = trimmed.substring(0, split).trim().toLowerCase(Locale.ROOT);
                String value = trimmed.substring(split + 1).trim();
                boolean enabled = Boolean.parseBoolean(value);
                if (KEY_PAPI.equals(key)) {
                    papi = enabled;
                } else if (KEY_SEARCHLIGHT.equals(key)) {
                    searchlight = enabled;
                }
            }
            McooLightsClient.LOGGER.info("客户端渲染开关已读取：PAPI={} 探照灯={}", papi, searchlight);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("客户端渲染开关读取失败，使用默认值（全开）", throwable);
        }
    }

    /** 落盘；开关变化频率很低（手点），直接覆盖写。 */
    private static synchronized void save() {
        try {
            Map<String, Boolean> values = new LinkedHashMap<>();
            values.put(KEY_PAPI, papi);
            values.put(KEY_SEARCHLIGHT, searchlight);
            StringBuilder out = new StringBuilder();
            out.append("# mcoo_lights 客户端渲染开关（L 键面板）：false = 与未安装模组的效果一致\n");
            for (Map.Entry<String, Boolean> entry : values.entrySet()) {
                out.append(entry.getKey()).append('=').append(entry.getValue()).append('\n');
            }
            Files.writeString(configFile(), out.toString(), StandardCharsets.UTF_8);
        } catch (Throwable throwable) {
            McooLightsClient.LOGGER.warn("客户端渲染开关保存失败", throwable);
        }
    }

    private static Path configFile() {
        return FabricLoader.getInstance().getConfigDir().resolve(FILE_NAME);
    }
}
