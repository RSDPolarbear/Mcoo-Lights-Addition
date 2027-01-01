# PLAN.md — Mcoo-Lights-addition 进度与路线图

> 维护规则：
> 1. 本文件是**唯一活态进度事实源**，原地覆写；完成项只保留单行摘要，不写流水账。
> 6. 任意时刻仅展开 1 个 Active 阶段；其余保持单行概览。
> 3. 不重复粘贴决策表与灯具规格（见 `REQUIREMENTS.md` §7 / §3）。
> 4. 任何验证结论须附 `docs/evidence/` 可复核证据。
> 5. 旧 `STATUS.md` 已于 6066-16-07 并入本文件与 `REQUIREMENTS.md`，不再维护。

---

## 1. 当前状态

- **日期**：2027-01-01
- **版本**：`26.46.1`（唯一事实源 `VERSION`；**已发布 `v26.46.1`**）；客户端 **27.1.8**（已发布纯客户端 **`v27.1.8`**）
- **阶段**：**`v27.1.8` 纯客户端已发布**（Release id `506513616`；`ScreenSwitch.show` 改走 `Gui.setScreen`，移除 `setScreenAndShow` 强制帧；撤销 27.1.6/27.1.7 模糊屏蔽）；数据包最新 Release 仍为 `v26.46.1`（数据包 26.46.1 + 可选客户端 27.1.5，未重传）；隔离实机开关光影四组共 4169 帧 0 暗帧；PCL 主实例已换装 27.1.8（2027-01-01，用户关闭游戏后由助手备份 27.1.7 并替换），待用户启动确认
- **下一轮**：等待用户启动已换装 27.1.8 的 PCL 后确认黑帧消失；若仍出现请确认具体界面（是否为其它模组自己的 `setScreenAndShow`）。后续可选：`/trigger` 服务端日志噪声 / 客户端模组多人验证 / 总线值手动清空入口；激光灯后续（墙装/多色/可调）待用户提需求。PCL 主实例已换装 27.1.8（旧 27.1.7 备份在 `mods\.mcoo-backups`）；测试 profile `_test_lights_iris` 已装 27.1.8 + HiOre 26.88.115 + Iris/Sodium/Complementary + Clair de Mcoo 6.0.11（仅测试）
- **待确认（许可证）**：GitHub 仓库为 public；客户端 `client/` 已明确 GPL-3.0-only（`client/LICENSE`、`fabric.mod.json`）。根目录没有 `LICENSE`，GitHub API `license=null`、`/license` 404；数据包是否同样按 GPL-3.0-only 授权、是否在根目录补统一 `LICENSE` 待用户确认，未改任何许可文件
- **仓库**：`E:\Harness\Mcoo-Lights-Addition`（`main` 已推送至 `deff5c6`；最新 Release **`v27.1.8`** 纯客户端，id `506513616`，tag 指向 `deff5c6`；数据包最新 Release 仍为 **`v26.46.1`**（数据包 26.46.1 + 可选客户端 27.1.5）；上一纯客户端 Release **`v27.1.7`**；上一数据包 Release **`v26.46.0`**）；已发布 tag **`v27.1.8`**、**`v27.1.7`**、**`v27.1.6`**、**`v26.46.1`**、**`v27.1.4`** 等：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases
- **文档**：三件套 + `docs/HYBRID-LAMP.md`（混合方案）+ `client/`（客户端模组子项目，PAPI 每帧着色 / 光束灯面板 / HiOre 2.0 Vue AOT UI，D40 起；UI 契约 `client/docs/HIORE-UI-CONTRACT.md`）+ `tools/gen_*.py` 生成器/自检；旧单模型版推导保留在 `docs/SIGNAL-LAMP.md` 作历史基线。

---

## 6. 路线图

### 已完成

- [x] **接入 Alioth 项目经验中枢（2027-01-01）**：在 https://co.alioth.team 建立独立项目 `mcoo-lights-addition`（Mcoo Lights Addition，负责人 RSDPolarbear，maintain / active），填入简介/技术路线/标签/GitHub 链接；上传本轮已验证经验 `#1272`（客户端 27.1.6 更新日志）、`#1273`（Iris 光影下 HiOre UI 单帧黑背景踩坑，含 `/a/72`、`/a/73` 对照图）、`#1280`（`v27.1.6` 发布日志）与项目经验总结 `#1282`–`#1286`（数据包/客户端边界、HiOre Vue AOT、Iris 兼容、单帧抓帧方法、Iris 模糊取舍）；收尾上传与**每次发版自动总结**规则写入根 `AGENTS.md` §9 与 `docs/NEW-SESSION.md` §0。用户已开放站内全部权限，后续复杂任务/阻塞先检索经验、技能与工具（`recommend --auto --host deepseek-harness`、`skills`、`tools`），再按需登记或使用。工具装在 DSH 技能 `E:\Harness\.dsh\skills\alioth\`，令牌只存 `~/.alioth/config.json`。后续登记：`#1334`（v27.1.7 发布）、`#1335`（模糊兜底，已补更正）、`#1342`（v27.1.8 发布）、`#1343`（`setScreenAndShow` 强制帧根因）；`#1273` 已补更正，`#1315` 反馈 helpful；项目简介与链接已更新至 27.1.8。
- [x] **发布纯客户端 v27.1.8（2027-01-01，最新 Release）**：annotated tag `v27.1.8`（`c38aa92d` → `deff5c6`）；Release id `506513616`（非 draft / 非 prerelease，当前 `/releases/latest`）；唯一附件 `mcoo-lights-client-27.1.8+mc26.2.jar`（164524 字节，SHA-1 `56ff0707…` / SHA-256 `0998797b…`，asset id `983952044`）；下载附件复算全部一致。数据包保持 `v26.46.1`，未追加数据包附件。证据 `docs/evidence/2027-01-01-release-27.1.8.md`
- [x] **客户端 27.1.8 换装 PCL 主实例（2027-01-01）**：用户确认退出游戏后，将主实例 `mods` 中 27.1.7（165160 字节，SHA-1 `64a2edd3…`）移入 `mods\.mcoo-backups\[墨客小筑]mcoo-lights-client-27.1.7+mc26.2.jar`（哈希不变），复制已发布 27.1.8 jar 为 `[墨客小筑]mcoo-lights-client-27.1.8+mc26.2.jar`（164524 字节，SHA-1 `56ff0707…`，SHA-256 `0998797b…`，与 Release 附件一致）；`mods` 根目录只有 1 只本模组客户端 jar，其它模组/配置/存档未动；未自动启动游戏。证据 `docs/evidence/2027-01-01-pcl-install-27.1.8.md`
- [x] **闪黑帧真正根因：`setScreenAndShow` 强制帧（客户端 27.1.8，2027-01-01，已发布 `v27.1.8`）**：用户报告 27.1.7 仍闪；主实例日志 21:26–21:30 连续 43 次打开 `ClientRenderPanelScreen`，MFS 已是 26.19.10、HiOre 26.88.115、Clair 6.0.11。Alioth 检索到 MFS `#1315`、Clair `#1266`、HiOre `#1336`：26.2 的 `Minecraft.setScreenAndShow(screen)` 在 `Gui.setScreen` 后强制 `renderFrame(false)`，该帧跳过世界提取，透明面板闪一帧黑背景，开关光影都能发生，不是 Iris 模糊问题（我方字节码复核一致）。新增 `ui/ScreenSwitch.show` 只调 `Gui.setScreen`，替换 4 处 `setScreenAndShow`（两面板入口 + 两关闭回调默认值），自有代码不再调用；撤销 27.1.6 `blurBackground()` 与 27.1.7 `GameRendererBlurMixin`，恢复 HiOre 默认模糊背景。隔离 HiOre 26.88.115 + Iris 1.11.2 + Sodium 0.9.1 + Complementary + Clair 6.0.11 + 测试服 26.46.1，开关光影各 2 组共 4169 帧 0 暗帧，jar 164524 字节 SHA-1 `56ff0707…`；证据 `docs/evidence/2027-01-01-ui-black-frame-setscreen.md`。
- [x] **发布纯客户端 v27.1.7（2027-01-01，历史 Release，后由 27.1.8 取代）**：annotated tag `v27.1.7`（`61730d12` → `1e7118c`）；Release id `506467888`（非 draft / 非 prerelease）；唯一附件 `mcoo-lights-client-27.1.7+mc26.2.jar`（165160 字节，SHA-1 `64a2edd3…` / SHA-256 `6af4c007…`，asset id `983716864`）；下载附件复算全部一致。数据包保持 `v26.46.1`，未追加数据包附件。证据 `docs/evidence/2027-01-01-release-27.1.7.md`
- [x] **光影下模组界面黑帧兜底（客户端 27.1.7，2027-01-01，历史；判断不完整，27.1.8 已撤销）**：主客户端 27.1.6 仍报黑帧；27.1.6 只覆盖本模组两个面板，HiOre `26.88.115` 的 `HiOreModHubScreen` 仍直接调用模糊、其它 HiOreScreen 子类经 `SceneCompositor` 调 `GameRenderer.processBlurEffect`，Clair `IrisAddonPanelScreen` 也直接调用模糊。新增 `GameRendererBlurMixin`：Iris shaderpack 激活且当前为非原版（非 `net.minecraft.*`）界面时取消 `processBlurEffect`。隔离 HiOre 26.88.115 + Iris + Sodium + Complementary + Clair 6.0.11 实机确认注入、模组中心/Clair 面板背景由模糊变清晰；876 帧 8 轮切换 0 暗帧。Gradle 构建通过，jar 165160 字节 SHA-1 `64a2edd3…`；数据包未改。证据 `docs/evidence/2027-01-01-mod-ui-black-frame-global.md`
- [x] **发布纯客户端 v27.1.6（2027-01-01，上一 Release）**：annotated tag `v27.1.6`（`ae24ec99` → `52c5c9c`）；Release id `506332085`（非 draft / 非 prerelease）；唯一附件 `mcoo-lights-client-27.1.6+mc26.2.jar`（164074 字节，SHA-1 `984b9ea5…` / SHA-256 `d7b3a0a0…`，asset id `982997163`）；下载附件复算全部一致。数据包保持 `v26.46.1`，未追加数据包附件。证据 `docs/evidence/2027-01-01-release-27.1.6.md`
- [x] **光影下打开模组 UI 闪黑帧（客户端 27.1.6，2027-01-01，已发布 `v27.1.6`）**：`HiOreScreen.extractBackground` 每帧请求的 vanilla GUI 模糊 pass 在 Iris shaderpack 下偶尔把面板背后的整片背景输出成黑色一帧（面板中心区保持 35.34）；L 面板与单灯面板重写 `blurBackground()` 为 `!IrisCompat.shadersActive()`，开光影跳过模糊、没开光影保持原样。隔离 Iris 1.11.2 + Sodium 0.9.1 + ComplementaryReimagined_r5.10 + HiOre 26.74.106 + 测试服 26.46.1：原始 27.1.5 共 13 次打开复现 2 次单帧黑（run6 985 帧 / run2 385 帧）；修复构建 10 次打开 0 暗帧（run7 554 帧、run4 877 帧）。Gradle 构建通过，无 Mixin 报错，jar 164074 字节 SHA-1 `984b9ea56b54d8ff72439d580e85452f24aee042`；数据包 26.46.1 未改；主 PCL 仍 27.1.5。证据 `docs/evidence/2027-01-01-ui-black-frame-iris.md`、`docs/evidence/2027-01-01-release-27.1.6.md`
- [x] **发布 v26.46.1 + 可选客户端 27.1.5（2027-01-01，数据包最新 Release）**：推送 `main` 至 `1f2ddd6` 与 annotated tag `v26.46.1`；Release id `506215767`（非 draft / 非 prerelease，现为上一 Release）；数据包附件 `Mcoo-Lights-addition-26.46.1-datapack.zip`（270346 字节，SHA-1 `d0aaea60…` / SHA-256 `74cf24d7…`）、客户端附件 `mcoo-lights-client-27.1.5+mc26.2.jar`（163891 字节，SHA-1 `3569ec4d…` / SHA-256 `ea28920a…`）；下载附件复算全部一致。证据 `docs/evidence/2027-01-01-release-26.46.1.md`
- [x] **客户端 27.1.5 换装 PCL 主实例（2027-01-01）**：用户指示“替换到我的PCL”。将旧 `[墨客小筑]mcoo-lights-client-27.1.4+mc26.2.jar` 移到 `mods\.mcoo-backups\mcoo-lights-client-27.1.4+mc26.2.jar`，装入 `[墨客小筑]mcoo-lights-client-27.1.5+mc26.2.jar`（163891 字节，SHA-1 `3569ec4d…`，与构建产物一致）；mods 中只保留一份本模组客户端 jar；未改其它模组/配置。证据 `docs/evidence/2027-01-01-pcl-install-27.1.5.md`
- [x] **修复光束灯关灯后无法重新开灯（数据包 26.46.1，2027-01-01，已随 v26.46.1 发布）**：26.46.0 的 `search_toggle_at` 在关灯时先调用 `search_power_on_at` 移除 off 标签，随后第二条独立 `execute` 又匹配并调用 `search_power_off_at`。改为先用临时 tag `airport_search_toggle_was_off` 锁存切换前状态，再互斥调用电源函数，末尾清理临时 tag。`tools/build.py` 五道校验通过；测试服实机大/小/激光灯均完成 开→关→开，红石灯亮锁定与 `return 0` 路径不残留临时 tag；隔离客户端 27.1.5 面板关灯后再点电源，等待 2.3 秒仍保持开灯，服务端亮度 `{sky:15,block:15}` 且无 off 标签；测试场清理。产物 158 文件 270346 字节，SHA-1 `d0aaea6059cc700a437de520ff160b8048d2df9d`；证据 `docs/evidence/2027-01-01-searchlight-toggle-fix.md`
- [x] **单灯面板实时刷新（客户端 27.1.5，2027-01-01，已随 v26.46.1 发布）**：Vue 显示值改从 Host getter 读取，`page.sync()` 自动更新标签/滑条/下拉/开关；`LampSession` 每 10 tick 回读灯罩亮度/俯仰与两条共享总线，`OreToggle.setOn` 回填电源；本地编辑 dirty + flush 后 10 tick settle，避免旧总线抢回拖动中的控件。Gradle + `hioreValidateVue OK (2 files)`；隔离 profile + 测试服实机：外部共享值 60°/180 格/65%、外部关灯与 +90° 自动回显；本地射程 69 落 `mcoo_beam 69 60`、俯仰 +15° 仅发 `airport.ui=24`、亮度 118% 落 `mcoo_beam_light 118`；关开面板与模组中心往返正常；小光束灯（7 档）与激光灯（无张角）也在同一最终 jar 打开并刷新共享值；测试场和进程清理。jar 163891 字节，SHA-1 `3569ec4d458d4ee3a16f6d2a3f32b0a60d4c3ec2`；证据 `docs/evidence/2027-01-01-panel-live-refresh.md`。**顺带发现 26.46.0 既有数据包问题**：`search_toggle_at` 关灯后无法重新开灯，已由数据包 26.46.1 修复
- [x] **模组 logo 与 HiOre 菜单图标（客户端 27.1.4，D85，已发布 `v27.1.4`）**：用户提供 `05 Mcoo Lights Client.svg`；保留源 SVG，生成 128×128 RGBA PNG；`fabric.mod.json` 设置标准 `icon`，HiOre 切换菜单 `Entry` 改用 `textureIconId=mcoo_lights:textures/gui/icon.png`（替代 `OreIcons.MENU` 三条杠）。Gradle 构建通过；隔离 profile 临时加载 MFS 依赖，打开 HiOre 抽屉实机确认 Mcoo Lights 前显示新 logo；临时依赖/配置清理；jar 163131 字节，SHA-1 `7aab215cd06f081837b944a1edc3e796b4ed6dcd`；证据 `docs/evidence/2027-01-01-lights-logo.md`、`docs/evidence/2027-01-01-release-27.1.4.md`。
- [x] **淡黄色主题 + 俯仰数值居中（客户端 27.1.3，D84，2027-01-01，已随 v27.1.4 发布）**：`LightsPanelTheme` 背景/卡片色不变，强调色/选中态/开关/滑条/主按钮改淡黄；俯仰数值改 Java slot `OreLabel(TextAlign.CENTER)` 居中并随 `setPitch` 刷新（按钮动态 setText 不重绘的临时方案已撤回）。Gradle + `hioreValidateVue OK (2 files)`；实机 L 渲染页淡黄主题、单灯 +30° 居中、点击 `+` 到 +45° 并仅发 `airport.ui=26`、服务端 `airport_ptilt_p45`；测试场清理；jar 142659 字节，SHA-1 `9ebfe53c021c413c30cb3ff5391c89e8964f8ba5`；证据 `docs/evidence/2027-01-01-yellow-theme-centered-pitch.md`。

