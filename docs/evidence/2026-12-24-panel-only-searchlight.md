# 2026-12-24 — 单灯控制面板只对光束灯家族打开（客户端 26.12.27，D72）

## 1. 需求与根因

用户 2026-12-24：大光束灯是独立面板，光束灯 / 小光束灯共用另一个面板，其他灯没有面板；目前其他灯也能被点开，要求不要让其他灯打开面板。

- 数据包 `convert_now.mcfunction` 给普通机场灯 / PAPI 召唤的通用交互箱是 **0.5×0.5**（`Tags:["airport_lamp"]`）。
- 26.26.0 前的老光束灯有一个 **0.5×0.5** 灯头箱（另有 0.5×0.25 底座箱、0.375×0.25 后盖箱）。
- 客户端 `SearchlightUi.isSearchlightBox` 只按交互箱尺寸识别（客户端读不到实体 Tags），
  `0.5×0.5` 同时命中普通灯的通用箱，所以右键普通机场灯 / PAPI 也会弹出光束灯面板。
- 其余光束灯尺寸（0.5×0.25、0.25×0.125、0.65×0.325）当前只有光束灯使用。

## 2. 修改

- `client/src/main/java/dev/mcoo/lights/ui/SearchlightUi.java`
  - `isSearchlightBox` 在尺寸匹配后增加 `hasSearchlightLampInBlock`：
    要求**同格**存在 `Display.BlockDisplay` 且 `SearchlightCone.extract(display) != null`。
  - `SearchlightCone.extract` 的识别条件就是三种光束灯灯罩：黄混凝土（旧 1.0× / 小 0.5×）或白染色玻璃（兼容白混凝土）
    + 灯罩 scale 为基准 `(0.3125, 0.3125, 0.0625)` 的 1.0× / 0.5× / 1.3× 三档。普通灯的灯罩 scale/材质不会命中。
  - **保留**老光束灯的 0.5×0.5 / 0.375×0.25 额外箱尺寸：同格有光束灯灯罩时仍可打开面板；
    只有"尺寸对了但同格没有光束灯灯罩"的箱（普通灯通用箱）被拒绝。
- `client/src/main/java/dev/mcoo/lights/mixin/SearchlightPanelMixin.java`
  - 判定只算一次（`boolean box = SearchlightUi.isSearchlightBox(entity)`），潜行回收照旧放行。
- 客户端版本 `client/VERSION`：`26.12.26` → **`26.12.27`**。
- 数据包无改动：仍为 **26.37.0**（`dist` SHA-1 `a50fc7c1`）。

## 3. 实机验证

测试服：`E:\Minecraft\PCL\airport-test-server`（25566，world-clean）。RCON 建立测试场：
`x=1196/1200/1204/1208, y=200, z=300`，平台在 `y=199`；四盏灯分别为
`白色跑道边线灯`（普通灯）、`光束灯`、`小光束灯`、`大光束灯`。

RCON 查交互箱（均与各自灯同格）：

```text
1196 普通灯     交互箱 width=0.5f, height=0.5f   # 与老灯头箱同尺寸的通用箱
1200 光束灯     width=0.5f, height=0.25f
1204 小光束灯   width=0.25f, height=0.125f
1208 大光束灯   width=0.65f, height=0.325f
```

客户端装入 `mcoo-lights-client-26.12.27+mc26.2.jar` 启动，日志：
`Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）；L = 客户端渲染面板`，
无 `mcoo_lights` Mixin / 加载报错。

### 3.1 三种光束灯仍能打开面板

用 `tp` 把玩家放到目标灯正前方 3 格、按交互箱中心算 yaw/pitch，再用同一个右键脚本点击。
旧 / 小 / 大三种光束灯分别打开 7 段 / 7 段 / 13 段面板（大灯 480 宽）：

![光束灯（旧 1.0×）面板](./2026-12-24-panel-only-searchlight-old.png)
![小光束灯面板](./2026-12-24-panel-only-searchlight-small.png)
![大光束灯 13 段面板](./2026-12-24-panel-only-searchlight-large.png)

HiOre 日志对应三次打开（`screen host attached to SearchlightPanelScreen`）：

```text
[16:51:29] [Render thread/INFO]: [hiore] screen host attached to SearchlightPanelScreen
[16:51:42] [Render thread/INFO]: [hiore] scene unmounted from SearchlightPanelScreen
[16:51:47] [Render thread/INFO]: [hiore] screen host attached to SearchlightPanelScreen
[16:51:58] [Render thread/INFO]: [hiore] scene unmounted from SearchlightPanelScreen
[16:52:04] [Render thread/INFO]: [hiore] screen host attached to SearchlightPanelScreen
[16:52:15] [Render thread/INFO]: [hiore] scene unmounted from SearchlightPanelScreen
```

### 3.2 普通灯 0.5×0.5 通用箱不再打开面板

同样传送到 `1196.5 200 303.5`、瞄准普通灯 0.5×0.5 交互箱中心，右键 **3 次**：
没有面板、也没有新的 `screen host attached to SearchlightPanelScreen` 日志。
（同一右键脚本在前面三种光束灯上能正常开面板，证明点击路径一致。）

![普通灯右键 3 次：无面板](./2026-12-24-panel-only-searchlight-ordinary.png)

### 3.3 老灯额外箱兼容

给旧 `光束灯` 同格临时补一个老式 0.5×0.5 灯头箱
（`summon interaction 1200.5 200.25 300.5 {width:0.5f,height:0.5f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_aim"]}`），
右键仍打开面板（日志 `[16:53:40] ... screen host attached to SearchlightPanelScreen`）：

![老灯额外 0.5×0.5 头箱仍打开面板](./2026-12-24-panel-only-searchlight-legacy-box.png)

说明这次只拦"同格没有光束灯灯罩的普通灯通用箱"，老存档的额外点击箱不回归。

### 3.4 清理

测试场的 25 个 `block_display`、4 个 `interaction`、平台方块和 forceload 已移除，
玩家传送回世界出生点 `(0.5, 100, 2.5)`；测试客户端进程已退出，测试服保持运行（25566，0 人）。

## 4. 产物

```text
client/build/libs/mcoo-lights-client-26.12.27+mc26.2.jar   99318 bytes
SHA-1  4e3c139e529c994b4a126d338461b98fd295e1c1
```

- 客户端版本：26.12.26 → **26.12.27**（`client/VERSION`）。
- 数据包版本不变：26.37.0（本地构建，未发布；`dist/Mcoo-Lights-addition-26.37.0-datapack.zip`）。
- 测试客户端 mods 目录已换装 `[墨客小筑]mcoo-lights-client-26.12.27+mc26.2.jar`。

## 5. 备注

- 纯客户端行为：未装模组的玩家、以及数据包原生右键交互完全不受影响。
- 面板内容 / 尺寸 / 动作协议未改；大灯仍是 480×180、13 段，旧/小仍是 320×180、7 段。
- `SearchlightCopyTool` 的 `findLamp` 本来就按同格灯罩识别，不依赖交互箱尺寸，不需要改。
