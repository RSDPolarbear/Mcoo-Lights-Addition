# 2027-01-01 — 闪黑帧真正根因：`setScreenAndShow` 强制帧跳过世界渲染（客户端 27.1.8）

## 1. 27.1.7 之后仍复现

- 用户报告：换上 27.1.7 后“感觉还是会闪一下”，要求到 CoCo（Alioth）找类似案例。
- 核对主实例：`[墨客小筑]mcoo-lights-client-27.1.7+mc26.2.jar`（165160 字节，
  20:37:46 安装），同时 MFS 已是 **26.19.10**（含切屏修复）、HiOre **26.88.115**、
  Clair de Mcoo 6.0.11、Iris 1.11.2；主日志 21:00:13 记录
  `Using shaderpack: ComplementaryReimagined_r5.10 + EuphoriaPatches_1.11.2`。
- 主日志 21:26:26–21:30:18 共 **43 次** `screen host attached to ClientRenderPanelScreen`
  （L 面板），21:26 期间还打开过 HiOre 模组中心、MFS 的 `HiOreSimpleScreen`、
  `AerobaticsScreen` 等。MFS 已是修复版，而 L 面板的入口仍是旧写法。

## 2. CoCo / Alioth 同类案例

用 `alioth.py recommend iris 黑帧 UI 模糊 --stack Minecraft --version 26.2 --auto`
与 `search 'setScreenAndShow'` 检索到：

- **MFS `#1315`**「透明模组 UI 打开时闪黑帧：setScreenAndShow 强制帧跳过世界渲染」：
  开关光影都能复现，不是 Iris/HiOre 模糊问题。修复为新增 `ScreenSwitch.show` 调
  `Gui.setScreen`，替换自有 Java 代码 **19 处 / 8 个文件**；验证 40 次 UI 打开 0 暗帧
  （MFS 仓库提交 `498cb81`，证据 `Mcoo-Flight-Simulator/tests/logs/26.19.10-ui-black-frame-iris.md`）。
- **Clair de Mcoo `#1266`**「透明设置页打开首帧实景变黑」：同一根因，
  `Minecraft.setScreenAndShow` 在 `gui.setScreen` 后强制 `renderFrame(false)`，该帧没有世界背景；
  修复为客户端线程调用 `Minecraft.gui.setScreen`。
- **HiOre `#1336`**「模组中心切屏黑底的归因与逐帧验证」：复核 `#1266`、`#1315`；
  26.2 模组中心只执行接入方回调，若回调使用 `setScreenAndShow`，就会插入
  `renderFrame(false)`：已清屏却跳过 `renderLevel`，面板仍可见。改用 `gui.setScreen`。

26.2 字节码复核（PCL 版本 jar `Minecraft.class`）也确认：

```text
setScreenAndShow(Screen):
    Gui.setScreen(screen)
    renderFrame(false)      // 强制帧，advanceGameTime=false → GameRenderer.extract 跳过世界提取
```

因此这**不是 Iris 特有**；Iris 只是让“透明/半透明面板后没有世界”的一帧更显眼。

## 3. 根因与修复

- 扫描 `client/src/main/java`，27.1.7 仍有 4 处 `setScreenAndShow`：
  - `ClientRenderPanelUi.open()`（L 面板入口）——实际打开路径；
  - `SearchlightUi.open()`（单灯面板入口）——实际打开路径；
  - `ClientRenderPanelScreen.HostImpl.closeAction` 与
    `SearchlightPanelScreen.LampSession.closeAction` 的默认值（会被 `setCloseAction` 覆盖，
    一处未被使用，一处指向 `onClose`）。
- 新增 `client/src/main/java/dev/mcoo/lights/ui/ScreenSwitch.java`：
  ```java
  public static void show(Minecraft minecraft, Screen screen) {
      if (minecraft == null) return;
      minecraft.gui.setScreen(screen);
  }
  ```
  4 处全部改为 `ScreenSwitch.show(...)`；扫描自有 Java 代码不再有真实
  `setScreenAndShow` 调用（仅 `ScreenSwitch` 的 Javadoc 提到该名字）。
- 版本 `client/VERSION` → **27.1.8**；数据包 `26.46.1` 未改；协议、面板内容、渲染未改。

### 对 27.1.6 / 27.1.7 的更正

- 27.1.6 让两个面板在 Iris 下 `blurBackground()` 返回 false；27.1.7 又加
  `GameRendererBlurMixin`，在 Iris 下取消所有非原版界面的 `processBlurEffect()`。
  二者是根据“关掉模糊后最小环境不再出现暗帧”做的症状处理，**没有移除强制帧**；
  主实例 27.1.7 仍能快速复现即证明未触达根因。
- 具体到 26.2：强制帧里清屏后跳过世界提取，模糊 pass 失去正常世界输入，才把背景画黑。
  根因修复后强制帧不存在，模糊可以按原设计执行。
- 27.1.8 已撤销上述两处模糊屏蔽：两个面板恢复继承 HiOre 默认 `blurBackground()`，
  删除 `GameRendererBlurMixin` 及 `mcoo_lights.mixins.json` 中的注册；Iris 下菜单背景
  恢复原本的高斯模糊。27.1.6 / 27.1.7 的 Release 与历史证据保留为历史记录。