- [x] **单灯俯仰步进器 + 防抖（客户端 27.1.2，D83，2027-01-01，已随 v27.1.4 发布）**：HiOre 13 档 dropdown 高 236 设计像素且无滚动，被 512×288 画布裁掉 `+75°`/`+90°`；改为 `− / 当前角度 / +` 步进器，Host `stepPitch`/`pitchLabel` 按型号 7/13 档夹取；俯仰命令 10 tick 防抖、关闭 flush、同档位不重发。Gradle + `hioreValidateVue OK (2 files)`；实机大灯快速连点至 `-90°`/`+90°` 各只发最终 `airport.ui=17`/`29`，小灯至 `+45°` 发 `16`，关闭 flush 发 `28`，无刷命令踢出；测试场清理；jar 141662 字节，SHA-1 `721ad039e40bffe243f1fe935a038e0ee7d4e96d`；证据 `docs/evidence/2027-01-01-pitch-stepper.md`。

- [x] **UI 视觉重塑（客户端 27.1.1，D82，2027-01-01，已随 v27.1.4 发布）**：新增 `LightsPanelTheme`（SOFT 派生深海军蓝 / 信号绿）；L 与单灯面板改为侧栏 + 主区卡片，启用 HarmonyOS Sans HD 并在关闭恢复；L 保留当前页签，单灯固定标题「灯具控制」+ 灯型副标题；修复模组中心返回重挂载后的 AOT 条件组丢失。Gradle + `hioreValidateVue OK (2 files)`；隔离 profile + 测试服实机 L 渲染/关于、模组中心往返、PAPI/精度持久化、大/小/激光面板、射程 `142` 总线 `mcoo_beam 142 45`、右转 `airport.ui=2` → `airport_dir_1`；测试场清理。jar 140676 字节，SHA-1 `f672027b76a1ee26aaebec8062912ca45105d524`；证据 `docs/evidence/2027-01-01-lights-ui-redesign.md`。
- 安装（当时）：主 PCL 实例 `mods` 已替换为 `[墨客小筑]mcoo-lights-client-27.1.4+mc26.2.jar`（163131 字节，SHA-1 `7aab215cd06f081837b944a1edc3e796b4ed6dcd`，与产物一致），旧 jar 已删除；随后用户 2027-01-01 指示换装 27.1.5（见本轮已完成条目）。

- [x] **HiOre 2.0 Vue AOT UI 重塑（客户端 26.12.32，D81，2026-12-30，已随 v27.1.4 发布）**：L 键全局面板和单灯面板改为 `ClientRenderPanel.vue` / `SearchlightPanel.vue` → Vue 3 AOT + Modern 512×288 卡片界面；接入 `HiOreModCatalog.registerLauncher`，模组中心卡片可点击打开 L 面板；`fabric.mod.json` 中文简介两行完整；删除旧 `PanelIcons` / `PanelTheme` 与低层面板；HiOre 最低版本升到 26.74.100（仍可选，无 HiOre 启动/L 回退已验证）。Gradle + `hioreValidateVue` 通过；隔离 profile 实机验证 L/关于/模组中心/大、小、激光面板，开关与精度写盘，射程/亮度/旋转触发共享总线与实体标签。jar 130275 字节，SHA-1 `3851df2d1a690fa1cc957e98c72f9c337a5aefae`；证据 `docs/evidence/2026-12-30-hiore2-vue-ui.md`。

- [x] **发布客户端 v26.12.31（纯客户端，2026-12-25）**：`v26.12.31` 只附 `mcoo-lights-client-26.12.31+mc26.2.jar`（106052 字节，SHA-1 `12150e6c`），Release id `496454723`；数据包保持 26.46.0 不变，未重新上传。已装入 PCL 主实例 `26.2-Fabric 0.19.3\mods`（删除 26.12.30、放入 26.12.31），下次启动生效。发布与复核见 `docs/evidence/2026-12-25-release-26.12.31.md`。

- [x] **客户端光束灯规则整理（客户端 26.12.31，issue #1，2026-12-24）**：新增 `SearchlightModel`（型号规格 + 7/13 档 `角度→动作号` 表 + 是否有张角）与 `SearchlightCommands`（`tilt` / 固定先 fov 后 range 的 `beam` / `brightness`）；面板按钮、读回、复制器量化/夹取及 trigger 文本共用这两处。删掉面板的俯仰数组/动作基址/步长和复制器的档数/中点/基址/量化函数；数据包 26.46.0、动作号 10..16/17..29、协议、存档、布局、发送策略与渲染不变。Gradle 构建通过；独立 Java 规则自检 108 项 PASS、数据包动作表对照 PASS、隔离 profile 启动出现 `Mcoo Lights Client 已加载`。客户端 26.12.31（106052 字节，SHA-1 `12150e6c`）；证据 `docs/evidence/2026-12-24-searchlight-rule-refactor.md`。

- [x] **26 号激光灯定稿（数据包 26.40.0 + 客户端 26.12.29，D74，2026-12-24）**：用户先“增加激光灯”，初版 26.39.0（6 件红激光/仅地面/固定水平）后反馈：默认白色光、无张角（1 像素平行光）、形式与俯仰/旋转同大光束灯、支持地面与吊装。最终实现：激光灯复用 25 号大光束灯 17 件移动头模型，仅灯罩改白石英 `quartz_block`（`airport_light_laser`）；`convert_search_laser(_ceiling)` 复用大灯区域（`airport_kind_search_large(_ceiling)`+`airport_search_size_large`+`airport_laser`），16 向×13 俯仰、0.65×0.325 底座箱、面板/红石/共享总线/复制器全部复用；回收按 `airport_light_laser` 还 `激光灯` 纸（大灯纸名行排除）。客户端 `SearchlightCone` 识别 quartz + scale 0.40625²×0.08125，画 1/16 格宽、无张角的白色平行方柱（单射线遮挡/玻璃染色）；面板隐藏张角行（480×156、6 行）。实机：地面/吊装各 17 展示 + 0.65×0.325 箱、16 档 yaw 16/16、p90/dir_5、墙面不转换、真实潜行右键还 `激光灯` 纸+普通/发光框、激光面板 6 行无张角、大光束灯面板 7 行回归；白墙截断。数据包 26.40.0（156 文件 212163 字节，SHA-1 `17f61cfb`）；客户端 26.12.29（101486 字节，SHA-1 `4f7b9cff`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **26 号激光灯外观改版（数据包 26.41.0 + 客户端 26.12.30，D75，2026-12-24）**：用户看过 26.40.0 大灯共用外观后要求灯箱更扁、灯罩缩成小孔、灯弓更细。`gen_searchlight.py` 新增独立 `LASER_PIECES`（13 件）：沿用大灯底座/提手/枢轴、13 档俯仰、0.65×0.325 箱、面板/共享总线/复制器/回收；灯弓横梁 0.085→0.05、臂厚 0.03→0.018、深度 0.5→0.42；扁黑灯箱 0.46×0.22×0.38、0.20×0.18 小前板、0.125×0.125×0.0625 石英灯孔；新增 `airport_kind_search_laser(_ceiling)` 与独立 `search_apply_pose_laser_*`，大灯区域恢复普通 17 件。客户端 `SearchlightCone` 识别 quartz + 新 scale（`modelScale=1.3`）。实机：13 展示 + 0.65×0.325 箱、16/16 yaw、p90/dir_5、地面/吊装、墙面不转换、潜行右键还 `激光灯` 纸+普通/发光框、面板 6 行无张角、大灯面板 7 行；白墙截断。数据包 26.41.0（158 文件 253772 字节，SHA-1 `2e381f4f`）；客户端 26.12.30（101483 字节，SHA-1 `2c67ceb0`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **26 号激光灯底座/灯弓再简化（数据包 26.42.0 + 客户端 26.12.30，D76，2026-12-24）**：用户继续要求灯弓矮一点细一点、底座简单成一块黑色底板。`LASER_PIECES` 13→10 件：底座灰混凝土+顶缘+提手 → 单块 `black_concrete` 0.75×0.0625×0.5；枢轴 0.57→0.38；横梁 0.05→0.04 高，臂 0.55→0.38 高、0.018→0.016 厚，转轴盖缩小；扁灯箱/小前板/石英灯孔保持不变；独立激光转换/姿态/面板/共享总线/复制器/回收不变，客户端 26.12.30 无需升级。实机：10 展示 + 0.65×0.325 箱、16/16 yaw、p90/dir_5、地面/吊装、墙面不转换、普通/发光框潜行回收、面板 6 行无张角、大灯面板 7 行；白墙截断。数据包 26.42.0（158 文件 252822 字节，SHA-1 `c7714225`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **26 号激光灯灯弓改灰色混凝土（数据包 26.43.0 + 客户端 26.12.30，D77，2026-12-24）**：用户要求灯弓不要铁块、改灰色混凝土。`LASER_PIECES` 的 `yoke`、`arm_l`、`arm_r` 方块 `iron_block`→`gray_concrete`；其余 10 件几何/枢轴/灯箱/小灯孔不变；客户端 26.12.30 无需升级。实机：10 展示 + 0.65×0.325 箱、灯弓 `gray_concrete`、16/16 yaw、p90/dir_5、地面/吊装、墙面不转换、潜行回收、面板 6 行无张角、大灯面板 7 行；数据包 26.43.0（158 文件 252828 字节，SHA-1 `6ac316ae`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **26 号激光灯灯弓厚度恢复、宽度收窄（数据包 26.44.0 + 客户端 26.12.30，D78，2026-12-24）**：用户澄清“细一点”指宽度不是厚度：灯弓厚度恢复原样、宽度收窄。横梁 0.566→0.52、高 0.04→0.05；两臂 X=0.249/0.751、0.018×0.37×0.42；转轴盖恢复 0.02×0.10×0.14 @ x=0.231/0.769；枢轴 0.38、黑底板、扁灯箱、小灯孔不变；客户端 26.12.30 无需升级。实机：10 展示 + 0.65×0.325 箱、灯弓 `gray_concrete`、scale (0.52,0.05,0.42)、16/16 yaw、p90/dir_5、潜行回收；数据包 26.44.0（158 文件 252655 字节，SHA-1 `47bfe080`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **26 号激光灯加长灯箱、内嵌灯孔、灯弓前后宽 4px（数据包 26.45.0 + 客户端 26.12.30，D79，2026-12-24）**：灯箱 `body` 0.46×0.22×0.38→0.46×0.22×0.46；前脸改 4 条灰挡板围出 0.14² 小孔，石英灯孔移到 z=0.29125、前表面比挡板靠后 0.02（不凸出）；灯弓前后宽 Z 0.42→0.25（4 像素，横梁 0.52×0.05×0.25、臂 0.018×0.37×0.25）；保持 X 跨度/厚度/黑底板/枢轴 0.38；件数 10→13；客户端 26.12.30 无需升级。实机：13 展示 + 0.65×0.325 箱、body scale (0.46,0.22,0.46)、yoke scale (0.52,0.05,0.25)、16/16 yaw、p90/dir_5、面板/回收正常；数据包 26.45.0（158 文件 270193 字节，SHA-1 `9688045e`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **26 号激光灯转轴盖改黑色（数据包 26.46.0 + 客户端 26.12.30，D80，2026-12-24）**：用户要求“转轴盖也换成黑色，显眼；只是简单替换”。`axle_l/axle_r` 方块 `gray_concrete`→`black_concrete`，其余 13 件/几何/客户端不变。只做离线校验：`gen_searchlight --check`、`build.py` 通过；数据包 26.46.0（158 文件 270196 字节，SHA-1 `228ccdf4`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

