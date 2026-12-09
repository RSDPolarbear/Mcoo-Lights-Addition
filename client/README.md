# Mcoo Lights Client

[Mcoo-Lights-Addition](../README.md) 灯光数据包仓库里的**客户端模组子项目**（目录 `client/`）。

> 客户端版本独立维护（`client/VERSION`，当前 `26.12.9`）　|　Minecraft **26.2**　|　Fabric　|　**服务端不用装**

## 功能

### PAPI 灯头逐人着色

PAPI 灯（数据包 26.8.0+）的 4 个灯头在服务端只按"最近玩家"更新红/白。
本模组在客户端每帧按**你自己的**视线高度重新判色，所以：

- 多人同时看同一台 PAPI，每个人看到的红白各自正确；
- 服务端仍然保持数据包原有的兜底逻辑，**没装的玩家完全不受影响**；
- 不改变灯的任何几何、材质和数据包行为。

判定规则与数据包完全一致：下滑角阈值 `6.2° / 4.6° / 1.4° / -0.2°`（灯头 i0..i3），
视线角大于阈值 → 白，否则 → 红；只对灯面正面生效，背面保持上一次颜色。

### 探照灯锥形光束 + 控制面板

数据包 26.25.0+ 的 25 号探照灯只有灯体，**光束完全由本模组在客户端绘制**：

- 3 层锥面（自建无雾管线），右键灯开 HiOre 面板可调**电源 / 转向 / 俯仰 / 射程 / 张角**；
- **支持 Iris 光影**：开着 shaderpack 时自动改用原版自发光半透明渲染（自建管线不被 shaderpack 支持），
  光柱在光影下照常可见；不开光影仍走自建无雾管线；
- 射程 10..100 格（默认 **50**）、张角 15/30/45/60°（默认 **45°**），**每盏灯单独存**在客户端
  `config/mcoo_lights_beam.txt`；只影响你自己的画面，不同步给别人、不写进灯；
- 回收灯后客户端会在 **2~6 秒**内自动清掉对应条目（面板打开时也会校验），同坐标放新灯回到默认值；
- 只校验玩家周围 64 格内、区块已加载的灯，**不会为了校验加载区块**；
- 关灯（灯罩亮度 2）时不画光束；没装模组的玩家只看得到灯体。

只读客户端同步的数据（灯罩方块 + `transformation` + `brightness`），不改服务端、不发网络包。
契约见 `docs/SEARCHLIGHT-BEAM.md`、`docs/SEARCHLIGHT-PANEL.md`。

## 安装

1. 安装 **Fabric Loader ≥ 0.19.2**（Minecraft **26.2**）；
2. Java **25**；
3. 把 `mcoo-lights-client-<VERSION>+mc26.2.jar` 放进 `mods/`；
4. 进游戏即可，**不需要装 Fabric API**，**服务端也不需要装**。

## 要求

- 数据包：**Mcoo-Lights-Addition 26.8.0 或更高**（PAPI 灯头是 `white_concrete` / `red_concrete`、`scale = [0.6, 0.6, 0.075]`）。
  更早的灯头（`light[level=8]` / `cave_air`）不会被覆盖，会退回服务端兜底。
- 探照灯长光束需要数据包 **26.25.0 或更高**（25 号灯罩 `yellow_concrete`、`scale = [0.3125, 0.3125, 0.0625]`）。
- 只支持客户端；装在服务端上不会生效（`environment: client`）。

## 兼容

- **不要和 Mcoo Flight Simulator 同时安装**（在 MFS 移除它自带的 PAPI 覆盖之前）：
  两个模组都会改写同一个 `blockRenderState()` 路径，行为不可预期。
- 与光影基本无关（只替换方块渲染状态，不碰 shader）。
- 不需要 Fabric API、HiOre、ModMenu。

## 卸载

删掉 jar 即可。唯一持久化数据是 `config/mcoo_lights_beam.txt`（探照灯每灯射程/张角），
删不删都不影响游戏本身。

## 许可

MIT。PAPI 规则代码取自 Mcoo Flight Simulator 26.4.0，见 `NOTICE.md`。
