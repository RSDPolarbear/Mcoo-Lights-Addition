# Mcoo Lights Client

[Mcoo-Lights-Addition](../README.md) 灯光数据包仓库里的**客户端模组子项目**（目录 `client/`）。

> 版本跟随仓库根 `VERSION`（与数据包同号，发布时一起升）　|　Minecraft **26.2**　|　Fabric　|　**服务端不用装**

## 功能

### PAPI 灯头逐人着色

PAPI 灯（数据包 26.8.0+）的 4 个灯头在服务端只按"最近玩家"更新红/白。
本模组在客户端每帧按**你自己的**视线高度重新判色，所以：

- 多人同时看同一台 PAPI，每个人看到的红白各自正确；
- 服务端仍然保持数据包原有的兜底逻辑，**没装的玩家完全不受影响**；
- 不改变灯的任何几何、材质和数据包行为。

判定规则与数据包完全一致：下滑角阈值 `6.2° / 4.6° / 1.4° / -0.2°`（灯头 i0..i3），
视线角大于阈值 → 白，否则 → 红；只对灯面正面生效，背面保持上一次颜色。

### 探照灯长光束

数据包的 25 号探照灯只发约 11 格的服务端粒子（所有玩家可见）。装了本模组的玩家会额外看到：

- 一条 **30 格**的暖白锥形光束（每 2 tick 补间撒点，比服务端粒子更连续、更远）；
- 灯口有 2 颗火星；
- 关灯（灯罩亮度 2）时自动不画。

只读客户端同步的数据（灯罩方块 + `transformation` + `brightness`），不改服务端、不发网络包；
没装的玩家看到的就是数据包原本的短光束。契约见 `docs/SEARCHLIGHT-BEAM.md`。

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

删掉 jar 即可。没有任何持久化数据、配置或存档改动。

## 许可

MIT。PAPI 规则代码取自 Mcoo Flight Simulator 26.4.0，见 `NOTICE.md`。