- [x] **发布 v26.46.0 + 客户端 26.12.30（2026-12-24）**：数据包 26.46.0（158 文件，270196 字节，SHA-1 `228ccdf4`，D74–D80）与客户端 26.12.30（101483 字节，SHA-1 `2c67ceb0`，D74–D79）作为同一 Release 的两个资产；Release 页面 https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.46.0 ；证据 `docs/evidence/2026-12-24-release-26.46.0.md`。
- [x] **发布 v26.38.0 + 客户端 26.12.27（2026-12-24）**：数据包 26.38.0（154 文件，210020 字节，SHA-1 `5cefe39e`，D69–D73）与客户端 26.12.27（99318 字节，SHA-1 `4e3c139e`，D69–D72）作为同一 Release 的两个资产；Release id `495893680`，发布页 https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.38.0 ；证据 `docs/evidence/2026-12-24-release-26.38.0.md`。

- [x] **大光束灯分层配色（数据包 26.38.0，D73，2026-12-24）**：用户要求区分灯座/灯弓/灯箱、增加细节层次，随后确认灯箱顶部浅灰混凝土片不要。`tools/gen_searchlight.py` 的 `MOVING_PIECES` 12→**17 件**：灰底座 + 浅灰顶缘 + 铁色提手；铁灰 U 型支架 + 灰色转轴盖；黑灯箱 + 浅灰后盖 + 灰前框 + 白玻璃灯罩 + 白衬板；删除顶盖 `top_cover`，灯箱顶保持黑色。灯罩/枢轴/交互箱/13 档俯仰不变，客户端 26.12.27 不变。实机三盏地面灯共 51 个 `block_display` + 3 个交互箱，斜前/正/侧/背截图确认分层；`--check` 通过（最大 0.966×0.998×0.966 全在格内）；数据包 26.38.0（154 文件，210020 字节，SHA-1 `5cefe39e`）；证据 `docs/evidence/2026-12-24-large-lamp-layers.md`。

- [x] **单灯面板只对光束灯家族打开（客户端 26.12.27，D72，2026-12-24）**：普通机场灯/PAPI 的 0.5×0.5 通用交互箱与老光束灯 0.5×0.5 灯头箱同尺寸，`SearchlightUi.isSearchlightBox` 只看尺寸导致其他灯也弹光束灯面板。修复：尺寸匹配后要求同格存在 `SearchlightCone.extract` 可识别灯罩（黄混凝土 / 白染色玻璃 + 1.0×/0.5×/1.3× scale）；老灯 0.5×0.5/0.375×0.25 额外箱保留（同格有灯罩即可开）。实机：普通灯 0.5×0.5 箱右键 3 次不弹面板（HiOre 无 screen attach）；旧/小/大三灯右键分别打开 7/7/13 段面板；临时补老灯 0.5×0.5 头箱仍可开；测试场清理。数据包 26.37.0 不变；客户端 26.12.27（99318 字节，SHA-1 `4e3c139e`）；证据 `docs/evidence/2026-12-24-panel-only-searchlight.md`。

- [x] **大光束灯移动头（数据包 26.36.0 + 客户端 26.12.25，D70，2026-12-24）**：大灯 1.3× 改 12 件移动头模型（黑壳 `black_concrete` + 内嵌白染色玻璃灯罩 `white_stained_glass` + 前框四条、底座/提手 + 窄 U 型支架 + 灯箱；无独立后盖；灯箱 y 0.32..0.82 / z 0.29..0.85、前后各突出 0.10、灯弓顶 y=0.70 低于灯箱顶 0.82、抬箱 0.02），俯仰 −90°..+90° 7 档每 30°，默认持平；旧/小灯仍 5 件旧模型 −45°..+45° 每 15°。面板 7 个分段按钮按底座箱尺寸切换文案；客户端识别白染色玻璃（兼容白混凝土）+ 1.3×；复制器按目标尺寸夹/量化俯仰。实机：地面/吊装各 12 展示，±90° 方向/标签、`search_set_dir_5`、`/trigger airport.ui 16`、吊装回收/修复通过，旧灯保持黄灯罩；客户端 26.12.25 启动无 Mixin 报错、白玻璃灯罩锥形光束已绘制。数据包 26.36.0（141 文件，163852 字节，SHA-1 `8d3f6b5e`）；客户端 26.12.25（98262 字节，SHA-1 `3e1b4aef`）；证据 `docs/evidence/2026-12-24-searchlight-moving-head.md`。
- [x] **大光束灯俯仰扩展 13 档（数据包 26.37.0 + 客户端 26.12.26，D71，2026-12-24）**：用户要求大灯角度更多、更先进，±15/30/45/60/75/90°。大灯 `LARGE_PITCHES` 7→13 档（每 15°）；旧/小仍 7 档 ±45°；旧动作号 `airport.ui 10..16` 对大灯保留旧 7 角度，新 13 档用 `17..29`；生成 13 个 `search_set_tilt_large_*`；大灯姿态 16×13=208 套；客户端面板大灯 13 段（480×180，旧/小 320×180），复制器大灯 13 档/旧小 7 档。实机：13 档 `-75/-15/+15/+75` 标签/方向、旧动作 11→m60 兼容、12 展示/±90°/回收修复 PASS；客户端面板 13 段点击 +75° 落 `airport_ptilt_p75`。数据包 26.37.0（154 文件 192118 字节，SHA-1 `a50fc7c1`）；客户端 26.12.26（98735 字节，SHA-1 `d9b39bca`）；证据 `docs/evidence/2026-12-24-searchlight-13step-pitch.md`。

- [x] **25 号光束灯三尺寸（数据包 26.35.0 + 客户端 26.12.24，D69，2026-12-24）**：旧 `光束灯` 1.0× 保留；新增 `小光束灯` 0.5×、`大光束灯` 1.3×（同模型整体缩放 + 底座箱 0.5k×0.25k）；客户端识别三档灯罩 scale 并同步缩放锥面顶点后缩量，面板标题/点击箱识别覆盖三尺寸。实机：地面/吊装三纸名转换、尺寸、点击箱、换姿态、回收/修复通过；隔离客户端 profile 启动无 Mixin 报错、截图三尺寸光束。数据包 26.35.0（141 文件，149763 字节，SHA-1 `e050ab41`）；客户端 26.12.24（97532 字节，SHA-1 `07fcdde7`）；证据 `docs/evidence/2026-12-24-searchlight-size-variants.md`。

- [x] **发布 v26.34.0（数据包，2026-12-22）**：9/10 号大灯罩加厚 0.5px（D68）；数据包 26.34.0（133 文件，107871 字节，SHA-1 `fe2bd23b`）作为 Release 资产；客户端 26.12.22 不变（沿用 v26.32.0 附件）。发布页 https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.34.0 ；证据 `docs/evidence/2026-12-22-release-26.34.0.md`。

- [x] **9/10 号大灯罩加厚 0.5px（数据包 26.34.0，D68，2026-12-22）**：侧边短排灯（9）与进近中线灯（10）灯罩底面不动，高度 0.03125→0.0625、中心 y 0.046875→0.0625，顶面从 y=0.0625 抬到 0.09375；只改 `airport_light_red_side` / `airport_light_white_approach` 两条 `scale.y`，底板、水平尺寸与其余 5 种扁平灯不变。证据 `docs/evidence/2026-12-22-flat-big-lens-thickness.md`。

- [x] **发布 v26.33.0（数据包，2026-12-21）**：EMP 清理雪球（D67）；数据包 26.33.0（133 文件，107872 字节，SHA-1 `242445b6`）作为 Release 资产；客户端 26.12.22 不变（沿用 v26.32.0 附件）。发布页 https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.33.0 ；证据 `docs/evidence/2026-12-21-release-26.33.0.md`。

- [x] **EMP 清理雪球（数据包 26.33.0，D67，2026-12-21）**：铁砧改名为 `EMP` 的雪球，由带 `airport_cleaner` 标签的管理员玩家投出；雪球碎掉后，落点 32 格内所有本模组灯光实体（`airport_lamp` / 旧版 `airport_signal_v1` / 老光束灯点击箱 / 两条共享总线）直接删除，不返还纸或展示框。实现：`emp_tick` 维护雪球的 marker 乘客，碎后清场；`emp_is_admin` 用 `execute on origin` 查主人标签（雪球是 Projectile/TraceableEntity，`on owner` 对雪球无效）；`emp_clean` 按标签清场。实机：7 盏测试光束灯与总线被清、40 格外灯保留、无标签/错名不触发、控制实体保留。数据包 26.33.0（133 文件 107872 字节，SHA-1 `242445b6`）；证据 `docs/evidence/2026-12-21-emp-snowball.md`。

- [x] **发布 v26.32.0 + 客户端 26.12.22（2026-12-11）**：数据包 26.32.0（129 文件，105602 字节，SHA-1 `e61b62a4`）+ 客户端 jar 26.12.22（96812 字节，SHA-1 `240ca58e`）作为同一 Release 的两个资产；发布说明覆盖 26.28.0–26.32.0（D60/D61/D63/D64/D65）和客户端 26.12.18–26.12.22。发布页 https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.32.0 ；证据 `docs/evidence/2026-12-11-release-26.32.0.md`。

- [x] **灯光参数复制器（数据包 26.32.0 + 客户端 26.12.22，D65，2026-12-11）**：用户拍板——紫水晶碎片铁砧改名「灯光参数复制器」；复制张角/射程/亮度/绝对朝向/俯仰/开关；粘贴覆盖全部字段；剪贴板只存内存。客户端 `MultiPlayerGameMode.attack` HEAD mixin 识别「工具 + 命中灯」并取消攻击包，潜行复制、普通左键粘贴；数据包新增 `airport.dir`（1..16 绝对朝向）与 `airport.power`（1 开 / 2 关）两条 trigger + `ui_dir_apply` / `ui_power_apply` / `search_power_on/off_at` + 16 个 `search_set_dir_N_lens`（生成器）；俯仰复用 `airport.ui 10..16`；先 fov 后 range。实机：A 灯 60°/180/40%/135°/−30°/关 → 左键 B/C 全部一致、同值粘贴 0 条、只差电源 1 条、吊装灯一致、空剪贴板/无工具/按住左键只一次均通过。证据 `docs/evidence/2026-12-11-searchlight-copy-paste.md`，契约 `client/docs/SEARCHLIGHT-COPY.md`。

- [x] **25 号改名「光束灯」（数据包 26.31.0 + 客户端 26.12.21，D64，2026-12-11）**：只改外部可见名（纸名匹配 2 个 convert 文件 + 回收返还 + 客户端 UI 文案）；内部 `search`/`SEARCHLIGHT-*` 命名不动；**旧纸名「探照灯」不再兼容**（放框保持原样）。实机：旧名不转换、新名 6 件、回收返还 `光束灯` 纸、L 面板显示「光束灯」。证据 `docs/evidence/2026-12-11-searchlight-rename.md`。

- [x] **探照灯光束亮度全服共享（数据包 26.30.0 + 客户端 26.12.20，D63，2026-12-11）**：第二条 0 尺寸总线 `airport_search_bus_light`（`mcoo_beam_light <百分比>`，不动旧 `mcoo_beam` 格式以保兼容）+ `/trigger airport.beamlight` + 面板第七行「亮度」无极滑条（10–150%）+ `apexAlpha × 亮度/100`；两条总线按方块坐标合并、回收一起删。实机：36/100/150% 三档画面对比、面板读回 60%、回收清理。证据 `docs/evidence/2026-12-11-searchlight-brightness-shared.md`。

