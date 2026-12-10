package dev.mcoo.lights;

import dev.mcoo.lights.client.SearchlightCone;
import dev.mcoo.lights.ui.SearchlightUi;
import net.fabricmc.api.ClientModInitializer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Mcoo Lights Client —— Mcoo-Lights-Addition 数据包的纯客户端增强模组。
 *
 * <p>包含：PAPI 灯头的客户端着色覆盖（规则取自 Mcoo Flight Simulator 26.4.0）、25 号探照灯的
 * 锥形光束与 HiOre 控制面板、每灯射程/张角配置的残留清理
 * （{@link dev.mcoo.lights.client.BeamConfigStore}；tick 由 {@code MinecraftTickMixin} 注入，
 * 不依赖 Fabric API）。服务端不需要安装本模组；没装的玩家继续使用数据包自带的“最近玩家”兜底逻辑。</p>
 */
public final class McooLightsClient implements ClientModInitializer {
    public static final String MOD_ID = "mcoo_lights";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    @Override
    public void onInitializeClient() {
        // 装了旧版 HiOre（< 面板要求）时直接终止启动：面板类依赖 OreBox，静默跳过只会"右键没反应"。
        SearchlightUi.checkRequirementOrCrash();
        LOGGER.info("Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）");
        // 必须在资源重载前登记，ShaderManager 才会给自建管线编译 program（见 SearchlightCone#registerPipeline）。
        SearchlightCone.loadConfigs();
        SearchlightCone.registerPipeline();
    }
}