## 4. 构建

环境：JDK 25、Gradle 9.9.1、MC 26.2 / Fabric、HiOre compileOnly `26.74.100+26.2`。

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
```

- `BUILD SUCCESSFUL`；`hioreValidateVue` 通过；产物
  `client/build/libs/mcoo-lights-client-27.1.8+mc26.2.jar`
  - 164524 字节
  - SHA-1 `56ff07078c7e780256eecb75b3009f30a0b76c47`
  - SHA-256 `0998797b81dbf2fb4054630bb3e5455a601b4f6e0d44b06508226fde696a18f9`
- jar 74 项，`dev/hiore/`、`.vue`、`.cjs`、`node_modules`、`GameRendererBlurMixin` 均为 0；
  `ScreenSwitch.class` 在 jar 内；`mcoo_lights.mixins.json` 已无 `GameRendererBlurMixin`。

## 5. 隔离实机验证

环境：隔离 profile `E:\Harness\_test_lights_iris`；客户端 27.1.8；
HiOre 26.88.115、Iris 1.11.2、Sodium 0.9.1、ComplementaryReimagined_r5.10、
Clair de Mcoo 6.0.11、Fabric API 0.160.0；测试服 `127.0.0.1:25566`（数据包 26.46.1、
`world-clean`、白天晴天），玩家 `BeamTest`；测试服与测试客户端均为独立进程/窗口，
主 PCL 未改动。抓帧 `capture.py` 以 mss 抓客户区 1540×911（约 33–40 fps），
报警条件 `mean < 45` 或 `dark(<12) > 0.25`；27.1.5 历史暗帧为 mean 26.54、dark 0.5256。

| 场景 | 操作 | 抓帧 | 暗帧 | 最低整窗平均 | 证据 |
| :--- | :--- | ---: | ---: | ---: | :--- |
| 光影开（`Using shaderpack: ComplementaryReimagined_r5.10.zip`） | L 面板↔模组中心：12 轮 L 开/关 + 3 轮模组中心往返；日志 19 次 L 面板、3 次模组中心挂载（含首开/返回） | 1142 | **0** | 81.24 | `2027-01-01_光影UI黑帧/run12/trace.json` |
| 光影开 | 单灯面板：Escape×10 + 「完成」×6，共 16 次开/关（日志 17 次挂载，含首开） | 829 | **0** | 82.73 | `.../run13/trace.json` |
| 光影关（`Shaders are disabled because enableShaders is set to false in iris.properties`） | L 面板↔模组中心：12 轮 L 开/关 + 3 轮模组中心往返；日志 18 次 L 面板、3 次模组中心挂载 | 1195 | **0** | 79.83 | `.../run14/trace.json` |
| 光影关 | 单灯面板：Escape×10 + 「完成」×6，共 16 次开/关（日志 17 次挂载，含首开） | 1003 | **0** | 80.14 | `.../run15/trace.json` |

- 合计 **4169 帧、0 暗帧**；面板打开状态整窗平均 79.8–82.9，正常世界帧约 145–165。
- 启动日志（21:34:59）出现 `- mcoo_lights 27.1.8+mc26.2`、
  `Mcoo Lights Client 已加载`、21:35:02 `Using shaderpack: ComplementaryReimagined_r5.10.zip`；
  无 Mixin 加载/注入错误，日志中不再出现 `Mixing GameRendererBlurMixin`。
- 画面确认：Iris 开光影时 L 面板与单灯面板背景重新为模糊世界（27.1.8 恢复了原设计），
  不再是 27.1.6/27.1.7 的清晰背景；关闭光影时同样正常。
  - `2027-01-01-l-panel-blur-27.1.8-iris.png`
  - `2027-01-01-single-lamp-blur-27.1.8-iris.png`
  - `2027-01-01-single-lamp-27.1.8-noshader.png`
- 测试结束后停止测试客户端与测试服；测试 profile 的 `iris.properties` 恢复
  `enableShaders=true`，保留 27.1.8 + HiOre 26.88.115 + Clair 6.0.11 供后续回归。

## 6. 变更文件

- `client/src/main/java/dev/mcoo/lights/ui/ScreenSwitch.java`（新增）
- `client/src/main/java/dev/mcoo/lights/ui/ClientRenderPanelUi.java`
- `client/src/main/java/dev/mcoo/lights/ui/SearchlightUi.java`
- `client/src/main/java/dev/mcoo/lights/ui/ClientRenderPanelScreen.java`
- `client/src/main/java/dev/mcoo/lights/ui/SearchlightPanelScreen.java`
- `client/src/main/java/dev/mcoo/lights/mixin/GameRendererBlurMixin.java`（删除）
- `client/src/main/resources/mcoo_lights.mixins.json`
- `client/VERSION` → `27.1.8`
- 文档：`client/AGENTS.md`、`client/docs/HIORE-UI-CONTRACT.md`、
  `client/docs/CLIENT-SETTINGS-PANEL.md`、`client/docs/SEARCHLIGHT-PANEL.md`、
  `docs/NEW-SESSION.md`、`PLAN.md`、`README.md`、`docs/DEPLOY.md`