- [x] **单灯面板去掉张角/射程注释行（客户端 26.12.19，D62，2026-12-11）**：删两行 `noteRow` + `NOTE_H`，面板 8 行 320×184 → **6 行 320×156**；trigger/防抖/共享总线不变。实机六行无注释、点 60° 仍写总线 `mcoo_beam 100 60`。证据 `docs/evidence/2026-12-11-searchlight-panel-no-notes.md`。
- [x] **探照灯张角/射程全服共享（数据包 26.29.0 + 客户端 26.12.18，D61，2026-12-11）**：面板改值 → `/trigger airport.fov`+`airport.range`（先 fov 后 range）→ 数据包把 `mcoo_beam <射程> <张角>` 写进与灯同格的 **0 尺寸 `airport_search_bus` 交互箱 `CustomName`**（文本组件；写在可点击底座箱上会被 Jade 当实体名显示）→ 所有客户端 `BeamConfigStore` 每 20 tick 扫 208 格只读；回收时连带删总线、新灯默认 100/45；客户端删除 `config/mcoo_lights_beam.txt`。实机：面板 60°/180 格 → 总线同步；RCON 改总线 → 本机光柱 2 秒内跟着变；重启客户端面板读回 133/30；瞄准底座无名字牌。证据 `docs/evidence/2026-12-11-searchlight-beam-sync.md`。
- [x] **探照灯红石灯联动（数据包 26.28.0，D60，2026-12-10）**：附着方块（地面灯下方 / 吊装灯上方）为红石灯时，按 `lit` 同步：亮=强制开且手动开关被拒；亮→灭=强制关一次；之后灭灯=手动模式；非红石灯附着保持原手动。新增 `search_redstone_*` 函数，tick 5 tick 轮询（只扫探照灯灯罩），`search_toggle_at` 加红石锁。实机吊装/地面/非红石三组验证 + 光柱亮灭截图。数据包 26.27.0→26.28.0（101 文件，90014 字节，SHA-1 `41d92cbb`），客户端 26.12.17 不变。证据 `docs/evidence/2026-12-10-searchlight-redstone.md`。
- [x] **发布客户端 v26.12.17（2026-12-10）**：纯客户端 Release，仅附 `mcoo-lights-client-26.12.17+mc26.2.jar`（87406 bytes，SHA-1 `2ce58523`）；数据包保持 26.27.0 不变。发布记录 `docs/evidence/2026-12-10-client-26.12.17-release.md`。
- [x] **HiOre 跨模组切换 + 设置/关于页（客户端 26.12.17，D59，2026-12-10）**：读完 HiOre 仓库 + Wiki 全量页面；新增 `ui/HiOreModSwitcher` 注册 `mcoo_lights:panel`，`ClientRenderPanelScreen` 标题行加汉堡 + 模组名、下一行加带齿轮/info 图标的 `OreTabs`「设置/关于」两页（设置页原功能、关于页版本/简介/GPL-3.0/致谢/作者/Copyright，无完成按钮，切页只换页面子节点）；客户端许可同步改 **GPL-3.0-only**（Copyright (C) 2026 McooServers）；与 MFS 主界面双向切换，右键单灯面板 / `/trigger airport.ui` / 渲染逻辑不动；数据包 26.27.0 不重建。实机截图 + 日志。证据 `docs/evidence/2026-12-10-hiore-mod-switcher.md`。
- [x] **发布 v26.27.0 + 客户端 26.12.16（2026-12-10）**：数据包 26.27.0（吊装 D54；SHA-1 `8e0354cb`）+ 客户端 jar `26.12.16+mc26.2` 上传 GitHub Release；main/tag 已推送。发布记录 `docs/evidence/2026-12-10-release-26.27.0.md`。
- [x] **选中条淡黄 + 单灯面板张角/射程对调（客户端 26.12.16，D58，2026-12-10）**：新增 `ui/PanelTheme`（`ACCENT_LIP` → 淡黄 `0xFFFFE08A`，两个面板共用），HiOre 选中段下唇/PRIMARY 按钮下唇一起变淡黄；`SearchlightPanelScreen` 行顺序 俯仰→张角→射程（张角/射程对调）。实机：L 面板 32 段、单灯 -30°/45° 选中条淡黄；+15°→`airport_ptilt_p15`、60°→配置 `100.0 60.0`。证据 `docs/evidence/2026-12-10-panel-lip-row-swap.md`。
- [x] **单灯面板俯仰/张角改分段按钮（客户端 26.12.15，D57，2026-12-10）**：`SearchlightPanelScreen` 的俯仰 7 档、张角 4 档从 `OreSlider` 换成 `OreSegmentedControl`（tick 轮询，变化才发 trigger / 写本机配置）；射程仍无极滑条；实机 +15°→`airport_ptilt_p15`、60°→配置 `100.0 60.0`、恢复 -30°/45°。证据 `docs/evidence/2026-12-10-searchlight-panel-segmented.md`。
- [x] **光束精度 + 射程上限（客户端 26.12.14，D56，2026-12-10）**：L 面板「探照灯 → 光束精度」六档 16/24/32/48/64/128（渲染分段 = 遮挡射线数，改段清缓存）；默认射程 100、上限 200，遮挡范围 208；`segments` 存 `config/mcoo_lights_render.txt`；实机 16/32/128 切换、默认 100/最大 200、200 格 ×128 段耗时 0.82–1.07ms/4tick。证据 `docs/evidence/2026-12-10-client-beam-segments-range.md`。
- [x] **客户端渲染面板（L 键，客户端 26.12.13，D55，2026-12-10）**：保留右键探照灯面板，新增 L 键全局面板（原版 `KeyMapping` + `OptionsMixin` 进按键列表 + `KeyboardHandlerMixin` 拦截，避开与「进度」的同键冲突）；「客户端渲染」分区下 PAPI灯 / 探照灯两个并排开关，关 = 未启用模组效果（PAPI 走服务端兜底、探照灯不画光束/不算遮挡）；`config/mcoo_lights_render.txt` 持久化。实机含冻结法 PAPI A/B、同机位光柱 A/B、改键/重启读回、右键面板保留。证据 `docs/evidence/2026-12-10-client-render-panel.md`。
- [x] **66.1.0 — 首批机场灯光**：11 种（边线/中线/快速出口/接地带/侧边短排/进近/端灯），地面展示框转换 + 回收。
- [x] **66.6.0 — PAPI 灯**：动态红白、四向朝向、正面检测、客户端模组联动。
- [x] **66.6.1 — PAPI 外观与行为**：灯罩缩小、横梁变薄、无缝贴图、灯头贴边；无玩家/背面全白；回收修复。
- [x] **66.6.6 — 修复灯体全局放大**：1.6667 缩放仅作用于 PAPI。
- [x] **66.3.0 — 公路-机动车灯红（墙面信号灯）**：`item_display` + CMD 60，四朝向矩阵推导，精确回收分流，天花板框保护；离线几何自检通过。
- [x] **66.4.0 — 信号灯改混合方案**：3 个原版方块结构件（`block_display`）+ 1 个 CMD 灯罩（`item_display`）+ 交互箱；枢轴式变换（`HYBRID-LAMP.md` §3.1.1）由 `tools/proto_signal_block.py` 生成、`check_transforms.py` 校验。实机四朝向/回收/隔离/天花板通过。
- [x] **66.5.0 — 红灯罩改原版方块**：CMD 30 玻璃罩 → `red_concrete` + `brightness` 全亮，**整灯零资源包**（缺资源包不再出现白纸板）；几何 1.1 × 0.45 × 0.6965。
- [x] **66.6.0 — 1–10 号机场灯改原版方块**：立式 = 灰混凝土底座 + 柱 + 彩色灯罩（3 件）；扁平 = 灰混凝土底板 0.375²×0.03165 + 彩色灯罩 0.03165 高（6 件）。件表驱动（`tools/gen_airport_lamps.py`），释放 `light` 3/4/5/6/9/10/11/16/13/14 与两个 `barrier` 状态。

### 待办

- [ ] **可选后续**：`/trigger` 服务端日志噪声（张角/射程/亮度/复制器命令合并）；客户端模组多人验证；光束灯观感最终定稿。

- [ ] **探照灯光柱方块遮挡（CPU 射线裁剪，新会话主任务）**：调查确认"穿墙"不是深度失效（墙背后不画），而是 50 格锥面继续延伸满射程；方案：每盏灯每 4 tick 从灯口沿锥面 32 个扇区方向 `ClientLevel.clip(ClipContext.Block.COLLIDER, Fluid.NONE)` 取首个碰撞方块、按轴向长度裁剪锥面（三层共用、缓存 `pos→float[32]`、只算已加载区块、纯客户端、服务端零开销）。设计/验收/开灯关灯对比：`docs/evidence/2026-12-10-searchlight-beam-occlusion-probe.md`。
- [x] **66.7.0 — 跑道端灯改原版方块**：`gray_concrete` 长条 0.75×0.65×0.1875 + 6 绿（0.1875²×0.0875）+ 1 红（0.65×0.1）灯罩，逐元素从原模型换算（`tools/gen_end_lamp.py`）；`light` 只剩 8（PAPI）。
- [x] **66.8.0 — PAPI 改原版方块**：灯体 7 块 `gray_concrete` + 4 个 `white/red_concrete` 灯头（0.6×0.6×0.075，中心 y+1.5）；`papi_head_update` 的每 5 tick merge 同步改；`light`/`cave_air` 不再使用。
- [x] **66.8.1 — 修 PAPI 灯头回归**：66.8.0 生成的 16 条灯头 summon 把 `airport_papi_i0..i3` 写进了谓词（框上没有这些标签），纸放 PAPI 只剩 7 块灯体。生成器谓词去掉索引标签后重生成，实测 7 体 + 4 头 + 1 交互箱；同时把三个生成器改成可反复 `--write`（不再堆注释/误删别段）。证据 `docs/evidence/6066-16-08-papi-heads-regression.md`。
- [x] **66.9.0 — 新增跑道警戒灯（14 号）**：黑/黄/黑警示条底座 + 红/黄灯头，全原版方块、5 件 + 1 交互箱；四朝向绕方块竖直中轴旋转（`tools/gen_guard.py` 生成，无 `left_rotation`）。实机探针：转换 5 件齐全、走 `take_lamp_floor` 回收返还 `跑道警戒灯` 纸 + 原框。证据 `docs/evidence/6066-16-08-guard-lamp.md`。
- [x] **66.9.1 — 修"回收不还纸"**：端灯（66.7.0 起）与 PAPI（66.8.0 起）的灯罩 `Tags` 漏了 `airport_light_red_end` / `airport_light_papi`，回收只还框不给纸。补标签重生成 68 行，`build.py` 新增回收标签校验（漏标签直接构建失败）。证据 `docs/evidence/6066-16-08-pickup-paper-regression.md`。
- [x] **66.10.0 — 警戒灯压扁 + 交替闪**：总高 0.65→**0.0665**（两轮压扁，底座/灯头各 0.03165）；红/黄双灯改为**两个黄灯头**，`guard_blink` 用 `brightness` 15↔6 错相闪（半周期 0.5s、整周期 1s），`tick` 每 5 tick 预过滤调用。修了 `data merge entity` 多目标导致函数加载失败的问题，`build.py` 增加对应 lint。证据 `docs/evidence/6066-16-08-guard-blink.md`。
- [x] **66.11.0 — 新增 15–17 号**：跑道入口翼排灯（3 件：复用端灯长条灯体 + 单侧 6 绿珠，四朝向）、障碍灯（3 件，杆顶红**正方体** 0.375³，**慢闪 30 闪/分钟**）、直升机坪灯（6 件，绿）；`gen_extra_lamps.py` 在 `convert_now` 里独占一段区域，五个生成器任意顺序 `--write` 都是 no-op。实机：三盏转换件数/几何正确、回收各还 1 纸。证据 `docs/evidence/6066-16-08-extra-lamps.md`、`docs/evidence/6066-16-08-obstruction-blink.md`。
- [x] **66.16.0 — 坪灯双色**：17 号改名 `绿色直升机坪灯`；新增 **18 号 `白色直升机坪灯`**（同几何、只换灯罩混凝土色，各自独立灯罩标签 → 回收还各自的纸）。实机：两盏转换各 6 件、回收各还 1 纸。证据 `docs/evidence/6066-16-08-helipad-white.md`。
- [x] **66.13.0 — 机动车信号灯改名 + 1.0 格宽**：13 号纸名 `公路-机动车灯红` → `机动车信号灯`；`tools/proto_signal_block.py` 件表外壳长边 1.1 → **1.0**（四朝向包围盒 1.000×0.450×0.6965，正好在本格内），交互箱 1.6 → 1.0；16 条 summon 重生成，`check_transforms.py` 断言同步 1.0。实机：四面 4 件 + 1 交互、1.0 宽 NBT、旧名不转、天花板保护、回收、相邻隔离全过。顺手修数据包 `load.json` 的 BOM 并让 `build.py` 同时校验数据包 JSON。证据 `docs/evidence/6066-16-08-signal-width-1.md`。
- [x] **66.14.0 — 信号灯三色循环**：三只灯罩改红/黄/绿（面向灯面左→右，`red/yellow/lime_concrete`），用 `brightness` 15/6 切换；新增 `vehicle_signal_cycle`（每 5 tick：#vs 0..71 = 18s；绿 0..39 10s → 黄 40..51 3s 闪烁 → 红 56..71 5s），全原版方块、全局同相。实机：五相位亮度全对、灯罩顺序/颜色正确、tick 驱动计数器正常。证据 `docs/evidence/6066-16-08-vehicle-signal-cycle.md`。
- [x] **66.15.0 — 信号灯两轴交替 60s**：按朝向加轴向标签（Facing 6/3 = Z 轴、4/5 = X 轴），`vehicle_signal_cycle` 改为 `#vs` 0..79 = 60s；Z 绿 7s + 黄闪 3s / X 红 10s，反之；两轴反相、无四向同时绿。实机：七相位 Z/X 亮度、轴向标签 4/4、宽度/回收回归全过。证据 `docs/evidence/6066-16-08-vehicle-signal-axis-60s.md`。
- [x] **66.16.0 — 信号灯四边等距**：外壳高 0.45 → **0.375**，灯罩中心 0.15/0.50/0.85 → **0.1875/0.50/0.8165**，四边距与灯罩间隙统一 **0.0665（1px）**；`proto.check` 增加等距断言，`check_transforms` 高度同步 0.375。实机：housing scale 1.0×0.375、四边距 NBT 验证、两轴/宽度回归全过。证据 `docs/evidence/6066-16-08-signal-margins.md`。
- [x] **66.17.0 — 新增 19 号人行横道信号灯**：墙面竖向双灯（上红下绿），外壳 0.5×0.9375×0.1875、灯罩 0.375、四边距 0.0665；共用 `signal_clock` 60s 时钟；普通灯 0.6 回收 + 1.0×1.0 全高交互箱。实机：四朝向、双相位/绿闪、机动车回归、回收、地板/天花板不转、相邻隔离全过。证据 `docs/evidence/6066-16-08-pedestrian-signal.md`。
- [x] **66.17.1 — 修正行人灯相位**：66.17.0 的相位把 X/Z 语义弄反；改为与同朝向机动车灯**同相**（行人横穿垂直方向道路）。Z 绿 0..67/闪 68..39/红 40..79；X 红 0..39/绿 40..67/闪 68..79；初亮度同步交换。实机：同轴同色 Z/X 通过。证据 `docs/evidence/6066-16-08-pedestrian-phase-fix.md`。
- [x] **66.18.0 — 行人灯缩小**：外壳 0.5×0.9375 → **0.375×0.6875**，灯罩 0.375 → **0.65**（与机动车灯罩同大）；四边距仍 0.0665，相位/回收/1.0×1.0 交互箱不变。实机：四朝向/件数/相位/同轴同色/回收全过。证据 `docs/evidence/6066-16-08-pedestrian-resize.md`。
- [x] **66.19.0 — 新增 60 号黄闪警示灯**：墙面单灯头（黑外壳 0.375×0.375 + 黄灯罩 0.65，四边距 0.0665），`warning_blink` 4 拍 × 5 tick = **1s**（0.5s 亮 / 0.5s 灭），所有黄闪灯同相；普通灯 0.6 回收 + 1.0×1.0 整格交互箱。实机：四朝向件数/亮灭 4 相位/`tick` 驱动/回收/相邻隔离/地板天花板不转全过。证据 `docs/evidence/6066-16-08-warning-lamp.md`。
- [x] **66.60.0 — 新增 61 号区间信号机**：墙面竖向双灯（上红下绿，0.375×0.6875），矿车占用自动闭塞：灯背面 48 格 = 3 区块内有矿车 → 红，否则绿，每 5 tick；实体标签 `#airport:trains`。实机：四朝向/占用/49 格外/侧向/背后/回收/边界全过。证据 `docs/evidence/6066-16-08-block-signal.md`。
- [x] **66.61.0 — 新增 66 号进站信号机**：墙面竖向三灯（上红/中黄/下绿，0.375×1.0），两段式闭塞：本区段 0–48 有车 → 红，预告段 48–96 有车 → 黄，都空 → 绿，每 5 tick。实机：四朝向/三显示/47·49·95·97 边界/侧向/背后/双车/回收/边界全过。证据 `docs/evidence/6066-16-08-entry-signal.md`。
- [x] **66.66.0 — 铁路信号材质区分**：61/66 外壳由 `black_concrete` 改 `netherite_block`（深黑金属），公路灯保持黑色，一眼区分两个系统（D31）；纯材质变更，几何/逻辑/检测不变。证据 `docs/evidence/6066-16-08-rail-signal-material.md`。
- [x] **资源包冻结（66.66.0 起）**：资源包停止更新，`build.py` 只出数据包 zip、Release 只附数据包；资源包保留作旧存档兼容（D36）。证据 `docs/evidence/6066-16-08-resourcepack-freeze.md`。
- [x] **66.66.1 — 信号机检测盒收紧**：区间/进站信号机检测盒纵向由下 6 上 6 收到**下 1 上 1**、横向**左右各 1 格**；修复"信号机后方/下方矿车被误检测"。证据 `docs/evidence/6066-16-08-signal-detect-tighten.md`。
- [x] **66.63.0 — 信号机读探测铁轨**：信号机周围一格内有 `detector_rail` 时优先读 `powered`（有车红/无车绿），不再扫矿车；没有铁轨回退 48 格扫描。探测模式进站机无预告黄。证据 `docs/evidence/6066-16-09-detector-rail.md`。
- [x] **66.63.1 — 探测铁轨离轨计时**：压轨 → 红并重置 **130 tick（6.5s）** 倒计时；离轨后倒计时归零才绿；期间再压轨重新计时。130 tick = 48 格 ÷ 8 格/s 的 6s + 余量。证据 `docs/evidence/6066-16-09-detector-timer.md`。
- [x] **66.63.6 — 倒计时改为 6s**：按用户要求去掉余量，160 tick（6s = 48 格 ÷ 8 格/s）。证据 `docs/evidence/6066-16-09-timer-6s.md`。
- [x] **66.63.3 — 进站机倒计时两段**：探测模式下前 3 秒红（timer 61..160）、后 3 秒黄（timer 1..60）、归零绿；区间机不变。证据 `docs/evidence/6066-16-09-entry-yellow.md`。
- [x] **66.63.4 — 两盏信号机改名**：`区间信号机` → **`A型区段信号机`**，`进站信号机` → **`B型区段信号机`**；转换入口接受新名（旧名兼容）、回收返还新名纸；内部标签/函数名不变。证据 `docs/evidence/6066-16-09-rename-signals.md`。
- [x] **66.64.0 — 新增 64 号道口信号灯**：墙面横向双红大板（`netherite_block` 外壳 1.0×0.375 + 左右红灯罩 0.65，四边距 0.0665、灯距 0.375）；**灯面朝机动车、只检测左右 ±48 格**（前后 ±4、上下 ±6），有车 → 双红交替闪（1s）+ 每秒 6 次警铃，没车 → 两灯暗；不用探测铁轨；四显示自动闭塞不做（D37）。证据 `docs/evidence/6066-16-09-crossing-lamp.md`。
- [x] **66.64.1 — 墙面灯点击箱收紧**：整格 1.0×1.0 → 贴合箱并挪到灯体深度中心（尺寸见 D38）；`check_transforms` 新增校验；顺带修 `take_signal` 框型半径 1→1.6。证据 `docs/evidence/6066-16-09-interaction-box.md`。
- [x] **66.64.6 — 点击箱改底面锚定**：`interaction` 的 bbox 以位置为**底面中心**，66.64.1 按箱心写导致整箱高半个箱高；改为 y=箱底并贴灯体收紧（13=0.5×0.395、19=0.395×0.7075、60=0.395×0.395、61=0.395×0.7075、66=0.395×0.875、64=0.5×0.395；D39）；现有旧灯已原地升级。证据同上 §6。
- [x] **66.64.6 GitHub Release**：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v66.64.6（只附数据包 zip，SHA-1 `baa8d3c8`）
- [x] **客户端模组并入仓库（D40，6066-16-09）**：把 MFS 的 PAPI 客户端覆盖独立成 `client/`（mod id `mcoo_lights`，Fabric 66.6 / Java 65，纯客户端，不依赖 Fabric API/HiOre）；`gradle build` 通过，jar 版本自动跟随根 `VERSION`（**26.12.9 起客户端版本独立**，见 `client/VERSION`）；MFS 侧移除交给 MFS 项目，本仓库不改 MFS。
- [x] **客户端模组启动/Mixin 验证**（6066-16-09，隔离实例）：`mcoo_lights 66.64.6+mc66.6` 正常加载，`PapiDisplayMixin` / `PapiBlockDisplayAccessor` 均应用到 `Display$BlockDisplay`，入口日志正常；顺带把 `options.release` 从 65 降到 61 消掉 class 版本警告。证据 `docs/evidence/6066-16-09-client-papi-mixin.md`。
- [x] **客户端模组画面验证**（6066-16-09，冻结法）：服务端把 16 个 PAPI 灯头强制成全红后，用户仍看到正常的 6 白 6 红 → 客户端每帧覆盖生效；解冻后服务端恢复混合颜色。证据同上。
- [x] **66.65.0 探照灯 v1（65 号）**：地面 16 档朝向（每 66.5°）+ 固定 15° 仰角，5 件全原版方块（底座/立柱/灯鼓/后盖/灯罩），服务端每 6 tick 喷 11.6 格 dust 光束；生成器 `tools/gen_searchlight.py`（同时生成 `convert_search` / `search_beam_one`），构建通过、已同步测试服，待实机看效果。
- [x] **探照灯 v6 交互**（6066-16-09）：底座箱右键开关（brightness 15/6 + `airport_search_off`）、灯头箱右键 +66.5° 转向（三步防级联）、潜行+右键回收（`predicate airport:is_sneaking`）；实测开关/16 档循环（转 16 次回原档）/两个箱子精确删除。
- [x] **探照灯 v3 客户端光束（首版）**：`client/` 新增 30 格长光束（每 10 tick 扫描灯罩、每 6 tick 撒 dust/end_rod，关灯跳过），启动/Mixin 已验证，画面待实机。
- [x] **探照灯 v3 锥形光束（D45，checkpoint `93edc83`）**：改为 `submitCustomGeometry` + 3 层锥面 + `DisplayCullingMixin`（剔除盒用世界坐标）；`entityTranslucent` 实机可用。
- [x] **探照灯光束配置残留清理（26.26.0，2026-12-10）**：客户端新增 `BeamConfigStore`（每灯射程/张角持久化 + 残留清理）与 `MinecraftTickMixin`（`Minecraft#tick` TAIL，不依赖 Fabric API）；面板打开时 `validateAt` 校验当前灯、tick 每 3 秒扫玩家 64 格内且区块已加载的条目、连续 2 次找不到灯罩才删、删除即落盘；远处/未加载条目保留且不加载区块。实机：真实回收路径后 **3.73s** 行消失、同坐标重放新灯面板回默认 **50 格 / 45°**、预置的 20000 格外假条目全程保留、面板打开校验走独立日志。证据 `docs/evidence/2026-12-10-searchlight-config-cleanup.md`。
- [x] **探照灯 Iris 光影兼容（26.26.0，2026-12-10）**：开 shaderpack 后自建管线没有 program（日志 `Missing program mcoo_lights:pipeline/searchlight_beam`），光束不画/近看变半透明块。新增 `IrisCompat`（反射 Iris API v0，不硬依赖）：`isShaderPackInUse()` 时改用原版 `entity_translucent_emissive`（自发光、shaderpack 认识），`isRenderingShadowPass()` 时跳过提交（去掉报错、光束不投影）；关光影仍走自建无雾管线。实机 ComplementaryReimagined r5.10 + EuphoriaPatches 1.11.2 下 4 道光柱恢复，关光影同机位形状一致。证据 `docs/evidence/2026-12-10-searchlight-iris-shaders.md`。
- [x] **探照灯光柱方块遮挡（客户端 26.12.11，2026-12-10）**：新增 `client/.../client/BeamOcclusion`——玩家 96 格内每盏开着的灯每 4 tick 沿锥面 32 个方向做 `ClientLevel.clip(COLLIDER, Fluid.NONE)`，按轴向长度逐扇区裁剪（三层共用），缓存 `pos→float[32]`；`SearchlightCone` 抽出 `radials()`/`radiusAt()` 供渲染与射线共用，`L=射程` 时几何与旧版一致；只算已加载区块、不加载区块，服务器零开销。实机：同机位立墙后墙后无光柱（旧版有光环）、拆墙满长；14×13 石板侧面齐平截止；光影开/关一致；服务端 `tick query` 6.1ms。证据 `docs/evidence/2026-12-10-searchlight-beam-occlusion.md`。
- [x] **探照灯光柱玻璃透光 + 染色（客户端 26.12.12，2026-12-10）**：玻璃/玻璃板（`glass` / `*_stained_glass` / `glass_pane` / `*_stained_glass_pane`，排除 `tinted_glass`）不再挡光，射线穿过时记交点与染色并从方块外继续 clip；染色取 `DyeColor#getTextureDiffuseColor` 拉满亮度、多层相乘；`emitCone` 按交界面把扇区锥面切段（玻璃前白色、过后乘颜色）。实机：普通玻璃穿过、红玻璃后整段变红、遮光玻璃照常挡、玻璃板同样生效、左右红蓝按扇区分别染色。证据 `docs/evidence/2026-12-10-searchlight-glass-tint.md`。
- [x] **探照灯吊装（天花板框，26.27.0，2026-12-10）**：`tick` 新增 `Facing:0b` 扫描 → `convert_frame_ceiling`（只认探照灯纸）→ `convert_search_ceiling`；吊装 = 地面姿态绕水平朝向轴转 180°（底座贴格顶、灯头朝下、朝向不变），俯仰取补档（同一 `ptilt` 标签世界角度一致），默认持平；`search_apply_pose` 分派 `_floor`/`_ceiling` 各 112 套；吊装箱 `y=0.75`（面板尺寸不变）；pickup/repair 按安装方式分支；地面输出逐字节未变。实机：5 件 + 1 箱、灯罩 `Rx(180)`、转身/俯仰、回收/修复、天花板框放其它纸不转换、面板俯仰 0°、光柱正常。证据 `docs/evidence/2026-12-10-searchlight-ceiling-mount.md`。
- [x] **HiOre 版本硬性检查（客户端 26.12.10，2026-12-10）**：朋友装 HiOre 26.46.57 反馈"右键打不开面板"——面板用 `OreBox`（26.52.57 起才有），旧代码静默跳过入口，表现为"右键没反应"。新增 `SearchlightUi.checkRequirementOrCrash()` 并在客户端 init 最前调用：**装了 HiOre 但 < 26.52.57 → 抛 IllegalStateException 终止启动**并提示更新；**没装 HiOre** 仍按可选依赖处理（面板跳过、右键走数据包开关）。实机：26.46.57 启动崩溃（crash report 带中文提示）、26.52.60 正常开面板。注意本测试实例 MFS 硬依赖 HiOre，"完全没装 HiOre"场景要连 MFS 一起移。证据 `docs/evidence/2026-12-10-hiore-version-hard-fail.md`。
- [x] **探照灯 HiOre 控制面板（D48，66.66.0，6066-16-09）**：客户端 `MultiPlayerGameMode.interact` 混入 → 右键探照灯开 HiOre 面板（电源开关/转向±/俯仰滑条 5 档 + 状态标签；低层 OreBox 布局）；按钮走 `/trigger airport.ui`，数据包 tick 轮询分发，免 OP；HiOre 可选（class 69 → 反射实例化）；实机右键开面板、按钮改灯、Esc/关闭正常。证据 `docs/evidence/6066-16-09-searchlight-panel.md`。\n- [x] **探照灯俯仰三档（D47，66.66.0，6066-16-09）**：后盖下方加第 3 个交互箱，右键循环 上仰 15° / 持平 / 下压 15°；姿态 16×3=48 套，转向/俯仰走 `search_apply_pose` 集中落变换，`search_pickup_at` 按姿态精确删箱；老灯转向前自动补 `airport_pitch_0`（没有俯仰箱，需重放）。实机：俯仰循环/旋转保留俯仰/回收/老灯兼容 + 画面。证据 `docs/evidence/6066-16-09-searchlight-pitch.md`。\n- [x] **探照灯自建无雾管线（D46，6066-16-09）**：自带 `core/searchlight_beam` shader + `MATRICES_PROJECTION` + `POSITION_COLOR`；客户端 init `@Invoker("register")` 登记管线；**66.6 reverse-Z** → 深度必须 `GREATER_THAN_OR_EQUAL`；实机确认整条 30 格纯白光束，失败自动回退 `entityTranslucent`。证据 `docs/evidence/6066-16-09-searchlight-custom-pipeline.md`。
- [ ] **客户端光束多人/性能验证**（可选）：多盏灯同时开、远处观感、客户端帧率
- [ ] **66.64.6 实机确认**（用户开 F3+B 看箱子是否贴住灯体）
- [ ] **66.66.0 实机全量验收**（61/66 自动化已过，待人眼；见 T6）
- [x] **公路灯光一期收口（66.19.0）**：13 机动车信号灯 + 19 人行横道信号灯 + 60 黄闪警示灯，用户 6066-16-08 确认"暂时先这三个"，不再追加（D68）。
- [x] **66.19.0 实机全量验收**（T1 完成：自动化 + 人眼，见 `docs/evidence/6066-16-08-human-eye-acceptance.md`）
- [ ] **夜间/雨天自动亮灯**（`deferred`）—— 用户明确"先不做、保持常亮，以后再说"。可行性已实测：光照谓词 + `weather_check` 组合谓词可覆盖夜晚/遮挡/雨/雷雨；**普通下雨不降服务端光照**、雷雨降 4 档。方案与实测数据见 `docs/evidence/6066-16-08-light-weather-probe.md`。
- [ ] **跑道端灯全方块化**（T5）
- [x] **66.66.0 GitHub Release**：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v66.66.0（两个 zip 已上传）
- [x] **26.26.0 GitHub Release（2026-12-10）**：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.26.0（数据包 zip SHA-1 `9a15487c` + 可选客户端 jar `mcoo-lights-client-26.12.10+mc26.2.jar`）
- [x] **66.63.4 GitHub Release**：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v66.63.4（只附数据包 zip，SHA-1 `c6bf4d6a`）
- [x] **66.64.1 GitHub Release**：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v66.64.1（只附数据包 zip，SHA-1 `6c161615`）
- [ ] **PAPI 模组侧更新**（T4：契约已交接给 Mcoo-Flight-Simulator，等对方改 `PapiDisplayMixin`）
- [ ] **跑道端灯比例**（T3：等用户给数字）
- [ ] **新灯型模板**（T4：item 模型路线，不占档位）
- [ ] 长期：更多灯光类型（室内/景观等）；公路灯一期已收口为 3 种（D68），再加快照需新规格；可能的 PAPI 模组侧常量复核

---

## 3. Active 阶段任务卡

### T1 — 66.19.0 全量验收（`done`）

- **目标**：确认 60 种灯（含四边等距两轴机动车灯 + 人行横道灯 + 黄闪警示灯）在游戏内转换/外观/回收/隔离正确；PAPI 行为不变。
- **前置**：`dist/Mcoo-Lights-addition-66.19.0-{datapack,resourcepack}.zip`。**60 种灯都不需要资源包**。
- **已完成（66.16.0，RCON 自动验收，见 `docs/evidence/6066-16-08-t1-acceptance.md`）**：18 种灯件数 18/18、天花板框保护、普通灯与信号灯相邻隔离、逐盏回收还纸（17 盏 + PAPI 干净环境 4 次）、四朝向 4/4、零资源包引用。
- **已完成（66.13.0，信号灯专项，见 `docs/evidence/6066-16-08-signal-width-1.md`）**：四朝向各 4 件 + 1 交互；外壳 scale 1.0；旧纸名不转换；天花板保护；回收还纸+框；相邻隔离。
- **已完成（66.14.0，三色循环专项，见 `docs/evidence/6066-16-08-vehicle-signal-cycle.md`）**：绿/黄亮/黄灭/红/回绕五相位亮度、左红中黄右绿顺序、三色 block_state、tick 驱动计数器均通过。
- **已完成（66.15.0，两轴交替专项，见 `docs/evidence/6066-16-08-vehicle-signal-axis-60s.md`）**：七相位 Z/X 亮度、双绿检测、轴向标签 4/4、宽度/回收回归通过。
- **已完成（66.16.0，四边等距专项，见 `docs/evidence/6066-16-08-signal-margins.md`）**：housing 1.0×0.375、灯罩中心 0.1875/0.50/0.8165、四边距/间隙 0.0665，NBT/两轴/宽度回归通过。
- **已完成（66.17.0，行人灯专项，见 `docs/evidence/6066-16-08-pedestrian-signal.md`）**：四朝向各 3 件 + 1 交互；双相位/绿闪；普通回收；地板/天花板不转；相邻隔离；机动车回归通过。**相位在 66.17.1 修正。**
- **已完成（66.17.1，行人灯相位修正，见 `docs/evidence/6066-16-08-pedestrian-phase-fix.md`）**：Z 绿 0..67/闪 68..39/红 40..79；X 红 0..39/绿 40..67/闪 68..79；同轴同色（行人绿 == 机动车绿）实机通过。
- **已完成（66.18.0，行人灯缩小，见 `docs/evidence/6066-16-08-pedestrian-resize.md`）**：外壳 0.375×0.6875、灯罩 0.65、四边距 0.0665；四朝向/件数/相位/同轴同色/回收全过。
- **已完成（66.19.0，黄闪警示灯专项，见 `docs/evidence/6066-16-08-warning-lamp.md`）**：四朝向各 6 展示 + 1 交互；亮灭 4 相位（15/6）；`tick` 每 5 tick 驱动、60 tick 一周期；回收返还纸 + 框；相邻隔离；地板/天花板不转。
- **已完成（66.19.0，关资源包离线复核，见 `docs/evidence/6066-16-08-warning-lamp.md`）**：数据包零 `custom_model_data` / `item_display` summon / `light` / `barrier` / `structure_void` / `cave_air` / `void_air` 引用；60 种灯全原版方块，装不装资源包一致。
- **已完成（人眼，6066-16-08，见 `docs/evidence/6066-16-08-human-eye-acceptance.md`）**：用户逐盏在游戏内实测（改完一盏测一盏），60 种灯外观/行为/回收无遗留问题；关资源包由离线零引用复核覆盖。
- **步骤**：
  1. `/reload`，`latest.log` 无 `Failed to load function`；
  6. 逐种放灯（补给箱 10 张纸 + 端灯 + PAPI + 警戒灯 + 黄闪灯）：60 种外观确认（立式柱、扁平 0.375 底板、端灯长条 + 6 绿 1 红、PAPI 4 灯头随高度变红白、警戒灯黑黄黑底座 + 黄头、机动车灯四边等距 + 两轴交替、行人灯竖向双灯、黄闪灯黑壳单黄头）；
  3. 端灯/PAPI/警戒灯/机动车灯/行人灯/黄闪灯 **四朝向**：站不同方向放，绿面朝玩家、PAPI 面朝外、警戒灯长边随人转、信号灯/行人灯/黄闪灯面朝外；
  4. **潜行 + 右键**回收：每盏 6–16 件全部消失，返还纸 + 对应框；
  5. 相邻两格回收隔离 + 天花板框不转换；
  6. 关掉资源包看 60 种（应完全一致）。
- **通过标准**：以上 6 条通过。
- **失败时**：改 `tools/gen_airport_lamps.py` / `gen_end_lamp.py` / `gen_papi.py` / `gen_guard.py` / `proto_signal_block.py` / `gen_pedestrian.py` / `gen_warning.py` 的件表 → `--write` → 重新构建。

### T6 — 66.66.0 发布（`done`）

- [x] `python tools/build.py` 重新出包；`VERSION` / `pack.mcmeta` / dist 名 / `DEPLOY.md` SHA-1 一致。
- [x] 更新 `README.md`；`git tag v66.66.0`。
- [x] 推送 `main` + tag `v66.66.0`（6066-16-08）。
- [x] 创建 GitHub Release 并上传两个 zip：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v66.66.0

### T3 — 跑道端灯比例（`done`，66.7.0 已按新件表落地，见 T1 复验）

- 待用户给出：底座长度/宽度、灯罩大小与间距。
- 改动边界：`end_body_r*.json` / `end_lens_r*.json` + `REQUIREMENTS.md` §3.6 参数表；四朝向与 `end_body_r0==r6` 的复用关系必须保持。
- **证据**：实机截图 + 更新后的参数表。

### T4 — PAPI 模组契约更新（`done`，Mcoo-Flight-Simulator 66.4.0）

- **已交付**：`docs/PAPI-HANDOFF-66.8.0.md`（新识别条件、逐段代码、双写坑、验证清单），并更新了 `docs/PAPI-MOD-CONTRACT.md`。
- **对方要改**：`client/src/main/java/dev/betterelytra/mixin/PapiDisplayMixin.java` —— `white_concrete`/`red_concrete` + `scale ≈ (0.6, 0.6, 0.075)`；建议模组版本 `66.3.13 → 66.4.0`。
- **已完成**：模组 `66.4.0`（`PAPI_SCALE (0.6,0.6,0.075)`、`white/red_concrete`），构建产物 `mcoo-flight-simulator-66.4.0+mc66.6.jar`；**用户进服实测通过**（6066-16-08）。
- **注意**：切换后**不再识别 ≤66.7.0 的旧灯头**（`light[8]`/`cave_air`），灯包与模组要配套升级。

### T5 — 灯体实体数优化（`pending`，可选）

- PAPI 11 件、端灯 4 件、信号灯 5 件；密集场景若嫌实体多，可考虑合并同材质相邻件（如 PAPI 4 块面板合并成 1 块）。
- 属于性能优化，不影响功能；优先级低于发布。

### T6 — 66.61.0 铁路/地铁信号（`active`）

- **目标**：按“简化地铁体系”落地 61 区间信号机 + 66 进站信号机；63 蓝白调车信号机不做（用户 6066-16-08 确认）。
- **已完成（61 号，见 `docs/evidence/6066-16-08-block-signal.md`）**：墙面竖向双灯、矿车占用自动闭塞（灯背面 48 格 = 3 区块）、四朝向 / 47 格命中 / 49 格不命中 / 侧向 / 背后 / 回收 / 边界全过。
- **已完成（66 号，见 `docs/evidence/6066-16-08-entry-signal.md`）**：墙面竖向三灯、本区段红 / 预告段黄 / 空绿、四朝向 / 47·49·95·97 边界 / 侧向 / 背后 / 双车 / 回收 / 边界全过。
- **材质区分（66.66.0）**：61/66 外壳 `netherite_block`，公路灯 `black_concrete`；用户 6066-16-08 确认“很合适”，材质定稿；旧灯需回收重放才会换材质。
- **已确认（6066-16-08）**：61/66 观感 + 下界合金块材质获用户确认。
- **下一步**：66.64.1 点击箱收紧已落地（见 T8）；等用户实机点一遍手感。63 号蓝白调车仍不做；四显示自动闭塞按 D37 不做。

### T7 — 66.64.0 道口信号灯（`active`）

- **目标**：铁路道口信号灯；用户 6066-16-09 指定「有车才闪、不用探测铁轨、检测左右、大板、要铃」。
- **已完成（见 `docs/evidence/6066-16-09-crossing-lamp.md`）**：几何 `tools/gen_crossing.py`（3 件 × 4 朝向、1.0×0.375×0.6965、四边距 0.0665、灯距 0.375）；左右 ±48 / 前后 ±4 / 上下 ±6 距离检测；双红交替闪（1s，每侧 0.5s）+ `block.bell.use` 每秒 6 次警铃；待机两灯暗；四朝向件数/交互箱/闪烁相位/边界/天花板地面不转换/回收删除路径/相邻隔离全部自动化 PASS。
- **待办**：整体场景试听（音色已定 `block.note_block.chime` pitch 0.5；频率 6 次/秒按 DX 型 90–160 次/分）；其余已验——用户确认"模型和判定一次成功"，玩家在线回收 +1 纸 +1 发光框已过。
- **失败时**：改 `tools/gen_crossing.py` 件表 → `--write`；检测范围改 `crossing_state.mcfunction`（`dx/dy/dz` 是尺寸不是区间）；闪烁节奏改 `crossing_blink.mcfunction`（4 拍 × 5 tick）。
- **失败时**：改 `gen_block_signal.py` / `gen_entry_signal.py` 件表 → `--write`；检测范围改 `block_signal_state` / `entry_signal_state`（注意 `dx/dy/dz` 是尺寸不是区间）。

### T8 — 66.64.1 墙面灯点击箱收紧（`active`）

- **目标**：墙面灯点击箱不再整格 1.0×1.0（体积是灯体 9~64 倍、凸出灯面 0.69 格，容易误触），改成"贴住灯体的箱 + 箱底贴灯体底"；普通灯与 PAPI 不动。
- **已完成（见 `docs/evidence/6066-16-09-interaction-box.md`）**：66.64.1 收紧尺寸并修 `take_signal` 框型半径；66.64.6 发现命中盒**以实体位置为底面中心**（66.64.1 按箱心写 → 整箱高半个箱高），改为 y=箱底并贴灯体收紧（D39）；`check_transforms` 校验尺寸/位置=箱底/包住灯体；测试服上已摆放的旧灯全部原地升级。
- **待办**：用户开 F3+B 确认箱子贴住灯体（点得到 + 不误触）。
- **失败时**：尺寸/箱底改对应生成器的 `interaction()` → `--write`；校验看 `tools/check_transforms.py check_interaction_boxes`。

## 4. 里程碑记录

| 日期 | 里程碑 |
| :--- | :--- |
| 6066-16-06 | 66.1.0 首批 11 种机场灯完成；66.6.0 PAPI 落地 |
| 6066-16-06 | 66.6.1 PAPI 外观/行为调整；66.6.6 修复灯体全局放大 |
| 6066-16-07 | 66.3.0 墙面信号灯：四朝向矩阵推导（`T = C − R·(0.5,−0.5,0.5)`）、`item_display` + CMD 60、回收分流、天花板框保护 |
| 6066-16-07 | 66.4.0 信号灯改混合方案：原版方块结构件 + CMD 灯罩，枢轴式变换（`HYBRID-LAMP.md` §3.1.1），变换与自检改为脚本生成/校验 |
| 6066-16-08 | 66.5.0 红灯罩改原版方块（`red_concrete` + `brightness`），整灯零资源包；CMD 30 退回预留（D13） |
| 6066-16-08 | 66.6.0 1–10 号机场灯改原版方块（件表驱动），释放 10 个 `light` 档位 + 两个 `barrier` 状态（D14） |
| 6066-16-08 | 66.7.0 跑道端灯改原版方块（长条 + 6 绿 1 红灯罩，逐元素生成），`light` 只剩 8（PAPI） |
| 6066-16-08 | 66.8.0 PAPI 改原版方块（7 块灯体 + 4 个混凝土灯头）；**13/13 种灯零资源包**、档位全部释放；模组契约交接到飞行模拟项目 |
| 6066-16-08 | 66.8.1 修 PAPI 灯头回归（灯头 summon 谓词误含 `airport_papi_i0..i3`）；三个生成器改为可反复 `--write` |
| 6066-16-08 | 66.9.0 新增 14 号跑道警戒灯（黑黄黑警示条 + 红/黄灯头，5 件 + 交互箱，四朝向绕方块中轴推导） |
| 6066-16-08 | 66.9.1 修"回收不还纸"：端灯 / PAPI 灯罩补 `airport_light_*` 标签；`build.py` 增加回收标签校验 |
| 6066-16-08 | 66.10.0 警戒灯压扁（总高 0.0665）+ 两个黄灯头交替闪（`guard_blink`，半周期 0.5s） |
| 6066-16-08 | 66.11.0 新增 15–17 号：跑道入口翼排灯 / 障碍灯（杆顶红）/ 直升机坪灯，`gen_extra_lamps.py` 独占区域 |
| 6066-16-08 | 66.16.0 17 号改名绿色直升机坪灯 + 新增 18 号白色坪灯（同几何换灯罩色），D19 |
| 6066-16-08 | 66.13.0 13 号改名 `机动车信号灯` + 整灯 1.1→1.0 格宽（交互箱同步 1.0），四朝向/回收/旧名不转/天花板/相邻隔离实机通过 |
| 6066-16-08 | 66.14.0 机动车信号灯三色循环：红/黄/绿三色灯罩 + `vehicle_signal_cycle`（绿 10s / 黄闪 3s / 红 5s，18s），五相位亮度实机通过 |
| 6066-16-08 | 66.15.0 信号灯两轴交替 60s：X 轴 / Z 轴反相，绿 7s + 黄闪 3s + 红 10s；七相位 + 轴向标签实机通过 |
| 6066-16-08 | 66.16.0 信号灯四边等距：外壳 1.0×0.375、灯罩 0.65，四边距/灯罩间隙统一 0.0665（1px） |
| 6066-16-08 | 66.17.0 新增 19 号人行横道信号灯：竖向双灯（上红下绿）、共用 60s 时钟；四朝向/双相位/回收/边界全过 |
| 6066-16-08 | 66.17.1 修正行人灯相位：与同朝向机动车灯同相（原反相错误），Z/X 绿闪窗口交换；同轴同色实机通过 |
| 6066-16-08 | 66.18.0 行人灯缩小：外壳 0.375×0.6875、灯罩 0.65（与机动车灯罩同大），四边距 0.0665 |
| 6066-16-08 | 66.19.0 新增 60 号黄闪警示灯：墙面单灯头（黑壳 + 黄罩 0.375×0.375）、`warning_blink` 1 Hz 常闪；四朝向/回收/相邻/边界实机通过 |
| 6066-16-08 | 66.60.0 新增 61 号区间信号机（铁路/地铁）：墙面双灯、矿车占用自动闭塞（背面 48 格 = 3 区块）；四朝向/占用/边界/回收实机通过 |
| 6066-16-08 | 66.61.0 新增 66 号进站信号机：墙面三灯（红/黄/绿）、本区段红 + 预告段黄两段式闭塞；四朝向/三显示/边界/回收实机通过 |
| 6066-16-08 | 66.66.0 铁路信号材质区分：61/66 外壳改 `netherite_block`，公路灯保持黑色混凝土（D31） |
| 6066-16-08 | 资源包冻结：66.66.0 起停止更新，构建/发布只出数据包（D36） |
| 6066-16-08 | 66.66.1 信号机检测盒收紧：纵向下 1 上 1、横向左右各 1 格，修复后方/下方矿车误报 |
| 6066-16-09 | 66.63.0 信号机优先读探测铁轨：紧贴 `detector_rail[powered=true]` → 红，未过车 → 绿；无铁轨回退扫描 |
| 6066-16-09 | 66.63.1 探测铁轨离轨计时：压轨重置 130 tick（6.5s），离轨倒计时，期间再压轨重计 |
| 6066-16-09 | 66.63.6 倒计时改为 6s（160 tick），去掉余量 |
| 6066-16-09 | 66.63.3 B型区段信号机探测模式两段：前 3s 红 / 后 3s 黄 / 归零绿 |
| 6066-16-09 | 66.63.4 两盏信号机改名：区间信号机 → A型区段信号机、进站信号机 → B型区段信号机 |
| 6066-16-09 | 66.64.0 新增 64 号道口信号灯：横向双红大板、只检测左右 ±48 格、有车交替闪 + 每秒 6 次警铃；四显示不做（D37） |
| 6066-16-09 | 66.64.1 墙面灯点击箱收紧：整格 1.0×1.0 → 贴合箱 + 灯体深度中心；普通灯/PAPI 不动（D38） |
| 6066-16-09 | 66.64.6 点击箱改底面锚定：bbox 以位置为底面中心，整箱下移半个箱高并贴灯体收紧；13/64 长边减半、66 不撑满一格高（D39） |
| 6066-16-09 | 66.64.6 发布：推送 `main` + tag `v66.64.6` + GitHub Release（只附数据包，SHA-1 `baa8d3c8`） |
| 6066-16-09 | 客户端模组并入：MFS 的 PAPI 客户端覆盖独立成 `client/`（`mcoo_lights`，纯客户端），D40；构建通过，待实机验证 |
| 6066-16-09 | 66.65.0 探照灯（65 号）v1：地面 16 档朝向 + 15° 仰角、5 件全原版方块、服务端 dust 粒子光束（D41） |
| 6066-16-09 | 66.64.1 发布：推送 `main` + tag `v66.64.1` + GitHub Release（只附数据包，SHA-1 `6c161615`） |
| 6066-16-08 | T1 全部通过：自动化 + 用户逐盏人眼验收（60 种灯） |
| 6066-16-07 | 文档重构为 AGENTS / REQUIREMENTS / PLAN + `docs/DISPLAY-RENDERING.md`；新增 `tools/build.py` 可复现构建 |

---

## 5. 证据索引

| 日期 | 文件 | 内容 |
| :--- | :--- | :--- |
| 6066-16-07 | `docs/evidence/6066-16-07-signal-transform-check.md` | 66.3.0 信号灯四朝向包围盒自检 + 8 条 summon 参数校验（离线，单模型版） |
| 6066-16-07 | `docs/evidence/6066-16-07-hybrid-signal-check.md` | 66.4.0 混合方案离线校验：16 条 summon 与公式一致 + 四朝向包围盒（1.1×0.45×0.306、距墙 0.06） |
| 6066-16-07 | `docs/evidence/6066-16-07-signal-acceptance.md` | T1 实机验收单（66.5.0 已更新；实机待回填） |
| 6066-16-08 | `docs/evidence/6066-16-08-signal-concrete-lens.md` | 66.4.0 CMD 玻璃罩 vs 66.5.0 混凝土罩实机对照 + 用户选型 + 新几何 1.1×0.45×0.6965 |
| 6066-16-08 | `docs/evidence/6066-16-08-airport-lamps-block.md` | 66.6.0 机场灯 1–10 号全方块化：件表、尺寸迭代（灯珠 1→0.5px、底板 0.5→0.375）、档位释放 |
| 6066-16-08 | `docs/evidence/6066-16-08-end-lamp-block.md` | 66.7.0 跑道端灯全方块化：逐元素件表、灯箱厚度/灯珠位置迭代、`light` 只剩 8 |
| 6066-16-08 | `docs/evidence/6066-16-08-papi-block.md` | 66.8.0 PAPI 全方块化：灯体 7 件 + 灯头 4 件、`papi_head_update` 双写坑、档位全清 |
| 6066-16-08 | `docs/evidence/6066-16-08-papi-heads-regression.md` | 66.8.1 PAPI 灯头回归：现象/根因（谓词误含 `i0..i3`）/修复/探针验证（7 体 + 4 头）、空服挂起坑 |
| 6066-16-08 | `docs/evidence/6066-16-08-guard-lamp.md` | 66.9.0 新增 14 号跑道警戒灯：件表与四朝向推导、实机转换 5 件、`take_lamp_floor` 回收返还纸 + 框 |
| 6066-16-08 | `docs/evidence/6066-16-08-pickup-paper-regression.md` | 66.9.1 回收不还纸：端灯/PAPI 漏打灯罩标签、离线对账、构建校验、实机各还 1 纸 |
| 6066-16-08 | `docs/evidence/6066-16-08-guard-blink.md` | 66.10.0 警戒灯压扁 + 双黄灯交替闪：几何、`guard_blink` 相位、实机亮度采样、`data merge` 单目标坑 |
| 6066-16-08 | `docs/evidence/6066-16-08-extra-lamps.md` | 66.11.0 新增 15–17 号：三盏件表、`gen_extra_lamps` 区域隔离、实机件数与回收还纸 |
| 6066-16-08 | `docs/evidence/6066-16-08-obstruction-blink.md` | 66.11.0 障碍灯慢闪：6s 周期选型、`obstruction_blink` 相位、实机亮度采样 |
| 6066-16-08 | `docs/evidence/6066-16-08-helipad-white.md` | 66.16.0 坪灯双色：17 改名 + 18 新增（同几何换色）、两盏回收各还对应纸 |
| 6066-16-08 | `docs/evidence/6066-16-08-light-weather-probe.md` | 光照/天气自动亮灯可行性实测（未实现，暂缓）：服务端光照、雨/雷雨差异、`weather_check` 用法与推荐方案 |
| 6066-16-08 | `docs/evidence/6066-16-08-t1-acceptance.md` | T1 自动验收：18 种灯件数、天花板保护、相邻隔离、回收还纸、四朝向、零资源包引用；含三个测量坑 |
| 6066-16-08 | `docs/evidence/6066-16-08-signal-width-1.md` | 66.13.0 机动车信号灯：改名 + 1.0 格宽；四朝向件数/1.0 NBT/旧名不转/天花板/回收/相邻隔离 |
| 6066-16-08 | `docs/evidence/6066-16-08-vehicle-signal-cycle.md` | 66.14.0 三色循环：五相位亮度、灯罩顺序/颜色、tick 驱动计数器、宽度回归 |
| 6066-16-08 | `docs/evidence/6066-16-08-vehicle-signal-axis-60s.md` | 66.15.0 两轴交替 60s：七相位 Z/X 亮度、无双绿、轴向标签、宽度/回收回归 |
| 6066-16-08 | `docs/evidence/6066-16-08-signal-margins.md` | 66.16.0 四边等距：外壳 1.0×0.375、灯罩 0.65、四边距/间隙 0.0665；NBT/两轴/宽度回归 |
| 6066-16-08 | `docs/evidence/6066-16-08-pedestrian-signal.md` | 66.17.0 行人灯：竖向双灯几何、四朝向、双相位/绿闪、机动车回归、回收/边界 |
| 6066-16-08 | `docs/evidence/6066-16-08-pedestrian-phase-fix.md` | 66.17.1 相位修正：反相→同相，Z/X 绿闪窗口交换；同轴同色与回收回归 |
| 6066-16-08 | `docs/evidence/6066-16-08-pedestrian-resize.md` | 66.18.0 行人灯缩小：0.375×0.6875、灯罩 0.65、四边距 0.0665；四朝向/相位/回收回归 |
| 6066-16-08 | `docs/evidence/6066-16-08-warning-lamp.md` | 66.19.0 黄闪警示灯：件表/四朝向/1 Hz 相位（函数级 + tick 级）/回收/相邻/边界；`tick step` 在测试服冻结态不可用的坑 |
| 6066-16-08 | `docs/evidence/6066-16-08-human-eye-acceptance.md` | T1 人眼验收：用户逐盏实测 60 种灯，外观/行为/回收无遗留问题 |
| 6066-16-08 | `docs/evidence/6066-16-08-block-signal.md` | 66.60.0 区间信号机：几何/占用检测盒/四朝向/47·49 格/侧向/背后/回收/边界；`dx/dy/dz` 是尺寸不是区间的坑 |
| 6066-16-08 | `docs/evidence/6066-16-08-entry-signal.md` | 66.61.0 进站信号机：三灯几何/两段式检测/四朝向/红黄绿三显示/边界/回收/边界保护 |
| 6066-16-08 | `docs/evidence/6066-16-08-rail-signal-material.md` | 66.66.0 铁路信号材质区分：61/66 外壳 `netherite_block`、公路灯 `black_concrete`；NBT 复核与旧灯重放说明 |
| 6066-16-08 | `docs/evidence/6066-16-08-resourcepack-freeze.md` | 资源包冻结：只发数据包、build 输出、最后一版资源包 SHA-1 与旧存档兼容说明 |
| 6066-16-08 | `docs/evidence/6066-16-08-signal-detect-tighten.md` | 66.66.1 检测盒收紧：纵向下 1 上 1、横向左右各 1 格；扫描验证与误报复现 |
| 6066-16-09 | `docs/evidence/6066-16-09-detector-rail.md` | 66.63.0 信号机读探测铁轨：优先读 powered、无铁轨回退扫描；强制 powered 的验证与空服暂停坑 |
| 6066-16-09 | `docs/evidence/6066-16-09-detector-timer.md` | 66.63.1 离轨计时：130 tick 倒计时、期间再压轨重置、归零变绿；`/reload` 不重跑 load 的坑 |
| 6066-16-09 | `docs/evidence/6066-16-09-timer-6s.md` | 66.63.6 倒计时改 6s：160 tick、验证 160→115→5→0 |
| 6066-16-09 | `docs/evidence/6066-16-09-entry-yellow.md` | 66.63.3 进站机两段：timer 65 红 / 60 黄 / 5 黄 / 0 绿；黄灯阶段再压轨重置红 |
| 6066-16-09 | `docs/evidence/6066-16-09-rename-signals.md` | 66.63.4 改名：新名转换 + 回收返还新名纸 + 旧名兼容 |
| 6066-16-09 | `docs/evidence/6066-16-09-crossing-lamp.md` | 66.64.0 道口信号灯：几何/四朝向/左右 ±48 检测/47·49 边界/交替闪相位/tick 集成/回收删除/天花板地面/警铃空服坑 |
| 6066-16-09 | `docs/evidence/6066-16-09-interaction-box.md` | 66.64.1 点击箱收紧：三种旧尺寸实测、interaction 命中盒以实体位置为中心、新尺寸表、实机 Pos/尺寸/4 例回收、take_signal 半径修正 |
| 6066-16-09 | `docs/evidence/6066-16-09-searchlight-panel.md` | 66.66.0 探照灯 HiOre 控制面板：mixin 入口、trigger 协议、动作 id、可选依赖/反射、实机按钮验证 + 截图 |\n| 6066-16-09 | `docs/evidence/6066-16-09-searchlight-pitch.md` | 66.66.0 探照灯俯仰三档：48 姿态、后盖箱、`search_apply_pose` 集中落变换、回收/老灯兼容实机数据、下压截图 |\n| 6066-16-09 | `docs/evidence/6066-16-09-searchlight-custom-pipeline.md` | 探照灯自建无雾 `position_color` 管线实机可用：自带 shader + `MATRICES_PROJECTION` + 客户端 init 登记；根因 **66.6 reverse-Z**（`GREATER_THAN_OR_EQUAL`）；A/B 对照与截图 |
| — | `docs/evidence/README.md` | 证据目录约定与命名规则 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-beam-config.md` | 26.26.0 探照灯：俯仰 7 档 ±45°（角度标签、112 套、旧标签迁移）、HiOre 六行面板、射程 10–100 无极 + 张角 15/30/45/60° 按灯存客户端配置（默认 50/45）、修客户端潜行判定与 search_pickup 误删 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-config-cleanup.md` | 26.26.0 探照灯配置残留清理（D49）：面板打开校验 + 3 秒扫描 64 格内已加载条目 / 连续 2 次缺失才删 / 删除落盘；实机回收后 3.73s 行消失、同坐标重放回默认 50/45、远处假条目保留 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-iris-shaders.md` | 26.26.0 探照灯 Iris 光影兼容（D50）：根因自建管线不在 shaderpack program 映射（Missing program）、`IrisCompat` 切原版自发光半透明 + 跳过阴影 pass；实机光影开/关两套截图与日志 |
| 2026-12-10 | `docs/evidence/2026-12-10-hiore-version-hard-fail.md` | 客户端 26.12.10 HiOre 版本硬性检查（D51）：旧版 26.46.57 无 OreBox → 启动抛错终止并提示更新；26.52.60 正常开面板；MFS 硬依赖 HiOre 的测试坑 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-beam-occlusion-probe.md` | 探照灯光柱"穿墙"调查（D52，待实现）：深度测试已生效但锥面延伸满射程；CPU 32 射线裁剪方案、验收、开灯/关灯对比、测试现场 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-beam-occlusion.md` | 客户端 26.12.11 探照灯光柱方块遮挡（D52，已实机）：`BeamOcclusion` 32 射线 / 4 tick / 96 格 / 已加载区块；同机位立墙无光柱 vs 拆墙满长、石板侧面齐平截止、光影开/关、服务端 `tick query` 6.1ms、日志 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-glass-tint.md` | 客户端 26.12.12 玻璃透光 + 染色玻璃染色（D53）：白名单（排除遮光玻璃）、玻璃板按立方体出射继续 clip、`DyeColor` 取色 + 拉满亮度 + 多层相乘、`emitCone` 分段（白→彩分界在玻璃上）；实机普通玻璃穿过 / 红玻璃染色 / 遮光玻璃挡 / 玻璃板生效 / 左右红蓝分扇区染色 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-ceiling-mount.md` | 数据包 26.27.0 探照灯吊装（D54）：`Facing:0b`→`convert_frame_ceiling`→`convert_search_ceiling`；吊装 = 地面姿态绕朝向轴 180°、补俯仰档、默认持平；`search_apply_pose` 分派两份 112 套；吊装箱 y=0.75；pickup/repair 分支；实机 5 件 + 1 箱、`Rx(180)`、转身/俯仰、回收/修复、非探照灯纸不转换、面板 0°、光柱与截图 |
| 2026-12-24 | `docs/evidence/2026-12-24-laser-lamp.md` | 26 号激光灯转轴盖改黑色（D80，26.46.0 + 客户端 26.12.30）：13 件独立移动头（黑色单底板/灰色混凝土 4px 宽灯弓/黑转轴盖/扁长灯箱/内嵌小石英灯孔）；简单替换，只做离线检查；26.39.0–26.45.0 中间外观废弃 |
| 2026-12-24 | `docs/evidence/2026-12-24-searchlight-rule-refactor.md` | 客户端 26.12.31（issue #1）：`SearchlightModel` + `SearchlightCommands` 统一俯仰表/trigger 顺序；Gradle、自检 108 项、数据包动作对照、隔离 profile 启动 |
| 2026-12-25 | `docs/evidence/2026-12-25-release-26.12.31.md` | 发布纯客户端 v26.12.31：仅客户端 26.12.31 附件（106052 字节，SHA-1 `12150e6c`），数据包 26.46.0 不变；Release id `496454723`；PCL 主实例换装并校验 |
| 2026-12-30 | `docs/evidence/2026-12-30-hiore2-vue-ui.md` | 客户端 26.12.32（D81）：HiOre 2.0 Vue AOT + Modern 512×288 UI；模组中心 `registerLauncher` + 两行中文简介；L/关于/大灯/小灯/激光灯/无 HiOre 实机；AOT 坑与 jar 校验 |
| 2027-01-01 | `docs/evidence/2027-01-01-lights-ui-redesign.md` | 客户端 27.1.1（D82）：深海军蓝 / 信号绿 `LightsPanelTheme`、侧栏 + 主区卡片、HarmonyOS Sans HD、模组中心重挂载条件组修复；L 渲染/关于/持久化、三种单灯、滑条/旋转协议、测试场清理 |
| 2027-01-01 | `docs/evidence/2027-01-01-pitch-stepper.md` | 客户端 27.1.2（D83）：13 档俯仰 dropdown 裁剪 → `− / 当前角度 / +` 步进器；Host 按 7/13 档夹取；10 tick 防抖 + 关闭 flush；大灯 `-90/+90`、小灯 `+45`、单命令与实机截图 |
| 2027-01-01 | `docs/evidence/2027-01-01-yellow-theme-centered-pitch.md` | 客户端 27.1.3（D84）：底板不变、强调色改淡黄；俯仰数值 Java slot `OreLabel(TextAlign.CENTER)` 居中；L 渲染页、+30°/+45° 截图与 `airport.ui=26` / `airport_ptilt_p45`；PCL 换装 |
| 2027-01-01 | `docs/evidence/2027-01-01-lights-logo.md` | 客户端 27.1.4（D85）：SVG → 128×128 PNG、`fabric.mod.json` icon（PCL/Fabric 模组 logo）、HiOre 切换菜单 `textureIconId` 替换三条杠；隔离 profile 实机抽屉截图与 jar 校验 |
| 2027-01-01 | `docs/evidence/2027-01-01-release-27.1.4.md` | 发布纯客户端 `v27.1.4`（Release id `505746221`，仅 163131 字节客户端 jar，SHA-1 `7aab215c`/SHA-256 `f3d29db2`，下载复算一致）；汇总 27.1.1–27.1.4 UI 阶段；数据包 26.46.0 保持、未重传；PCL 换装与远端推送校验 |
| 2027-01-01 | `docs/evidence/2027-01-01-panel-live-refresh.md` | 客户端 27.1.5（本地构建）：单灯面板每 10 tick 回读灯罩/共享总线，Host getter 实时绑定与 dirty/settle 防抢值；外部共享值/电源/俯仰回显、本地拖动/俯仰/亮度、重开与模组中心往返截图；顺带确认 26.46.0 `search_toggle_at` 既有问题 |
| 2027-01-01 | `docs/evidence/2027-01-01-searchlight-toggle-fix.md` | 数据包 26.46.1（本地构建）：临时 tag 锁存切换前状态，修复关灯后无法重新开灯；大/小/激光灯开→关→开、红石锁定/临时 tag 清理、客户端面板关→开端到端与截图 |
| 2027-01-01 | `docs/evidence/2027-01-01-pcl-install-27.1.5.md` | 按用户指示把客户端 27.1.5 换装 PCL 主实例：旧 27.1.4 移入 `.mcoo-backups`，新 jar 与构建产物 SHA-1 一致，mods 仅保留 27.1.5 一份 |
| 2027-01-01 | `docs/evidence/2027-01-01-release-26.46.1.md` | 发布 v26.46.1（数据包 26.46.1 + 可选客户端 27.1.5）：Release id `506215767`、两附件 id/大小/digest、下载后 SHA-1/SHA-256 复算一致、tag/main 远端校验 |
| 2027-01-01 | `docs/evidence/2027-01-01-ui-black-frame-iris.md` | 客户端 27.1.6（已发布 `v27.1.6`）：Iris 光影下打开模组 UI 偶发单帧黑背景；根因是 HiOre 每帧请求的 vanilla GUI 模糊 pass；两面板 `blurBackground()` 改为 `!IrisCompat.shadersActive()`；原始 27.1.5 13 次打开 2 次暗帧 vs 修复 10 次打开 0 暗帧；黑帧与修复截图、jar SHA |
| 2027-01-01 | `docs/evidence/2027-01-01-release-27.1.6.md` | 发布纯客户端 `v27.1.6`（Release id `506332085`，asset id `982997163`，164074 字节，SHA-1 `984b9ea5…`/SHA-256 `d7b3a0a0…`，下载复算一致）；tag `v27.1.6` → `52c5c9c`；数据包保持 `v26.46.1` 未重传 |
| 2027-01-01 | `docs/evidence/2027-01-01-mod-ui-black-frame-global.md` | 客户端 27.1.7：27.1.6 只修本模组两个面板，HiOre 模组中心/其它 HiOre 面板/Clair 面板仍调用模糊；新增 `GameRendererBlurMixin` 取消非原版界面的 `processBlurEffect`；模组中心与 Clair 背景由模糊变清晰，876 帧 8 轮 0 暗帧 |
| 2027-01-01 | `docs/evidence/2027-01-01-release-27.1.7.md` | 发布纯客户端 `v27.1.7`（Release id `506467888`，asset id `983716864`，165160 字节，SHA-1 `64a2edd3…`/SHA-256 `6af4c007…`，下载复算一致）；tag `v27.1.7` → `1e7118c`；数据包保持 `v26.46.1` 未重传 |
| 2027-01-01 | `docs/evidence/2027-01-01-ui-black-frame-setscreen.md` | 客户端 27.1.8：真正根因为 `Minecraft.setScreenAndShow` 强制 `renderFrame(false)` 跳过世界提取（Alioth MFS #1315 / Clair #1266 / HiOre #1336）；新增 `ScreenSwitch.show` 调 `Gui.setScreen`，替换 4 处并撤销 27.1.6/27.1.7 模糊屏蔽；隔离开关光影四组 4169 帧 0 暗帧，恢复模糊背景 |
| 2027-01-01 | `docs/evidence/2027-01-01-release-27.1.8.md` | 发布纯客户端 `v27.1.8`（Release id `506513616`，asset id `983952044`，164524 字节，SHA-1 `56ff0707…`/SHA-256 `0998797b…`，下载复算一致）；tag `v27.1.8` → `deff5c6`；数据包保持 `v26.46.1` 未重传 |
| 2027-01-01 | `docs/evidence/2027-01-01-pcl-install-27.1.8.md` | PCL 主实例换装客户端 27.1.8：27.1.7 移入 `mods\.mcoo-backups`（哈希不变），装 27.1.8（164524 字节，SHA-1 `56ff0707…`/SHA-256 `0998797b…`）；`mods` 根目录仅 1 只本模组客户端 jar |
| 2026-12-10 | `docs/evidence/2026-12-10-client-render-panel.md` | 客户端 26.12.13 客户端渲染面板（D55）：L 键（KeyMapping + OptionsMixin + KeyboardHandlerMixin，避开「进度」同键）、HiOre 320×142 面板、两个并排开关、关 PAPI=服务端兜底/关探照灯=不画光束不算遮挡、`mcoo_lights_render.txt` 持久化；实机冻结法 PAPI A/B、光柱 A/B、改键/重启读回、右键面板保留 |
| 2026-12-10 | `docs/evidence/2026-12-10-client-beam-segments-range.md` | 客户端 26.12.14 光束精度六档 + 射程默认 100/上限 200（D56）：`RenderSettings.segments` 与 `SearchlightCone`/`BeamOcclusion` 动态段数、L 面板 `OreSegmentedControl`、`BeamConfigStore` 默认/上限、`LAMP_RADIUS 208`；实机 16/32/128 切换、默认 100/拖到 200、200 格 ×128 段光柱、耗时日志 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-panel-segmented.md` | 客户端 26.12.15 单灯面板俯仰/张角改分段按钮（D57）：`OreSegmentedControl` + `tick()` 轮询、俯仰 trigger / 张角本机配置、射程仍无极滑条；实机面板截图、+15°→`airport_ptilt_p15`、60°→配置、恢复 -30°/45° |
| 2026-12-10 | `docs/evidence/2026-12-10-panel-lip-row-swap.md` | 客户端 26.12.16 选中条淡黄 + 单灯面板张角/射程对调（D58）：`PanelTheme` 覆盖 `ACCENT_LIP` 为 `0xFFFFE08A`（两个面板共用）、行顺序调整、初始化顺序重构；实机两张面板截图与点击验证 |
| 2026-12-10 | `docs/evidence/2026-12-10-searchlight-redstone.md` | 数据包 26.28.0 探照灯红石灯联动（D60）：附着方块红石灯 `lit` 同步（亮强制开 + 手动锁、亮→灭复位一次、之后手动）、地面/吊装分支、非红石灯回退；`search_redstone_*` 函数 + tick 5 tick 轮询 + `search_toggle_at` 红石锁；实机亮/灭光柱截图与 tag/brightness 验证 |
| 2026-12-10 | `docs/evidence/2026-12-10-client-26.12.17-release.md` | 发布客户端 v26.12.17（纯客户端）：tag/Release、只附客户端 jar（87406 bytes，SHA-1 `2ce58523`/SHA-256 `fb9c5364`）、数据包仍 26.27.0、更新说明、下载校验 |
| 2026-12-10 | `docs/evidence/2026-12-10-hiore-mod-switcher.md` | 客户端 26.12.17 HiOre 跨模组切换 + 标题行/设置关于页（D59）：读完作者仓库 + Wiki 全量文档；`HiOreScreenRegistry` 注册 `mcoo_lights:panel`、`HiOreHost#openModSwitcher` 左侧抽屉、`OreIcons.MENU` 汉堡按钮；标题行 + `OreTabs`「⚙ 设置/ⓘ 关于」两页（`ui/PanelIcons` 自定义 8×8 图标，设置页原功能、关于页版本/简介/GPL-3.0/致谢/作者 `RSDPolarbear / McooServers`/`Copyright © McooServers`、无完成按钮）；客户端许可 GPL-3.0-only；与 MFS 双向切换、页签切换、开关写盘实机截图/日志，右键单灯面板未变对照 |与 MFS 双向切换、页签切换、开关写盘、关于页开抽屉实机截图/日志，右键单灯面板未变对照 |
| 2026-12-10 | `docs/evidence/2026-12-10-release-26.27.0.md` | 发布 v26.27.0 + 客户端 26.12.16：构建产物 SHA-1/SHA-256、README/DEPLOY/Release 说明页更新、git push/tag、Release 附件与校验 |
