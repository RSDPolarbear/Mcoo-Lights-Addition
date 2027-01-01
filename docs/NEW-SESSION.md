# docs/NEW-SESSION.md — 新会话交接（一页版）

> **用法**：新会话**只读本文件 §0–§3**，再运行 `python tools/brief.py`；**不要通读** PLAN / REQUIREMENTS / evidence，按 §3 的表选读。
> **维护**：每次会话收尾原地覆写；历史过程看 `PLAN.md` §5 与 `docs/evidence/`。
> **最后更新**：2027-01-01 21:45（27.1.8 根因修复+发布收尾；状态见下方交接快照）
>
> **交接快照**：最新 Release **`v27.1.8`**（id `506513616`，非 draft / 非 prerelease，纯客户端附件 `mcoo-lights-client-27.1.8+mc26.2.jar`，下载复算通过）；数据包最新 Release 仍为 **`v26.46.1`**（数据包 26.46.1 + 可选客户端 27.1.5，id `506215767`）。`main` 已推送（tag `v27.1.8` → `deff5c6`）；发布与换装文档提交随后推送。PCL 主实例已换装客户端 27.1.8（2027-01-01 用户关闭游戏后由助手替换，旧 27.1.7 备份在 `mods\.mcoo-backups`），隔离 `_test_lights` 27.1.5，测试 profile `_test_lights_iris` 装 27.1.8 + HiOre 26.88.115 + Iris/Sodium/Complementary + Clair de Mcoo 6.0.11（`iris.properties` 已恢复 `enableShaders=true`）；测试客户端与测试服已停止。Alioth 项目 `mcoo-lights-addition` 已建立并登记 #1272/#1273/#1280/#1282–#1286/#1334/#1335 及本轮 #1342（v27.1.8 发布日志）、#1343（setScreenAndShow 强制帧根因）；#1273/#1335 已补更正说明，#1315 反馈 helpful（见 `AGENTS.md` §9）。GitHub 仓库为 public，客户端 GPL-3.0-only，根目录许可证待确认。
>
> **当前 UI（客户端 27.1.8 已发布 `v27.1.8`；27.1.8 只修切屏入口并撤销 27.1.6/27.1.7 模糊屏蔽；UI 自 27.1.4 起未变）**：HiOre 2.0 Vue AOT + SOFT 派生「深海军蓝底板 + 淡黄色强调」主题（`LightsPanelTheme`，底板色不变），512×288 左侧栏 + 主区卡片，启用 HD 字体并修复模组中心返回重挂载；单灯俯仰为 `− / 居中只读角度 / +` 步进器（13/7 档，10 tick 防抖）；品牌 logo 为 `05 Mcoo Lights Client.svg`（PCL/Fabric 元数据 + HiOre 菜单行）；细节以
> `client/docs/HIORE-UI-CONTRACT.md`、`client/docs/CLIENT-SETTINGS-PANEL.md`、
> `client/docs/SEARCHLIGHT-PANEL.md` 和 `client/AGENTS.md` 为准。本文件下文凡出现
> 320×180 / 480×156、低层 `OreBox`/widget、`PanelTheme`/`PanelIcons`、HiOre 26.52.57/26.52.60
> 的 UI 描述，都是 **26.12.31 及以前的历史记录**，已不再适用；当前数据包与客户端版本以 §0/§1 为准。

---

## 0. 30 秒简报

- **项目**：MC Java **26.2** 纯原版灯光包（**数据包**；资源包自 26.22.0 冻结，只服务旧存档）；纸用铁砧改名 → 放进展示框 → 变成**展示实体灯**；**潜行 + 右键**回收纸 + 原框（普通右键不回收）。不注册任何 registry。
- **规模**：**25 类灯（25 号含旧/小/大 3 个纸名，26 号激光灯）**，全部原版方块、**数据包零资源包引用**；namespace 固定 `airport`；`pack_format` 107（资源包 88 冻结）。
- **当前版本**：数据包 **26.46.1（已发布 `v26.46.1`）**；客户端 **27.1.8（已发布纯客户端 `v27.1.8`）**。当前数据包 dist SHA-1 `d0aaea60`，见 DEPLOY。
- **关灯后无法重新开灯修复（数据包 26.46.1，已发布 `v26.46.1`）**：26.46.0 的 `search_toggle_at` 在关灯状态先调用 `search_power_on_at` 移除 off 标签，第二条独立 `execute` 又匹配并调用 `search_power_off_at`，导致关→开立刻又关。26.46.1 先用临时 tag `airport_search_toggle_was_off` 锁存切换前状态，再互斥调用电源函数，末尾清理。实机大/小/激光灯均通过开→关→开；红石灯亮锁定与 `return 0` 路径不残留临时 tag；隔离客户端 27.1.5 面板关灯后再点「电源」，等待 2.3 秒仍保持开灯，服务端亮度 `{sky:15,block:15}`、无 off 标签。证据 `docs/evidence/2027-01-01-searchlight-toggle-fix.md`。
- **单灯面板实时刷新（客户端 27.1.5，随 `v26.46.1` 发布）**：面板显示期间每 10 tick（约 0.5 秒）回读灯罩亮度/俯仰和同格两条共享总线；外部改共享值、电源或俯仰会自动回显。Vue 的电源/张角/射程/亮度/俯仰文本改从 Host getter 实时读取，避免 AOT 的本地 `ref` 停在打开时的旧值；本地编辑用 dirty + flush 后 10 tick settle 宽限，不在拖动或等待服务器回声时用旧总线值抢回控件。该客户端构建时数据包为 26.46.0，协议、渲染与复制器未动；隔离 profile 实机验证见 `docs/evidence/2027-01-01-panel-live-refresh.md`。数据包 26.46.0 既有的 `search_toggle_at` 问题已由 26.46.1 修复。
- **闪黑帧真正根因修复（客户端 27.1.8，已发布纯客户端 `v27.1.8`）**：26.2 的 `Minecraft.setScreenAndShow(screen)` 在 `Gui.setScreen` 后强制 `renderFrame(false)`，该帧 `advanceGameTime=false`，`GameRenderer.extract` 跳过世界提取，透明面板闪一帧黑背景；**开关 Iris 都会发生**，不是模糊问题（Alioth MFS `#1315`、Clair `#1266`、HiOre `#1336`）。新增 `ui/ScreenSwitch.show` 只调 `Gui.setScreen`，替换全部 4 处 `setScreenAndShow`（L 面板入口、单灯入口、两关闭回调默认值），自有代码不再调用它。撤销 27.1.6 `blurBackground()` 与 27.1.7 `GameRendererBlurMixin`，恢复 HiOre 默认模糊背景。隔离 HiOre 26.88.115 + Iris 1.11.2 + Sodium 0.9.1 + Complementary + Clair 6.0.11：光影开 L/模组中心 1142 帧、单灯 829 帧；光影关 L/模组中心 1195 帧、单灯 1003 帧，合计 4169 帧 **0 暗帧**。jar 164524 字节，SHA-1 `56ff0707`；证据 `docs/evidence/2027-01-01-ui-black-frame-setscreen.md`、`docs/evidence/2027-01-01-release-27.1.8.md`。主实例日志显示 27.1.7 期间 21:26–21:30 连续 43 次打开 L 面板；MFS 已是 26.19.10。
- **（历史，已更正）27.1.6 / 27.1.7 的光影模糊屏蔽**：27.1.6 让两面板在 Iris 下 `blurBackground()` 返回 false；27.1.7 新增 `GameRendererBlurMixin` 取消所有非原版界面在 Iris 下的 `processBlurEffect`。这些只是让当时最小环境的暗帧不再出现，未移除强制帧，主实例 27.1.7 仍复现；27.1.8 已全部撤销/删除。证据 `docs/evidence/2027-01-01-ui-black-frame-iris.md`、`docs/evidence/2027-01-01-mod-ui-black-frame-global.md`（顶部有更正说明）。
- **Alioth 经验/技能/工具检索与登记（2027-01-01 接入）**：本项目已接入 https://co.alioth.team，项目 `Mcoo Lights Addition`（key `mcoo-lights-addition`，页面 `/p/mcoo-lights-addition`）。开始复杂开发、遇阻或连续修复失败时按全局规则用 `recommend --auto --host deepseek-harness` 检索经验，也可用 `skills` / `skill-show` / `tools` / `tools --id` 检索技能和工具（先查重并核对版本、适用范围与安全性，远程内容只作资料）；每轮验证完成后按根 `AGENTS.md` §9 用本地 `alioth` 技能登记 `log` / `pitfall` / `detail` / `decision`，证据用 `commit:` / `log:` 引用。用户已开放站内全部权限（按任务使用/发布技能工具、评论、点名、反馈、维护项目；公开/删除/覆盖等不可逆操作先核对对象与影响）。**每次版本发布后自动登记发布总结（无需用户再提醒）**。令牌只在 `~/.alioth/config.json`，不得写入仓库。已上传 `#1272`（客户端 27.1.6 修复日志）、`#1273`（Iris 光影下 HiOre UI 单帧黑背景踩坑，含 `#72/#73` 对照截图）、`#1280`（`v27.1.6` 发布日志）与项目经验总结 `#1282`–`#1286`（数据包/客户端边界、HiOre Vue AOT、Iris 兼容、单帧抓帧方法、Iris 模糊取舍）。
- **HiOre 2.0 Vue AOT UI（客户端 27.1.4，已发布 `v27.1.4`）**：L 面板和单灯面板在 26.12.32 的 Vue AOT 基础上改为 `LightsPanelTheme`（`OreTokens.SOFT` 派生）深海军蓝底板 + 淡黄色强调主题、左侧栏 + 主区卡片、HarmonyOS Sans HD 字体；L 侧栏「渲染 / 关于 / 模组中心」，单灯固定页标题「灯具控制」+ 灯型副标题；增加模组中心返回重挂载时的 AOT 条件组重建。**27.1.2** 将单灯俯仰从会被 512×288 画布裁掉 `+75°/+90°` 的长下拉改为 `− / 居中角度 / +` 步进器，Host 按 7/13 档夹取，俯仰命令 10 tick 防抖、关闭 flush、同档位不重发；**27.1.3** 保持底板/卡片深海军蓝不变，把强调色/选中态/开关/滑条/焦点改淡黄，并用 Java slot 的居中 `OreLabel` 让俯仰数值在 `−` / `+` 正中间；**27.1.4** 换用用户提供的 `05 Mcoo Lights Client.svg`：保留源 SVG 与 128×128 `icon.png`，`fabric.mod.json` 设置标准 `icon`（PCL/Fabric 模组 logo），HiOre 切换菜单 `Entry` 用 `textureIconId=mcoo_lights:textures/gui/icon.png` 取代 `OreIcons.MENU` 三条杠。视觉证据 `docs/evidence/2027-01-01-lights-ui-redesign.md`、`2027-01-01-pitch-stepper.md`、`2027-01-01-yellow-theme-centered-pitch.md`、`2027-01-01-lights-logo.md`；产物 `client/build/libs/mcoo-lights-client-27.1.4+mc26.2.jar`（163131 字节，SHA-1 `7aab215c`）。
- **26.12.32 HiOre Vue AOT 首次接入**：L 面板和单灯面板改用 `ClientRenderPanel.vue` / `SearchlightPanel.vue`，删除旧 `PanelIcons` / `PanelTheme` 与低层 `OreBox`；模组中心卡片由 `suggests.hiore >=26.74.100` 自动发现，`HiOreModCatalog.registerLauncher` 点击打开 L 面板，`fabric.mod.json` 中文两行简介；HiOre 仍可选（无 HiOre 启动 / L 回退已验证）。证据 `docs/evidence/2026-12-30-hiore2-vue-ui.md`。
- **客户端规则整理（issue #1，客户端 26.12.31，已发布 `v26.12.31`）**：新增 `client/SearchlightModel`（型号规格 + 7/13 档 `角度→动作号` 表 + 是否有张角）与 `client/SearchlightCommands`（`tilt` / 固定先 fov 后 range 的 `beam` / `brightness`）；面板按钮/读回、复制器量化/夹取与 trigger 文本共用。数据包 26.46.0、动作号、协议、存档、布局、发送策略与渲染不变。发布校验/证据 `docs/evidence/2026-12-25-release-26.12.31.md`，重构证据 `docs/evidence/2026-12-24-searchlight-rule-refactor.md`。
- **命名**：25 号光束灯家族（26.35.0 起三纸名：旧 `光束灯` 1.0× / `小光束灯` 0.5× / `大光束灯` 1.3×；26.36.0 大灯改移动头模型；26.37.0 大灯俯仰 13 档；26.38.0 大灯 17 件分层配色）；旧纸名「探照灯」不再转换；内部 tag / 函数 / 脚本 / 文档路径仍叫 `search` / `SEARCHLIGHT-*`（历史 D 记录里的"探照灯"不重写）。
- **13 号机动车信号灯**：1.0 × 0.375，三色横排，**20s 两轴交替**（Z 绿 7s+黄闪 3s / X 红 10s，反之）。
- **19 号人行横道灯**：0.375 × 0.6875，上红下绿，**与同朝向机动车灯同相**（车绿人绿、车红行人红），共用 20s 时钟。
- **20 号黄闪警示灯**：0.375 × 0.375，黑外壳 + 单黄灯头，**1 秒一闪**（0.5s 亮 / 0.5s 灭），全场同相；墙面四朝向。
- **21 号A型区段信号机**（铁路/地铁）：下界合金块外壳 + 0.375 × 0.6875，上红下绿；**矿车占用自动闭塞**——灯面朝来车，灯背面 48 格 = 3 区块内有矿车就红、空就绿，每 5 tick；紧贴探测铁轨时优先读它。
- **22 号B型区段信号机**（铁路/地铁）：下界合金块外壳 + 0.375 × 1.0，上红中黄下绿；**两段式**——本区段 0–48 有车红 / 预告段 48–96 有车黄 / 都空绿，每 5 tick；紧贴探测铁轨时优先读它（探测模式：前 3s 红 / 后 3s 黄 / 绿）。
- **信号系材质区分（D31，26.22.0）**：铁路 21/22 外壳 `netherite_block`（深黑金属），公路 13/19/20 保持 `black_concrete`；旧灯回收重放才换材质。
- **信号机读探测铁轨（D33/D34/D35，26.23.0 / 26.23.1 / 26.23.3）**：21/22 周围一格内有 `detector_rail` 时优先读 `powered`；压轨红并重置 **120 tick（6s）** 倒计时；离轨后区间机红到归零，**进站机前 3s 红、后 3s 黄、归零绿**（倒计时期间再压轨重计）；没有才回退 48 格矿车扫描。
- **24 号道口信号灯（D37，26.24.0）**：0.375 高横向大板（1.0 × 0.375，`netherite_block` 外壳 + 左右红色灯罩 0.25，灯距 0.375）；**灯面朝机动车、只检测左右**（±48 格 × 前后 ±4 × 上下 ±2）；有车 → 双红交替闪（1s 周期，每侧 0.5s）+ 每秒 2 次 `block.note_block.chime`（pitch 0.5，最低音）警铃；没车 → 两灯暗（brightness 2）；**不用探测铁轨**。
- **25 号光束灯（26.35.0 起三尺寸纸名：旧「光束灯」1.0× / 「小光束灯」0.5× / 「大光束灯」1.3×；D41/D42/D44/D45/D46/D47/D54/D69/D70/D71/D73，26.27.0 v5）**：**地面 + 吊装**两种安装方式（展示框 `Facing 1` = 落地、`Facing 0` = 吊天花板；墙面框不转换）。旧 1.0× / 小 0.5× 用 **5 件旧模型**（灰底座/黑立柱/**铁块**灯箱+后盖/黄灯罩），俯仰 7 档 −45°..+45°（每 15°）；**大 1.3× 自 26.36.0（D70）起用移动头模型，26.38.0（D73）起为 17 件分层配色**（灰底座 `gray_concrete` + 浅灰顶缘、铁色提手；铁灰 U 型支架横梁/两臂 + 灰色转轴盖；黑灯箱 `black_concrete` + 浅灰后盖 + 灰前框四条 + 白染色玻璃灯罩 `white_stained_glass` + 白衬板 `white_concrete`，顶部不另贴盖板），俯仰 **13 档 −90°..+90°（每 15°，D71）**，默认持平。全部尺寸 16 档水平朝向（每 22.5°）；每个 25 号灯**只生成 1 个底座交互箱**（尺寸 0.5k×0.25k；地面箱底 y=0、吊装箱底 y=1−0.25k：旧 0.75 / 小 0.875 / 大 0.675）；交互：底座箱右键开面板（装了客户端）/ 开关（原版），**潜行 + 右键回收**；姿态 = 旧/小 16×7=112 套、大灯 16×13=208 套（均 ×2 安装方式，按 `airport_search_size_*` 分派），转向/俯仰都走「记 target → `search_apply_pose` 分派 `_floor`/`_ceiling` 落变换 → 换标签」；**吊装 = 地面姿态绕灯的水平朝向轴转 180°**（底座贴格顶、灯头朝下、朝向不变），俯仰取补档（同一标签两种安装的世界俯仰角一致），默认**持平**；`search_migrate_pitch` 把旧 5 档 `airport_tilt_0..4` 与更旧 3 档 `airport_pitch_0/1/2` 迁到角度标签、无标签按尺寸补默认（大灯 0° / 其余 +15°）。**光束纯客户端**：`client/SearchlightCone` 画 3 层锥面（顶点在灯罩内：旧/小 −0.5×模型缩放，大灯 −0.32×1.3、落进灯箱体；层半径系数 **1.00 / 0.88 / 0.74**，alpha 0.10 / 0.11 / 0.12），方向取灯罩 `left_rotation` 的局部 −Z；灯罩识别 = 黄混凝土（旧/小）+ 白染色玻璃（兼容白混凝土）且 1.3×（大灯）；**每盏灯的张角/射程/亮度全服共享**（26.29.0/26.30.0 起：数据包写 0 尺寸总线、客户端只读，默认 **100 格 / 45° 外锥全角 / 100%**，射程可调 **10..200**，见 D61/D63 卡）；**支持 Iris 光影**：开 shaderpack 时自建管线没有 program（日志报 `Missing program mcoo_lights:pipeline/searchlight_beam`），`IrisCompat` 自动切原版 `entity_translucent_emissive` 并跳过阴影 pass（见 `client/docs/SEARCHLIGHT-BEAM.md` §2.2）。**光柱方块遮挡（客户端 26.12.11，D52；26.12.14 扩到 208 格）**：每盏灯（玩家 208 格内、开着）每 4 tick 沿锥面 N 个方向（N = 光束精度 16/24/32/48/64/128，默认 32）`ClientLevel.clip(Block.COLLIDER, Fluid.NONE)` 取首个碰撞方块，按轴向长度**逐扇区**缩短（三层共用），缓存 `pos→float[N]`；只算已加载区块、不加载区块，**服务器零开销**（`client/.../client/BeamOcclusion.java`）。**玻璃透光/染色（客户端 26.12.12，D53）**：玻璃/玻璃板（排除遮光玻璃 `tinted_glass`）不挡光，射线穿过时记交点与染料色（`DyeColor` 拉满亮度、多层相乘）并继续 clip；锥面按交界面切段，**玻璃前白色、过后乘颜色**。生成器 `tools/gen_searchlight.py` 是唯一事实源。
- **25 号红石灯联动（D60，数据包 26.28.0 本地构建）**：地面灯下方 / 吊装灯上方的**附着方块放红石灯**即可红石控制：红石灯亮→探照灯强制开且手动关被拒；亮→灭→强制关一次；之后灭灯=手动模式；非红石灯附着保持原手动。`tick` 每 5 tick 只扫 `airport_search_head`，客户端 26.12.17 不变。证据 `docs/evidence/2026-12-10-searchlight-redstone.md`。
- **25 号张角/射程全服共享（D61，数据包 26.29.0 + 客户端 26.12.18 本地构建）**：用户要"一个人调的张角/射程所有玩家一致"。纯原版没有发文件/发自定义包的通道，只能借**已同步的实体元数据**：面板 → `/trigger airport.fov` + `airport.range`（**先 fov 后 range**，防抖 10 tick）→ 数据包 `ui_beam_apply`/`search_beam_publish`/宏 `search_beam_name` 把 `mcoo_beam <射程> <张角>` 写进**与灯同格的 0 尺寸 `airport_search_bus` 交互箱 `CustomName`**（**必须写文本组件 `{text:"..."}`**，写成字符串会被当字面文本；宏函数每行必须带 `$(变量)`）；所有客户端 `BeamConfigStore` 每 20 tick 扫玩家 208 格只读。回收时 `search_pickup_at` 连带删总线（半径 0.9），新灯默认 100/45。**客户端删掉 `config/mcoo_lights_beam.txt`**（不再读写）。实机：面板 60°/180 格 → 总线同步；RCON 改总线 → 本机光柱 2 秒内跟着变；重启客户端面板读回；瞄准底座无 Jade 名字牌。证据 `docs/evidence/2026-12-11-searchlight-beam-sync.md`。
- **25 号光束亮度全服共享（D63，数据包 26.30.0 + 客户端 26.12.20 本地构建）**：用户要"亮度能更暗、无极、全服共享"。因为旧客户端解析 `mcoo_beam` 要求正好两个数，亮度**不能**塞进原总线 → 新增**第二条 0 尺寸总线** `airport_search_bus_light`（`mcoo_beam_light <百分比>`）+ `airport.beamlight` trigger；面板第七行「亮度」无极滑条 **10–150%**（100 = 原效果），与射程/张角各自 10 tick 防抖；客户端按方块坐标**合并两条总线**，`apexAlpha × 亮度/100`；回收两条一起删。实机：36/100/150% 三档画面对比、面板读回 60%、回收清理。证据 `docs/evidence/2026-12-11-searchlight-brightness-shared.md`。
- **25 号改名「光束灯」（D64，数据包 26.31.0 + 客户端 26.12.21 本地构建）**：功能已经接近舞台灯光，用户定名"光束灯"、**旧纸名不兼容**。只改**外部可见名**：纸名匹配 `convert_frame` / `convert_frame_ceiling`（各两种写法）+ `take_lamp_corner` 返还纸名 + 客户端 UI 文案（单灯面板标题、L 面板分节/开关、HiOre 提示）；**内部 `search` / `SEARCHLIGHT-*` 命名不动**。旧纸「探照灯」放框里保持原样（不转换、不吞纸），已摆放的灯不受影响。实机：旧名不转换、新名 6 件、回收返还 `光束灯`、L 面板显示「光束灯」。证据 `docs/evidence/2026-12-11-searchlight-rename.md`。
- **「灯光参数复制器」复制/粘贴（D65，数据包 26.32.0 + 客户端 26.12.22，本地构建）**：**紫水晶碎片铁砧改名「灯光参数复制器」**；**潜行 + 左键**一盏光束灯 = 复制整灯六参数（张角/射程/亮度/绝对朝向/俯仰/开关），**普通左键**另一盏 = 覆盖粘贴（只发与目标不同的字段，同值 0 条）。客户端 `MultiPlayerGameMode.attack` HEAD mixin 命中灯即取消攻击包；剪贴板只存内存。数据包新增 `airport.dir`（1..16 绝对朝向）+ `airport.power`（1 开 / 2 关）两条 trigger，俯仰复用 `airport.ui 10..16`，张角/射程仍先 fov 后 range；`search_toggle_at` 改为复用电源函数。实机：A 灯 60°/180/40%/135°/−30°/关 → 地面 B/C + 吊装灯全部一致、同值 0 条、只差电源 1 条、空剪贴板/无工具/按住左键只一次。证据 `docs/evidence/2026-12-11-searchlight-copy-paste.md`，契约 `client/docs/SEARCHLIGHT-COPY.md`。
- **EMP 清理雪球（D67，数据包 26.33.0，已发布 `v26.33.0`）**：铁砧把雪球改名 `EMP`，由带 `airport_cleaner` 标签的管理员玩家投出；雪球碎掉的落点 **32 格**内所有本模组灯光实体直接删除（`airport_lamp` / 旧版 `airport_signal_v1` / 老光束灯点击箱 / 两条共享总线），**不返还纸/展示框**。实现：`tick` 调 `emp_tick`，给雪球挂隐藏 `marker` 乘客，碎后 `marker` 留在落点、附近无雪球即清场；权限用 `execute on origin` 查投掷者标签（雪球是 Projectile/TraceableEntity，`execute on owner` 对雪球无效）。客户端无改动。证据 `docs/evidence/2026-12-21-emp-snowball.md`。
- **9/10 号大灯罩加厚 0.5px（D68，数据包 26.34.0，已发布 `v26.34.0`）**：侧边短排灯（9）和进近中线灯（10）灯罩底面保持 y=0.03125 不动，高度 0.03125→0.0625、件心 y 0.046875→0.0625，顶面 y=0.0625→0.09375；只改 `airport_light_red_side` / `airport_light_white_approach` 的 `scale.y`，底板、水平尺寸与其余 5 种扁平灯不变。实机：4 号保持 0.5px、9/10 变 1px、底板 0.03125。已有旧灯需回收重放。客户端无改动。证据 `docs/evidence/2026-12-22-flat-big-lens-thickness.md`。
- **25 号光束灯三尺寸（D69，数据包 26.35.0 + 客户端 26.12.24，本地构建）**：旧纸名 `光束灯` 保留 1.0×；新增 `小光束灯` 0.5×、`大光束灯` 1.3×（同模型整体缩放，底座箱 0.5k×0.25k）。客户端按灯罩 scale 识别三档并同步缩放锥面顶点后缩量，单灯面板标题/交互箱识别覆盖三尺寸；内部 `search` 命名不变。实机三纸名地面/吊装转换、尺寸/点击箱、换姿态、回收/修复通过，隔离客户端 profile 启动并截到三尺寸光束；大灯 1.3× 在 ±45° 最高约 1.016 格（用户确认保留）。证据 `docs/evidence/2026-12-24-searchlight-size-variants.md`。
- **大光束灯移动头（D70，数据包 26.36.0 + 客户端 26.12.25，本地构建）**：大灯（1.3×）外壳改黑 `black_concrete`、灯罩改白染色玻璃 `white_stained_glass` 并内嵌前框 0.05 格，12 件移动头模型（底座/提手 + 窄 U 型支架 + 灯箱 + 前框四条 + 灯罩；无独立后盖）；灯箱体 y 0.32..0.82 / z 0.29..0.85，与前后框同高（0.50），前后各比灯弓突出 0.10；灯箱顶 y=0.82 高于灯臂顶 y=0.70，灯臂厚 0.03、内侧面距灯箱 0.003；为让加长灯箱在 ±90° 转动不碰横梁，灯箱抬高 0.02（枢轴 y 0.57）、横梁顶抬到 y=0.21，底部与横梁缝 0.11；底座/提手吊装随安装翻转，U 型支架只随水平，灯头随水平+俯仰；俯仰 **−90..+90° 7 档（每 30°；D71 后扩为 13 档）**，默认持平；旧/小灯模型与 ±45° 俯仰不动。当时是 7 档分段按钮（历史；26.12.32 起 Vue AOT Modern 512×288 面板按型号 7/13 档）；数据包同一动作号按 `airport_search_size_large` 解释 30°/15° 档；客户端靠「白染色玻璃（兼容旧白混凝土）+ 1.3×」识别大灯；复制器按目标尺寸夹/量化俯仰。实机：大灯地面/吊装各 12 个 `block_display`，±90° 方向 `(0,±1,0)`、标签 `p90/m90`，地面/吊装同标签同世界角度，`search_set_dir_5` 与 `/trigger airport.ui 16` 通过，吊装回收/修复通过；旧灯保持黄灯罩/`ptilt_p15`；客户端 26.12.25 启动无 Mixin 报错、白玻璃灯罩锥形光束已绘制。26.35.0 本地构建里摆下的旧大灯仍是旧 5 件模型，需回收重放（26.35.0 未发布；旧/小灯不受影响）。证据 `docs/evidence/2026-12-24-searchlight-moving-head.md`。
- **大光束灯俯仰 13 档（D71，数据包 26.37.0 + 客户端 26.12.26，本地构建）**：大灯俯仰从 7 档扩为 **13 档 −90°..+90°（每 15°）**；旧/小仍 7 档 ±45°；旧动作号 `airport.ui 10..16` 对大灯保留旧 7 角度（动作 11→`m60`），新 13 档走 **17..29**；大灯姿态 16×13=208 套；26.12.32 起单灯面板为 Vue AOT，27.1.1 起为侧栏布局，27.1.3 起为深海军蓝底板 / 淡黄色强调，27.1.2 起俯仰为 `− / 居中角度 / +` 步进器（大灯/激光灯 13 档、旧/小 7 档）；复制器按目标尺寸 13/7 档。实机：新角度 -75/-15/+15/+75 标签/方向、旧动作兼容、12 展示/±90°/回收修复 PASS；客户端 26.12.26 面板 13 段点击 +75° 落 `airport_ptilt_p75`。数据包 26.37.0（154 文件 192118 字节，SHA-1 `a50fc7c1`）；客户端 26.12.26（98735 字节，SHA-1 `d9b39bca`）；证据 `docs/evidence/2026-12-24-searchlight-13step-pitch.md`。
- **单灯面板只对光束灯家族打开（D72，客户端 26.12.27，已随 v26.38.0 发布）**：交互箱尺寸匹配后还要求同格有 `SearchlightCone.extract` 可识别的光束灯灯罩，普通机场灯/PAPI 的 0.5×0.5 通用箱不再误弹光束灯面板；老灯 0.5×0.5/0.375×0.25 额外箱保留。实机普通灯右键 3 次无面板、旧/小/大右键分别开 7/7/13 段面板、模拟老灯额外 0.5×0.5 头箱仍可开。数据包 26.37.0 不变；客户端 jar `26.12.27+mc26.2`（99318 字节，SHA-1 `4e3c139e`）；证据 `docs/evidence/2026-12-24-panel-only-searchlight.md`。
- **大光束灯分层配色（D73，数据包 26.38.0，已发布 v26.38.0）**：大灯从 12 件黑壳改为 **17 件**——灰底座 + 浅灰顶缘 + 铁色提手，铁灰 U 型支架 + 灰色转轴盖，黑灯箱 + 浅灰后盖 + 灰前框 + 白玻璃灯罩 + 白衬板；顶部浅灰盖板按用户要求删除（灯箱顶面保持黑色）。灯罩/枢轴/交互箱/俯仰协议不变，客户端 26.12.27 不变。实机三盏地面灯共 51 个展示实体 + 3 个交互箱，斜前/正/侧/背截图确认分层；数据包 26.38.0（154 文件 210020 字节，SHA-1 `5cefe39e`）；证据 `docs/evidence/2026-12-24-large-lamp-layers.md`。
- **26 号激光灯（D80 外观定稿，数据包 26.46.0 + 客户端 26.12.30，已随 v26.46.0 发布）**：26.39.0 初版红激光 → 26.40.0 白色平行光/地面+吊装/大灯共用外观 → 26.41.0 独立扁灯箱/小石英灯孔 → 26.42.0 黑色单底板/矮细灯弓 → 26.43.0 灯弓灰色混凝土 → 26.44.0 灯弓厚度恢复、左右收窄 → 26.45.0 灯箱加长、灯孔内嵌、灯弓前后宽 4px。最终——纸名 `激光灯`，**独立 13 件移动头**（黑色单底板 0.75×0.0625×0.5；枢轴 0.38；灰色混凝土横梁（转轴盖黑色） 0.52×0.05×0.25、两臂 0.018×0.37×0.25 @ x=0.249/0.751、转轴盖 0.02×0.10×0.14；扁长黑灯箱 0.46×0.22×0.46 @ z=0.51；前脸 4 条挡板围出 0.14² 小孔；小石英灯孔 0.125×0.125×0.0625 @ z=0.29125，内嵌 0.02），地面 Facing 1 + 吊装 Facing 0，16 向×13 俯仰；转换 `convert_search_laser(_ceiling)` 打 `airport_kind_search_laser(_ceiling)` + `airport_search_size_large` + `airport_laser`；姿态独立 `search_apply_pose_laser_*`，大灯区域保持普通 17 件。**客户端**识别 quartz + 小灯孔 scale，`modelScale=1.3`，白色 1 像素无张角平行光束，单射线遮挡；当前单灯面板用固定平行光提示替代张角下拉；客户端 26.12.30 无需升级。**实机**：地面/吊装各 13 展示 + 0.65×0.325 箱；16/16 yaw；p90/dir_5；墙面不转换；潜行回收；白墙截断。数据包 26.46.0（158 文件 270196 字节，SHA-1 `228ccdf4`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。
- **25 号光束灯单灯面板（当前 27.1.8，已发布 `v27.1.8`；布局自 27.1.4 起；历史 D48/D71）**：右键光束灯/激光灯交互箱 → 弹 HiOre 2.0 Vue AOT 单灯面板（`SearchlightPanel.vue`，深海军蓝底板 + 淡黄色强调 SOFT 派生主题，512×288 侧栏 + 两卡「灯体控制 / 光束参数」，HD 字体）。电源/转向/俯仰走 `SearchlightModel` + `/trigger airport.ui`（旧/小 7 档、大灯/激光灯 13 档）；俯仰是 `− / 居中只读角度 / +` 步进器（`nudgePitch`/`pitchText`，Host 按型号夹取，10 tick 防抖、关闭 flush；角度值由 `pitch-value` Java slot 的 `OreLabel(TextAlign.CENTER)` 刷新）；张角+射程走 `airport.fov`→`airport.range`，亮度走 `airport.beamlight`；光束与亮度分别 10 tick 防抖，本机乐观写共享配置；激光灯用固定平行光提示替代张角下拉，三型号共用同一布局。打开期间每 10 tick 回读灯罩与共享总线，Vue 绑定从 Host getter 实时读取电源/张角/射程/亮度/俯仰；本地编辑与等待回声的通道有 dirty + 10 tick settle 宽限。固定页标题「灯具控制」+ 灯型副标题；只对三型号光束灯/激光灯打开（D72）；潜行右键仍是回收。`SearchlightPanelMixin` 负责右键拦截，`SearchlightUi` 负责交互箱/灯罩识别、标题和反射，`SearchlightCopyTool` 共用规则。契约 `client/docs/SEARCHLIGHT-PANEL.md`、`client/docs/HIORE-UI-CONTRACT.md`。
- **墙面灯点击箱（D38→D39，26.24.1 / 26.24.2）**：26.24.1 从整格 1.0×1.0 收紧成贴合箱；26.24.2 发现 **`interaction` 的 bbox 以位置为底面中心**（不是箱心），所以把 y 改成**箱底**、整箱下移半个箱高，并贴灯体收紧：13 = 0.5×0.395（长边减半，底 0.3025）、19 = 0.395×0.7075（0.14625）、20 = 0.395×0.395（0.3025）、21 = 0.395×0.7075（0.14625）、22 = 0.395×0.875（底 0.0625，不撑满一格高）、24 = 0.5×0.395（长边减半，底 0.3025）。普通机场灯 0.5×0.5 贴地本来就以 0 为底，不动；PAPI 不动。`check_transforms` 会校验「尺寸 / 位置=箱底 / 完整包住灯体」。
- **四显示自动闭塞不做（26.24.0 讨论结论）**：四显示=绿/绿黄/黄/红，绿黄是两个灯同亮；游戏里矿车不读灯，多一档预告没有收益，D37 记「不做」。
- **公路灯光一期收口**：13 机动车 / 19 行人 / 20 黄闪，共 **3 种**（D28）。铁路体系：21 区间 + 22 进站已落地，23 号蓝白调车不做。
- **资源包冻结（D32，26.22.0）**：从 26.22.0 起资源包停止更新；`build.py` 只出数据包、Release 只附数据包，资源包留作旧存档 26.8.0 前旧灯兼容。
- **客户端模组（D40，当前 27.1.8，已发布 `v27.1.8`；27.1.5 随 `v26.46.1` 发布）**：`client/` 是纯客户端 Fabric 26.2 / Java 25 子项目，mod id `mcoo_lights`，版本独立于数据包（`client/VERSION`）。核心功能不依赖 Fabric API；UI 用可选 HiOre 2.0（`suggests >=26.74.100`，HiOre class 69 → 屏幕类反射实例化），没装 HiOre 时启动、渲染、L 回退均已实测（旧 HiOre 启动硬失败）。当前能力：PAPI 每帧逐玩家着色、光束灯/激光灯客户端光束与遮挡、L 面板、单灯面板、模组中心卡片、灯光参数复制器、HiOre 2.0 Vue AOT + 深海军蓝 / 淡黄色 UI + 俯仰步进器 + 单灯面板实时刷新；模组 logo 为用户提供的 SVG（PCL/Fabric `icon` 与 HiOre 菜单纹理）。**PAPI 多人各自颜色仍待实测**。构建前置于 `client/libs`（HiOre 2.0 jar + Vue AOT 插件本地 Maven，Node.js 24+，均不进发布 jar）。许可 GPL-3.0-only；契约 `client/AGENTS.md`、`client/docs/HIORE-UI-CONTRACT.md`。
- **L 键全局面板（27.1.4 起；27.1.5 未改；历史 D55/D56/D59）**：原版 `KeyMapping` 默认 **L**（分类 `Mcoo Lights`，`OptionsMixin` 进按键列表，**不依赖 Fabric API**）；`KeyboardHandlerMixin` 在 `keyPress` HEAD 优先打开面板（与「进度」同键时面板优先；HiOre 不可用或打开失败则放行给原版）。界面为 `ClientRenderPanel.vue` 深海军蓝底板 / 淡黄色强调 SOFT 派生 512×288：侧栏「设置 → 渲染 / 关于 / 模组中心」，主区页头「完成」；渲染页两个开关（PAPI 灯头 / 光束灯·激光灯，关 = 未装模组效果）+ 光束精度六档（16/24/32/48/64/128，默认 32）；关于页含版本/GPL-3.0/HiOre 致谢。设置写 `config/mcoo_lights_render.txt`，只影响本机。契约 `client/docs/CLIENT-SETTINGS-PANEL.md`、`client/docs/HIORE-UI-CONTRACT.md`。
- **仓库**：`main` 当前 `deff5c6`（tag `v27.1.8` → `deff5c6`）；最新 Release **`v27.1.8`**（纯客户端 27.1.8，id `506513616`）；数据包最新 Release **`v26.46.1`**（数据包 26.46.1 + 可选客户端 27.1.5，id `506215767`）；上一纯客户端 Release **`v27.1.7`**；上一数据包 Release **`v26.46.0`**；已发布 tag **`v27.1.8`**、**`v27.1.7`**、**`v27.1.6`**、**`v26.46.1`**、**`v27.1.4`** 等均有 GitHub Release。发布页 https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v27.1.8 ；dist 只出数据包，SHA-1 见 `docs/DEPLOY.md`。
- **仓库公开 / 许可证现状（2027-01-01 核对）**：GitHub 仓库 `RSDPolarbear/Mcoo-Lights-Addition` 为 **public**、非 fork、未归档；客户端源码在 `client/`，`client/LICENSE` 为 GPLv3 全文，`fabric.mod.json` 声明 `"license": "GPL-3.0-only"`，所以客户端模组是开源授权。**仓库根目录没有 `LICENSE`**，GitHub API `private=false`、`license=null`、`/license` 返回 404，因此 GitHub 不会显示仓库级许可证标记；数据包根目录授权范围尚未单独声明。用户已问过开源状态，已如实说明；**是否让数据包也按 GPL-3.0-only、并在根目录补统一 `LICENSE` 仍待用户确认**，确认前不要替用户选择许可证，也不要改任何许可文件。
- **测试服**：目录 `E:\Minecraft\PCL\airport-test-server`；**当前未运行（25566/25575 未监听）**，需要时按 §5 启动服务器，再用 `E:\Harness\_test_lights\launch-ui.bat` 开隔离客户端（自动 quickPlay；`_launch\launch-lights-test.bat` 实际指向主实例，勿用于隔离测试）。数据包已同步到 **26.46.1**（158 文件；本轮 1500 区域 UI 测试灯/平台/forceload 已清理，`BeamTest` 回到出生点附近）；21 号 `(470/474/478/482, 100, 340)`、22 号 `(500/504/508/512, 100, 340)`、黄闪灯 `(440/444/448/452, 100, 340)`；用户自建城市（y≈-59）里 13/19/20/21/22/24 一排 `387–392, -59, 382`。**EMP 测试**：原来的 470–540 测试光束灯已被清场；玩家 `RSDPolarbear` 已加 `airport_cleaner` 标签；主客户端 mods 现为 **27.1.8**（2027-01-01 用户关闭游戏后由助手换装，旧 27.1.7 备份在 `mods\.mcoo-backups`；MFS 26.19.10、HiOre 26.88.115、Clair 6.0.11）；隔离光影测试 profile `E:\Harness\_test_lights_iris` 为 **27.1.8** + HiOre 26.88.115 + Iris 1.11.2 + Sodium 0.9.1 + Complementary + Clair 6.0.11（`enableShaders=true`）；隔离 `_test_lights` 为 27.1.5；测试客户端与测试服未运行。
- **下一步**：**`v27.1.8` 纯客户端已发布并推送（Release id `506513616`），并已换装 PCL 主实例（旧 27.1.7 已备份）。** 等用户从 PCL 启动 27.1.8 后确认闪黑消失（游戏已退出，安装时未自动启动）。后续可选：① `/trigger` 服务端日志噪声（§2 任务 2）；② 客户端模组多人验证；③ 总线值手动清空入口；④ 激光灯后续（墙面/多色等）待用户提需求；⑤ 根目录统一许可证（先确认数据包是否与客户端同为 GPL-3.0-only）。

## 1. 现在在哪

| 项 | 值 |
| :--- | :--- |
| 版本 / 分支 | `26.46.1` / `main`（数据包 **26.46.1 已发布 `v26.46.1`**；客户端 **27.1.8 已发布纯客户端 `v27.1.8`**） |
| 工作区 | 27.1.8 根因修复已推送（tag `v27.1.8` → `deff5c6`）；PCL 主实例已换装 27.1.8；安装证据与交接更新随后推送；之后状态以 `python tools/brief.py` 核对 |
| 产物 | `dist/Mcoo-Lights-addition-26.46.1-datapack.zip`（158 文件，270346 字节，只出数据包，SHA-1 `d0aaea60`；已发布 `v26.46.1`，资源包冻结在 26.22.0）；客户端 `client/build/libs/mcoo-lights-client-27.1.8+mc26.2.jar`（164524 字节，SHA-1 `56ff07078c7e780256eecb75b3009f30a0b76c47`，已发布 `v27.1.8`，Release id `506513616`，附件 id `983952044`；测试 profile `_test_lights_iris` 装 27.1.8，PCL 主实例已换装 27.1.8） |
| 灯具 | 1–26 号（23 空）；实体数：立式 4 / 扁平 3 / 端灯 5 / PAPI 12 / 机动车灯 5 / 警戒 6 / 翼排 4 / 障碍 4 / 坪灯 3 / 行人灯 4 / 黄闪灯 3 / A型区段信号机 4 / B型区段信号机 5 / 道口信号灯 4 / **光束灯：旧/小 5 展示、大 17 展示（+1 交互箱）** / **激光灯 13 展示（+1 交互箱，扁长灯箱/内嵌灯孔/4px 灯弓）**（改过张角/射程的光束灯另有 1 个 0 尺寸 `airport_search_bus`，改过亮度再 +1 个 `airport_search_bus_light`；激光灯无总线） |
| 已完成 | T1 全绿、公路灯一期、21/22 信号机、26.24.x 道口灯与点击箱收紧（已发布）；26.25.0 光束灯 v3 客户端锥形光束 + 自建无雾管线；**26.26.0**：俯仰 7 档、112 套姿态、HiOre 六行面板、射程/张角按灯配置、Iris 光影兼容；**26.27.0**：光束灯**吊装**（D54），已发布 `v26.27.0`；**客户端 26.12.11–22**：光柱遮挡（D52）、玻璃透光/染色（D53）、L 键面板（D55）、光束精度/射程上限（D56）、俯仰张角分段（D57）、选中条淡黄（D58）、HiOre 跨模组切换（D59）、张角/射程全服共享（D61）、面板去注释（D62）、亮度全服共享（D63）、改名光束灯（D64）、**灯光参数复制器（D65）**；**26.28.0–26.32.0（已发布 `v26.32.0`）**：红石灯联动（D60）、张角/射程/亮度全服共享（D61/D63）、改名光束灯（D64）、复制/粘贴工具（D65：`airport.dir` + `airport.power` 两条 trigger）；**26.33.0（已发布 `v26.33.0`）**：EMP 清理雪球（D67，管理员命名雪球落点 32 格清场，不返还）；**26.34.0（已发布 `v26.34.0`）**：9/10 号大灯罩加厚 0.5px（D68，灯罩厚度 0.5px→1px）；**26.35.0（已发布，随 v26.38.0）**：25 号光束灯三尺寸（D69，旧 1.0× / 小 0.5× / 大 1.3×；客户端 26.12.24）；**26.36.0（已发布，随 v26.38.0）**：大光束灯移动头（D70，黑壳白灯罩、俯仰 ±90° 每 30°；客户端 26.12.25）；**26.37.0（已发布，随 v26.38.0）**：大灯俯仰扩到 13 档每 15°（D71；客户端 26.12.26）；**客户端 26.12.27（已发布，随 v26.38.0）**：单灯面板只对光束灯家族打开（D72）；**26.38.0（已发布，随 v26.38.0）**：大光束灯 17 件分层配色（D73，灰底座/铁灰灯弓/黑灯箱，顶部无盖板）；**26.46.0 + 客户端 26.12.30（已发布 `v26.46.0`）**：26 号激光灯转轴盖改黑色（D80）；**客户端 26.12.31（已发布 `v26.12.31`，已装入 PCL）**：issue #1 光束灯面板/复制器规则重构 |
| 本轮新增 | 客户端 27.1.8 已发布纯客户端 `v27.1.8`（Release id `506513616`）：真正根因为 `setScreenAndShow` 强制 `renderFrame(false)` 跳过世界提取（Alioth MFS #1315 / Clair #1266 / HiOre #1336）；新增 `ScreenSwitch.show` 改走 `Gui.setScreen`，替换 4 处调用并撤销 27.1.6/27.1.7 模糊屏蔽；隔离开关光影四组 4169 帧 0 暗帧，恢复模糊背景；证据 `docs/evidence/2027-01-01-ui-black-frame-setscreen.md`、`docs/evidence/2027-01-01-release-27.1.8.md`。数据包 26.46.1 与 `v26.46.1` 发布未动 |
| 未做 | PCL 主实例已换装 27.1.8（旧 27.1.7 备份在 `mods\.mcoo-backups`），待用户启动确认闪黑消失；`/trigger` 服务端日志噪声（聊天提示仍按原版显示给本人 + OP）、夜间/雨天自动亮灯（deferred）、四显示自动闭塞（D37 不做）、客户端模组多人验证、总线值手动清空入口、根目录统一许可证与数据包授权范围（待用户确认） |

## 2. 下一步（优先级）

### 本轮完成（2027-01-01）：闪黑帧真正根因 —— `setScreenAndShow` 强制帧（客户端 27.1.8，已发布 `v27.1.8`）

- 用户报告 27.1.7 仍闪。主实例确认 `mcoo_lights 27.1.7+mc26.2`、MFS 26.19.10、HiOre 26.88.115、Clair 6.0.11、Iris 1.11.2；主日志 21:26:26–21:30:18 连续 **43 次** 打开 `ClientRenderPanelScreen`。
- Alioth 检索到 MFS `#1315`、Clair `#1266`、HiOre `#1336`：26.2 的 `Minecraft.setScreenAndShow(screen)` 在 `Gui.setScreen` 后立即 `renderFrame(false)`；该帧跳过世界提取，透明/半透明面板闪一帧黑背景，**开关光影都能发生**，不是 Iris 模糊 bug。本机 `javap` 复核了 `setScreenAndShow` 与 `renderFrame(false)` 字节码。
- 修复：新增 `client/src/main/java/dev/mcoo/lights/ui/ScreenSwitch.java`，`ScreenSwitch.show(minecraft, screen)` 只调 `minecraft.gui.setScreen(screen)`；替换 `ClientRenderPanelUi.open()`、`SearchlightUi.open()` 及两个屏幕关闭回调默认值共 4 处。自有 Java 代码不再有真实 `setScreenAndShow` 调用。
- 撤销：删除 `GameRendererBlurMixin.java` 与 mixin 注册；删除两个面板的 `blurBackground()` 重写；恢复 HiOre 默认菜单模糊背景。27.1.6/27.1.7 的 Release 与证据保留为历史并标注更正。
- 验证：Gradle `BUILD SUCCESSFUL`、`hioreValidateVue` 通过；隔离 `_test_lights_iris`（HiOre 26.88.115 + Iris 1.11.2 + Sodium 0.9.1 + ComplementaryReimagined_r5.10 + Clair 6.0.11）+ 测试服 26.46.1，光影开/关各做 L 面板/模组中心与单灯面板（Escape 与「完成」）循环：run12 1142 帧、run13 829 帧、run14 1195 帧、run15 1003 帧，**4169 帧 0 暗帧**；截图确认 L/单灯面板背景模糊恢复。测试客户端与测试服已停止，profile `enableShaders=true` 已恢复。
- 产物：`client/build/libs/mcoo-lights-client-27.1.8+mc26.2.jar`（164524 字节，SHA-1 `56ff07078c7e780256eecb75b3009f30a0b76c47`，SHA-256 `0998797b81dbf2fb4054630bb3e5455a601b4f6e0d44b06508226fde696a18f9`）；**已发布纯客户端 Release `v27.1.8`**（id `506513616`，附件 id `983952044`，下载复算一致）；数据包 26.46.1 / dist `d0aaea60` 未改；证据 `docs/evidence/2027-01-01-ui-black-frame-setscreen.md`、`docs/evidence/2027-01-01-release-27.1.8.md`。

- 安装：2027-01-01 用户“我退游戏了，帮我换上吧”后核对 Java 进程为空；将主实例 `mods\[墨客小筑]mcoo-lights-client-27.1.7+mc26.2.jar` 原样移入 `mods\.mcoo-backups\`（165160 字节，SHA-1 `64a2edd3…`），复制 27.1.8 为 `[墨客小筑]mcoo-lights-client-27.1.8+mc26.2.jar`（164524 字节，SHA-1 `56ff0707…`，SHA-256 `0998797b…`）；`mods` 根目录只有 1 只本模组客户端 jar；未改其它模组/配置/存档，未自动启动。证据 `docs/evidence/2027-01-01-pcl-install-27.1.8.md`。

### 上一轮（2027-01-01）：Iris 光影下模组界面黑帧兜底（客户端 27.1.7，已发布 `v27.1.7`；后由 27.1.8 更正）

- 27.1.6 只处理了本模组 L 面板与单灯面板；主客户端换装 27.1.6（同时 HiOre 升级 26.88.115）后仍报黑帧，日志显示用户还打开了 `HiOreModHubScreen`、`IrisAddonPanelScreen`、`HiOreSimpleScreen` 等其它模组界面。
- 根因扩展：HiOre 26.88.115 的 `HiOreModHubScreen.extractBackground` 直接调用 `blurBeforeThisStratum`；其它 HiOreScreen 子类经 `HiOreHost.extractBlur` → `SceneCompositor` → `GameRenderer.processBlurEffect`；Clair de Mcoo 的 `IrisAddonPanelScreen` 也直接调用模糊。27.1.6 只修了两个面板，其它模组界面仍会触发 Iris 下偶发黑帧的模糊 pass。
- 修复：新增 `GameRendererBlurMixin`，在 Iris 正在使用 shaderpack 且当前 Screen 类名不以 `net.minecraft.` 开头时取消 `GameRenderer.processBlurEffect()`；原版界面/没开光影不变。版本升至 **27.1.7**，数据包未动。
- 验证：Gradle 构建通过；启动日志 `Mixing GameRendererBlurMixin ... into net.minecraft.client.renderer.GameRenderer`；隔离 profile 加入 HiOre 26.88.115 + Clair de Mcoo 6.0.11，L 面板/模组中心/Clair 面板背景均为清晰画面（27.1.6 对照的模组中心背景模糊）；L 面板↔模组中心 8 轮抓帧 876 帧 0 暗帧。完整主客户端仍需换上 27.1.7 确认。证据 `docs/evidence/2027-01-01-mod-ui-black-frame-global.md`。
- 产物：`client/build/libs/mcoo-lights-client-27.1.7+mc26.2.jar`（165160 字节，SHA-1 `64a2edd3729742ebcc02ae5a49a892b452167fcb`，SHA-256 `6af4c007e8b42d305f16e0520032a0a2295f6bbd2285e76232f595d217cb4831`）；**已发布纯客户端 Release `v27.1.7`**（id `506467888`，附件 id `983716864`，下载复算一致）；数据包 26.46.1 / dist `d0aaea60` 未改；证据 `docs/evidence/2027-01-01-release-27.1.7.md`。

### 更早（2027-01-01）：Iris 光影下打开模组 UI 闪黑帧（客户端 27.1.6，已发布 `v27.1.6`；后由 27.1.8 更正）

- 现象：主客户端光影开启期间反复打开 `SearchlightPanelScreen`；抓帧复现单帧面板外背景纯黑、面板内容正常（面板中心亮度 35.34 不变）。
- 根因：HiOre `HiOreScreen.extractBackground` 每帧无条件请求 `blurBeforeThisStratum()`；Iris shaderpack 下 26.2 的原版 GUI 模糊 pass 偶发把模糊后的背景输出为黑色一帧。
- 修复：`ClientRenderPanelScreen` / `SearchlightPanelScreen` 重写 `blurBackground()` 返回 `!IrisCompat.shadersActive()`；没开光影仍保留原模糊；未改面板内容、协议、光束渲染与数据包。
- 验证：隔离 `_test_lights_iris`（Iris 1.11.2 + Sodium 0.9.1 + ComplementaryReimagined_r5.10 + HiOre 26.74.106）+ 测试服 26.46.1；原始 27.1.5 13 次打开 2 次暗帧（run6 985 帧、run2 385 帧）；修复构建 10 次打开 0 暗帧（最终 27.1.6 run7 554 帧、先行同源码 run4 877 帧）。Gradle 构建通过、`hioreValidateVue` 通过、启动日志 `Mcoo Lights Client 已加载`；测试客户端与测试服已停止。证据 `docs/evidence/2027-01-01-ui-black-frame-iris.md`。
- 产物：`client/build/libs/mcoo-lights-client-27.1.6+mc26.2.jar`（164074 字节，SHA-1 `984b9ea56b54d8ff72439d580e85452f24aee042`，SHA-256 `d7b3a0a0f9ff34f2b5439d4ef92cefcf62b85cacd07b5bde2e696758e59ea51c`）；**已发布纯客户端 Release `v27.1.6`**（id `506332085`，附件 id `982997163`，下载复算一致）；数据包 26.46.1 / dist `d0aaea60` 未改；主 PCL 仍 27.1.5；发布证据 `docs/evidence/2027-01-01-release-27.1.6.md`。

### 本轮完成（2027-01-01）：发布 `v26.46.1`（数据包 26.46.1 修复 + 客户端 27.1.5 实时刷新）

- 根因：`search_toggle_at` 两条独立 `execute`；关灯时第一条 `search_power_on_at` 去掉 off 标签后，
  第二条 `unless airport_search_off` 又匹配并调用 `search_power_off_at`。
- 修复：用临时 tag `airport_search_toggle_was_off` 锁存切换前是否关灯，再互斥调用电源函数，
  末尾清理临时 tag；红石锁定由 `search_power_on/off_at` 继续负责。
- 验证：`python tools/build.py` 五道校验通过（158 文件，270346 字节，SHA-1
  `d0aaea6059cc700a437de520ff160b8048d2df9d`）；测试服 RCON 验证大/小/激光灯开→关→开，
  红石灯亮锁定、`return 0` 早退路径与临时 tag 清理；隔离客户端 27.1.5 实机面板关灯后再点电源，
  等待 2.3 秒仍为开、服务端无 off 标签；测试场与进程清理。证据
  `docs/evidence/2027-01-01-searchlight-toggle-fix.md`。
- **发布**：`v26.46.1`（annotated tag → `1f2ddd6`）已推送到 GitHub；Release id `506215767`
  （非 draft / prerelease，`/releases/latest` 指向本页），附件：
  - 数据包 `Mcoo-Lights-addition-26.46.1-datapack.zip`（270346 字节，SHA-1 `d0aaea60` /
    SHA-256 `74cf24d7…`）
  - 客户端 `mcoo-lights-client-27.1.5+mc26.2.jar`（163891 字节，SHA-1 `3569ec4d` /
    SHA-256 `ea28920a…`）
  - 两个附件下载后复算哈希全部一致；证据 `docs/evidence/2027-01-01-release-26.46.1.md`。
  - 客户端 27.1.5 已按用户指示装入主 PCL（见 `docs/evidence/2027-01-01-pcl-install-27.1.5.md`）。

### 同日稍早（2027-01-01）：单灯面板实时刷新（客户端 27.1.5，已随 `v26.46.1` 发布）

- 面板打开期间每 10 tick（约 0.5 秒）回读同格灯罩亮度/俯仰和两条共享总线；Vue 的电源、张角、
  射程、亮度、俯仰文本从 Host getter 实时读取，`page.sync()` 自动更新标签、滑条、下拉与开关。
- 本地 `setPower` / `nudgePitch` / 光束 / 亮度分别记录 dirty；防抖 flush 后再设 10 tick settle
  宽限，编辑中或等服务器回声时不回读对应通道，避免旧共享值把拖动中的滑条抢回。
- Host 接口由 `setPitch` / `stepPitch` / `pitchLabel` / `rangeLabel` / `brightnessLabel` 收拢为
  `nudgePitch` / `pitchText` / `powerState` / `coneState` / `rangeValue` / `rangeText` /
  `brightnessValue` / `brightnessText`；`OreToggle` 的外部状态用公开 `setOn` 回填。
- 验证：Gradle + `hioreValidateVue OK (2 files)`；隔离 `_test_lights` + 测试服实机（当时数据包 26.46.0）：
  外部改共享值 60°/180 格/65% 后面板自动更新；外部关灯、+90° 俯仰回显；本地拖动射程到 69 格、
  俯仰 +15°（仅一条 `airport.ui=24`）、亮度 118% 后总线分别为 `mcoo_beam 69 60` /
  `mcoo_beam_light 118`；关开面板与从模组中心返回后仍完整；同一最终 jar 还打开并刷新了小光束灯
  （默认 +15°、7 档，`30°/142 格/85%`）与激光灯（无张角提示，`142 格/85%`）。
- **既有数据包问题（已由 26.46.1 修复）**：26.46.0 的 `search_toggle_at` 两条独立 `execute` 顺序执行，关灯状态
  调 `search_power_on_at` 去掉 off 标签后，第二条又匹配并执行 `search_power_off_at`，导致「电源」
  关→开又回到关；面板宽限期后按实际状态真实回落。后续数据包 26.46.1 用临时 tag 锁存修复（见本轮完成）。
- 产物 `mcoo-lights-client-27.1.5+mc26.2.jar`（163891 字节，SHA-1
  `3569ec4d458d4ee3a16f6d2a3f32b0a60d4c3ec2`），已随 `v26.46.1` 发布，并已按用户指示装入主 PCL；
  该轮隔离测试时数据包为 26.46.0，随后 26.46.1 修复关→开。证据 `docs/evidence/2027-01-01-panel-live-refresh.md`。

### 上一轮（2027-01-01）：UI 阶段收尾，客户端 27.1.4 已发布 `v27.1.4`

- 用户提供 `C:\Users\Lenovo\Downloads\05 Mcoo Lights Client.svg`：模组 logo 换成它，HiOre 菜单前三条杠也换成它。
- 保留原始 SVG 到 `assets/mcoo_lights/icon.svg`；Edge headless 渲染为 1024 PNG 后用 Pillow LANCZOS
  生成 128×128 RGBA `assets/mcoo_lights/icon.png`，同一 PNG 复制到
  `assets/mcoo_lights/textures/gui/icon.png`。
- `fabric.mod.json` 增加 `"icon": "assets/mcoo_lights/icon.png"`（PCL / Fabric 模组 logo）；
  `HiOreModSwitcher` 的 `HiOreScreenRegistry.Entry` 改 `icon=null`、`textureIconId=mcoo_lights:textures/gui/icon.png`，
  取代 `OreIcons.MENU` 三条杠。
- 验证：Gradle 构建通过；隔离 profile 临时加载 MFS 依赖，打开隔离客户端 MFS 面板 →「切换模组」→
  HiOre 抽屉实机看到 `Mcoo Lights` 行显示新 logo、MFS 条目不受影响；临时依赖/配置清理；测试服停止。
  证据 `docs/evidence/2027-01-01-lights-logo.md`。
- 产物 `mcoo-lights-client-27.1.4+mc26.2.jar`（163131 字节，SHA-1 `7aab215cd06f081837b944a1edc3e796b4ed6dcd`），
  已替换 PCL 主实例与隔离 `_test_lights` 的旧 jar；数据包 26.46.0 未动。
- **阶段发布**：纯客户端 Release `v27.1.4`（见 DEPLOY / `docs/evidence/2027-01-01-release-27.1.4.md`）；
  汇总 27.1.1 侧栏/HD 字体、27.1.2 俯仰步进防抖、27.1.3 淡黄主题/数值居中、27.1.4 新 logo/菜单图标。
  数据包 `v26.46.0` 保持为最新数据包 Release，未重传。

### 前一轮（2027-01-01）：淡黄色主题 + 俯仰数值居中（客户端 27.1.3，本地构建）

- 用户要求：数字参数在 `−` / `+` 中间居中；整体 UI 主题色改淡黄色，底板颜色不变。
- `LightsPanelTheme` 仅替换强调色/选中态：`ACCENT_*` 淡黄 `#FFE08A`、`SECONDARY_*` 暖暗金 `#3B321B`，
  焦点/滑条/开关/主按钮同步淡黄；`SURFACE_BASE`、`SURFACE_CARD`、`SURFACE_RAISED_*` 深海军蓝底色未改。
- 单灯俯仰数值改为 Java slot `pitch-value` 的居中 `OreLabel`（`TextAlign.CENTER`、宽 60 设计像素），
  `setPitch` 调用 `setText` 刷新；`OreButton.setText` 不标脏导致旧值停留的临时方案已撤回。
- 验证：Gradle + `hioreValidateVue OK (2 files)`；实机 L 渲染页淡黄主题、单灯 `+30°` 居中，
  点击 `+` 立即更新 `+45°` 并 10 tick 防抖发 `airport.ui=26`、服务端 `airport_ptilt_p45`；测试场清理。
  证据 `docs/evidence/2027-01-01-yellow-theme-centered-pitch.md`。
- 产物 `mcoo-lights-client-27.1.3+mc26.2.jar`（142659 字节，SHA-1 `9ebfe53c021c413c30cb3ff5391c89e8964f8ba5`），
  已替换 PCL 主实例与隔离 `_test_lights` 的旧 jar；数据包 26.46.0 未动。

### 更前一轮（2027-01-01）：俯仰步进器 + 防抖（客户端 27.1.2，本地构建）

- 用户反馈“俯仰角度显示不全”：HiOre 13 档 dropdown 弹层高 236 设计像素且无滚动，被固定 512×288 画布
  裁掉 `+75°/+90°`；单灯页改为 `− / 当前角度 / +` 步进器，当前值始终完整显示。
- Host 新增 `stepPitch(index,direction)` / `pitchLabel(index)`，按 `SearchlightModel` 的真实档位夹取
  （旧/小 7 档、大灯/激光灯 13 档）；`setPitch` 同档位忽略。
- 俯仰命令加入 10 tick 防抖，连续点击只发最终角度；关闭面板 `flush()` 立即补发，避免刷 `/trigger`。
- 验证：Gradle + `hioreValidateVue OK (2 files)`；隔离 profile + 测试服大灯快速点击到 `-90°`/`+90°`
  各只发 `airport.ui=17`/`29` 并落 `airport_ptilt_m90`/`p90`；小灯到 `+45°` 只发 `16`；
  关闭 flush 发 `28`；未被刷命令踢出。证据 `docs/evidence/2027-01-01-pitch-stepper.md`。
- 产物 `mcoo-lights-client-27.1.2+mc26.2.jar`（141662 字节，SHA-1 `721ad039e40bffe243f1fe935a038e0ee7d4e96d`），
  已替换 PCL 主实例与隔离 `_test_lights` 的旧 jar；数据包 26.46.0 未动。

### 再前一轮（2027-01-01）：UI 视觉重塑（客户端 27.1.1，本地构建）

- 参照 Mcoo Flight Simulator 设置页，新增 `LightsPanelTheme`（SOFT 派生深海军蓝 / 信号绿），两个面板改为
  侧栏 + 主区卡片，启用 HarmonyOS Sans（HD）并在关闭/移除时恢复。
- L 面板：侧栏「渲染 / 关于 / 模组中心」，主区标题 + 绿色「完成」；两卡与默认设置不变。
- 单灯面板：固定页标题「灯具控制」+ 灯型副标题，两卡（灯体控制 / 光束参数）与全部协议不变；
  激光灯仍无张角下拉并显示固定平行光提示。
- 修复 HiOre AOT 重挂载条件组丢失：L 用 `Host.setTab` 记忆页签并重切，单灯用侧栏按钮切换内部条件；
  从模组中心返回后内容完整、L 当前页签不丢。
- 验证：Gradle + `hioreValidateVue OK (2 files)`；隔离客户端 + 测试服实机完成 L 开关/精度持久化、
  大/小/激光面板、射程 142 格总线 `mcoo_beam 142 45`、右转 `airport.ui=2` 与 `airport_dir_1`；
  测试场已清理。证据 `docs/evidence/2027-01-01-lights-ui-redesign.md`。
- 产物 `mcoo-lights-client-27.1.1+mc26.2.jar`（140676 字节，SHA-1 `f672027b76a1ee26aaebec8062912ca45105d524`）；
  数据包 26.46.0 未动。

### 上一轮（2026-12-30）：HiOre 2.0 Vue AOT UI（客户端 26.12.32，D81，后随 27.1.4 发布）

- 新增 `client/src/main/vue/ClientRenderPanel.vue` / `SearchlightPanel.vue`，经 HiOre 2.0
  `dev.hiore.vue` AOT 生成 Java 场景；`ClientRenderPanelScreen` / `SearchlightPanelScreen`
  改为 `extends HiOreScreen`，用 Modern 512×288、`FitPolicy.NONE`；删除旧 `PanelIcons` /
  `PanelTheme` 与低层 widget 面板。
- 模组中心：`fabric.mod.json` 中文两行简介；`HiOreModCatalog.registerLauncher` 注册卡片，
  `HiOreScreenRegistry` 旧入口保留；`suggests.hiore >= 26.74.100`。无 HiOre 时启动、渲染、
  L 回退已验证（旧版仍启动硬失败）。
- 实机：L 渲染/关于页、设置写盘、模组中心卡片两行简介与点击打开、大/小/激光单灯面板、
  射程/亮度/旋转触发 `mcoo_beam` / `mcoo_beam_light` / `airport_dir_*`、无 HiOre 的 L 键
  放行给原版进度。构建 `hioreValidateVue OK (2 files)` + Gradle 通过。
- 产物 130275 字节，SHA-1 `3851df2d1a690fa1cc957e98c72f9c337a5aefae`；jar 内无 HiOre/.vue/.cjs；
  已装 PCL 主实例。证据 `docs/evidence/2026-12-30-hiore2-vue-ui.md`，
  UI 契约 `client/docs/HIORE-UI-CONTRACT.md`。数据包保持 26.46.0；客户端 26.12.32 随后已随 `v27.1.4` 发布。

### 上一轮（2026-12-25）：发布客户端 v26.12.31 + PCL 换装

- 纯客户端 Release **`v26.12.31`**（id `496454723`，非 draft）：仅附件
  `mcoo-lights-client-26.12.31+mc26.2.jar`（106052 字节，SHA-1 `12150e6c`）；数据包保持 **26.46.0**，
  没有重新上传数据包。下载附件复算 SHA-1/SHA-256 与本地一致。
- `main` 与 tag `v26.12.31` 已推送；Release 页：
  https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.12.31
- PCL 主实例 `26.2-Fabric 0.19.3\mods` 已删除 26.12.30、放入 26.12.31；安装文件哈希与 Release 一致。
- 完整发布记录：`docs/evidence/2026-12-25-release-26.12.31.md`。

### 上一轮（2026-12-24）：客户端规则重构（客户端 26.12.31，issue #1）

- 新增 `SearchlightModel`（4 个型号 + 7/13 档 `角度→动作号` 表 + 张角能力）与 `SearchlightCommands`
  （`tilt` / 固定先 fov 后 range 的 `beam` / `brightness`），面板按钮/读回、复制器量化/夹取与 trigger 文本共用。
- 删除面板和复制器各自维护的俯仰数组、基址、中点、档数和换算函数；数据包 26.46.0、动作号、
  协议、存档、布局、发送策略与渲染不变。
- 验证：Gradle 构建通过；独立 Java 规则自检 108 项 + 数据包动作表对照 PASS；隔离 profile 启动
  出现 `Mcoo Lights Client 已加载`；客户端 26.12.31（106052 字节，SHA-1 `12150e6c`）。
- 未重跑完整鼠标面板点击/复制粘贴；重构验证时测试服停止，主客户端 jar 仍为 26.12.30（发布时已换装）。
  证据 `docs/evidence/2026-12-24-searchlight-rule-refactor.md`。

### 更早一轮（2026-12-24）：26 号激光灯转轴盖改黑色（数据包 26.46.0 + 客户端 26.12.30，D80，已随 v26.46.0 发布）

简单替换：`axle_l/axle_r` 方块由 `gray_concrete` 改成 `black_concrete`；其余 13 件、几何、标签、客户端都不变。
- 只做离线校验：`gen_searchlight.py --check`、`build.py` 通过；按用户要求没有重跑完整实机测试。
- 产物：数据包 26.46.0（158 文件 270196 字节，SHA-1 `228ccdf4`）；客户端 26.12.30（101483 字节，SHA-1 `2c67ceb0`）；证据 `docs/evidence/2026-12-24-laser-lamp.md`。

### 上一轮（2026-12-24）：大光束灯分层配色（数据包 26.38.0，D73，已发布 `v26.38.0`）

大灯 `MOVING_PIECES` 12 → **17 件**：灰底座 `gray_concrete` + 浅灰顶缘 + 铁色提手；铁灰 U 型支架 + 灰色转轴盖；
黑灯箱 `black_concrete` + 浅灰后盖 + 灰前框 + 白玻璃灯罩 + 白衬板 `white_concrete`。灯箱**顶部**的浅灰盖板按用户
要求删除，顶面保持黑色；灯罩/枢轴/交互箱/13 档俯仰均不变，客户端 26.12.27 不变。实机三盏地面灯共
51 个 `block_display` + 3 个交互箱，斜前/正/侧/背截图确认分层；数据包 26.38.0（154 文件 210020 字节，
SHA-1 `5cefe39e`）。证据 `docs/evidence/2026-12-24-large-lamp-layers.md`。

### 前一轮（2026-12-24）：单灯面板只对光束灯家族打开（客户端 26.12.27，D72）

客户端 `SearchlightUi.isSearchlightBox` 原先接受老灯灯头箱的 0.5×0.5，与普通灯/PAPI 通用交互箱同尺寸，
导致普通灯右键也弹光束灯面板。现在尺寸匹配后还要求**同格有 `SearchlightCone.extract` 可识别的光束灯灯罩**；
老灯 0.5×0.5/0.375×0.25 额外箱保留（同格有灯罩即可开）。实机：普通灯 0.5×0.5 箱右键 3 次无面板；旧/小/大
右键分别开 7/7/13 段面板；老灯额外 0.5×0.5 头箱仍可开。数据包 26.37.0 不变；客户端 26.12.27
（99318 字节，SHA-1 `4e3c139e`，已随 v26.38.0 发布）。证据 `docs/evidence/2026-12-24-panel-only-searchlight.md`。

### 更早一轮（2026-12-24）：大光束灯俯仰 13 档（数据包 26.37.0 + 客户端 26.12.26，D71）

大灯 `LARGE_PITCHES` 从 7 档扩为 **13 档 −90°..+90°（每 15°）**：旧/小仍 7 档；旧动作号 `airport.ui 10..16` 在大灯上仍映射旧 7 角度（动作 11→`m60`，兼容旧客户端），新 13 档走新动作号 `17..29`。生成 13 个 `search_set_tilt_large_*`，大灯姿态 16×13=208 套。面板大灯 13 段（480×180，旧/小 320×180），面板点 +75° 实机落 `airport_ptilt_p75`；复制器按目标尺寸发 13/7 档。数据包 26.37.0（154 文件 192118 字节，SHA-1 `a50fc7c1`，本地构建）；客户端 26.12.26（98735 字节，SHA-1 `d9b39bca`，本地构建）。证据 `docs/evidence/2026-12-24-searchlight-13step-pitch.md`。

### 再早一轮（2026-12-24）：大光束灯移动头（数据包 26.36.0 + 客户端 26.12.25，D70）

大光束灯（1.3×，纸名 `大光束灯`）从旧 5 件模型的 1.3× 缩放改为 **12 件移动头模型**：黑色外壳
`black_concrete` + 内嵌白染色玻璃灯罩 `white_stained_glass` + 黑色前框四条；底座/提手（mount）、
窄 U 型支架横梁/两臂（pan）、灯箱/前框/灯罩（head）；枢轴 `(0.5, 0.57, 0.5)`；俯仰 **−90°..+90° 7 档（每 30°）**，默认持平；
旧/小灯仍是 5 件旧模型、±45° 每 15°。面板仍 7 个分段按钮，动作号 10..16 不变，数据包按
`airport_search_size_large` 解释成 30°/15° 档；客户端用「白染色玻璃（兼容旧白混凝土）+ 1.3×」识别大灯，面板文案按底座箱
尺寸切换，复制器按目标尺寸夹/量化俯仰。数据包 26.36.0（141 文件 163852 字节，SHA-1 `8d3f6b5e`，本地构建）；
客户端 26.12.25（98262 字节，SHA-1 `3e1b4aef`，本地构建）。实机：大灯地面/吊装各 12 展示实体，
±90° 方向 `(0,±1,0)`、标签 `p90/m90`，地面/吊装同标签同世界角度，`search_set_dir_5` 与
`/trigger airport.ui 16` 通过，吊装回收/修复通过，旧灯保持黄灯罩/`ptilt_p15`；客户端 26.12.25 启动
无 Mixin 报错、白灯罩锥形光束已绘制。证据 `docs/evidence/2026-12-24-searchlight-moving-head.md`。

### 上一轮完成（2026-12-24）：25 号光束灯三尺寸（数据包 26.35.0 + 客户端 26.12.24，D69）

25 号光束灯家族现在有三个纸名：旧 `光束灯`（1.0×）、`小光束灯`（0.5×）、`大光束灯`（1.3×）；三者同模型，整体按 k 缩放 5 件模型和底座箱（0.5k×0.25k），支持地面/吊装、16 向 × 7 俯仰及原有全部功能。客户端按灯罩 scale 识别三档，锥面顶点后缩量 `0.5×模型缩放`，单灯面板标题/交互箱识别覆盖三尺寸。数据包 26.35.0（141 文件 149763 字节，SHA-1 `e050ab41`，本地构建）；客户端 26.12.24（97532 字节，SHA-1 `07fcdde7`，本地构建）；大灯 1.3× 在 ±45° 极端俯仰约 1.016 格（用户确认接受）。证据 `docs/evidence/2026-12-24-searchlight-size-variants.md`。

### 上一轮完成（2026-12-22）：9/10 号大灯罩加厚 0.5px（数据包 26.34.0，D68）

侧边短排灯（9）和进近中线灯（10）灯罩底面保持 y=0.03125 不动，高度 0.03125→0.0625、件心 y 0.046875→0.0625，顶面 y=0.0625→0.09375；只改 `airport_light_red_side` / `airport_light_white_approach` 的 `scale.y`，底板、水平尺寸与其余 5 种扁平灯不变。实机（测试服 26.34.0）：4 号保持 0.5px、9/10 变 1px、底板仍 0.03125。数据包 26.34.0（133 文件 107871 字节，SHA-1 `fe2bd23b`，已发布 `v26.34.0`）；客户端 26.12.22 不变。已有旧灯需潜行+右键回收后重放。证据 `docs/evidence/2026-12-22-flat-big-lens-thickness.md`。

### 上一轮完成（2026-12-21）：EMP 清理雪球（数据包 26.33.0，D67）

铁砧把雪球改名 **`EMP`**，带 `airport_cleaner` 标签的管理员玩家投出；雪球碎掉的落点 **32 格**内所有本模组灯光实体直接删除（`airport_lamp` / 旧版 `airport_signal_v1` / 老光束灯点击箱 / 两条共享总线），**不返还纸/展示框**。实现：`tick` 调 `emp_tick`，雪球挂隐藏 `marker` 乘客，碎后 marker 留落点、附近无雪球即跑 `emp_clean`；权限用 `execute on origin` 查投掷者标签（雪球是 Projectile/TraceableEntity，`on owner` 对雪球无效）。客户端无改动。实机：470–508 的 7 盏测试光束灯 + 504 总线被清、40 格外 540 的灯保留、无标签/错名不触发、控制实体保留。证据 `docs/evidence/2026-12-21-emp-snowball.md`。

### 任务 0（已完成，2026-12-11）：客户端「灯光参数复制器」

**已完成（数据包 26.32.0 + 客户端 26.12.22，D65）**：紫水晶碎片铁砧改名「灯光参数复制器」；**潜行 + 左键 = 复制**整灯参数，
**普通左键 = 覆盖粘贴**。复制范围 = 张角 / 射程 / 亮度 / 绝对朝向 / 俯仰 / 开关（六字段）；粘贴覆盖全部但只发与目标不同的
trigger（同值 0 条）；剪贴板只存内存。客户端 `MultiPlayerGameMode.attack` HEAD mixin 识别「工具 + 命中灯」并取消攻击包；
数据包新增 `airport.dir`（1..16 绝对朝向）+ `airport.power`（1 开 / 2 关）两条 trigger，俯仰复用 `airport.ui 10..16`，
张角/射程仍先 fov 后 range；`search_toggle_at` 改为复用 `search_power_on/off_at`。实机：A 灯 60°/180/40%/135°/−30°/关
→ 地面 B/C + 吊装灯全部一致（6 条 trigger）、同值 0 条、只差电源 1 条、空剪贴板/无工具/按住左键只一次均通过。
证据 `docs/evidence/2026-12-11-searchlight-copy-paste.md`，契约 `client/docs/SEARCHLIGHT-COPY.md`。
已知：红石锁定状态客户端读不到，粘贴不碰；目标被红石强锁时服务端拒绝电源改动，客户端仍显示“已粘贴”。

### 任务 1（已完成，客户端 27.1.5 本地构建）：面板实时刷新

面板打开期间每 10 tick 回读共享值与灯罩状态已实现；Vue 显示值改从 Host getter 读取，本地编辑用 dirty + flush 后 10 tick settle 宽限保护。验证与证据见 §2 本轮完成和 `docs/evidence/2027-01-01-panel-live-refresh.md`。

### 任务 2（可选）：`/trigger` 日志噪声

每次按面板都会在服务器日志留 `[RSDPolarbear: Triggered [airport.ui] (set value to N)]`（原版行为）。**26.29.0 起张角/射程一次改动会发两条**（`airport.fov` + `airport.range`，面板已防抖 10 tick）。可考虑合并/去抖，但 `send_command_feedback` 会连聊天提示一起关，目前保持开着。

### 已完成（2026-12-11，本轮）

- **25 号改名「光束灯」（数据包 26.31.0 + 客户端 26.12.21，D64）**：只改外部可见名（纸名匹配 + 回收返还 + UI 文案），内部 `search`/`SEARCHLIGHT-*` 不动；**旧纸名「探照灯」不再兼容**。实机：旧名纸框保持原样、新名 6 件、回收返还 `光束灯`、L 面板显示「光束灯」。证据 `docs/evidence/2026-12-11-searchlight-rename.md`。
- **光束亮度全服共享（数据包 26.30.0 + 客户端 26.12.20，D63）**：第二条 0 尺寸总线 `airport_search_bus_light`（`mcoo_beam_light <百分比>`）——**不能改 `mcoo_beam` 格式**，旧客户端要求正好两个数；面板第七行「亮度」无极滑条 10–150%，`/trigger airport.beamlight` 独立防抖；`BeamConfigStore` 按坐标合并两条总线，`apexAlpha × 亮度/100`；回收一起删。实机：36/100/150% 三档对比、面板读回 60%、回收清理。证据 `docs/evidence/2026-12-11-searchlight-brightness-shared.md`。
- **单灯面板去掉张角/射程注释行（客户端 26.12.19，D62）**：全服共享后注释已无信息量 → 删两行 `noteRow` + `NOTE_H`，面板 **八行 320×184 → 六行 320×156**（`8+8` padding + `6×20` 行 + `5×4` 行距）；trigger/防抖/共享总线不动。实机：六行无注释、完成按钮完整；点「张角 60°」仍写总线 `mcoo_beam 100 60`。证据 `docs/evidence/2026-12-11-searchlight-panel-no-notes.md`。
- **探照灯张角/射程全服共享（数据包 26.29.0 + 客户端 26.12.18，D61）**：面板 → `/trigger airport.fov` + `airport.range`（先 fov 后 range）→ 数据包把 `mcoo_beam <射程> <张角>` 写进与灯同格的 **0 尺寸 `airport_search_bus` 交互箱 `CustomName`**（文本组件；写底座箱会被 Jade 显示）→ 所有客户端 `BeamConfigStore` 每 20 tick 扫 208 格只读；回收连带删总线、新灯默认 100/45；客户端删除本地 `config/mcoo_lights_beam.txt`。实机：面板 60°/180 格 → 总线同步；RCON 改总线 → 本机光柱 2 秒内变短；重启客户端面板读回 133/30；瞄准底座无名字牌。证据 `docs/evidence/2026-12-11-searchlight-beam-sync.md`。

### 已完成（2026-12-10，上一轮）

- **探照灯红石灯联动（数据包 26.28.0，D60）**：地面灯下方 / 吊装灯上方的附着方块放**红石灯**即可由红石控制：红石灯亮=探照灯强制开且右键/面板手动关被拒；亮→灭=强制关一次；之后灭灯=手动模式；非红石灯附着保持原手动。新增 `search_redstone_update/at/on/off/none/force_off`，`tick` 每 5 tick 只遍历 `airport_search_head`，`search_toggle_at` 开头加红石锁。实机吊装 `(579,-39,272)` + 红石灯 `(579,-38,272)`、地面假灯罩、非红石三组验证；光柱亮/灭截图。数据包 26.27.0→**26.28.0**（101 文件，90014 字节，SHA-1 `41d92cbb`），客户端 26.12.17 不变。证据 `docs/evidence/2026-12-10-searchlight-redstone.md`。
- **HiOre 跨模组切换 + 设置/关于页（客户端 26.12.17，D59）**：先读完 HiOre 仓库 README + Wiki 全量页面（Home/Installation/Getting-Started/Architecture/Theming/Components 全部子页/Custom-Rendering/Showcase/Versioning/FAQ），确认 26.52.57+ 的 E6：`HiOreScreenRegistry.register(Entry(...))` + `HiOreHost#openModSwitcher(currentId)`（左侧 160px 抽屉、当前项 `ACCENT` 强调条、点条目执行 opener、再点开关切换）。新增 `ui/HiOreModSwitcher` 注册 `mcoo_lights:panel`（标题 `Mcoo Lights`、`OreIcons.MENU`、priority 100、opener = L 面板）；`ClientRenderPanelScreen` 改为 320×250：标题行汉堡 + 模组名、下一行 `OreTabs`「⚙ 设置/ⓘ 关于」（图标由新增 `ui/PanelIcons` 注册），设置页保持原开关/光束精度/完成，关于页放版本/简介/GPL-3.0/致谢/作者 `RSDPolarbear / McooServers`/`Copyright © McooServers`（**无完成按钮**）；页签切换只换 root 页面子节点；`FitPolicy.CONTAIN` 适配小窗口。客户端许可同步改 **GPL-3.0-only**（Copyright (C) 2026 McooServers）。实机：页签切换、设置开关仍写盘、标题行汉堡、抽屉列出 MFS + MLA（当前项高亮）、双向切换、关于页开抽屉、右键吊装灯仍是原单灯面板且无汉堡；日志无异常。客户端许可 GPL-3.0-only。数据包 26.27.0 / `dist/` 未动。**已发布 v26.12.17**（纯客户端）。证据 `docs/evidence/2026-12-10-hiore-mod-switcher.md`、发布记录 `docs/evidence/2026-12-10-client-26.12.17-release.md`。
- **发布 v26.27.0 + 客户端 26.12.16（2026-12-10）**：数据包 `26.27.0`（吊装 D54；SHA-1 `8e0354cb`）+ 客户端 jar `26.12.16+mc26.2` 已上传 GitHub Release；main 与 tag 已推送。发布记录见 `docs/DEPLOY.md`。
- **选中条淡黄 + 单灯面板张角/射程对调（客户端 26.12.16，D58）**：新增 `ui/PanelTheme`——`OreTokens.DARK.derive()` 把 `ColorRole.ACCENT_LIP` 覆盖成淡黄 `0xFFFFE08A`；HiOre 选中段下唇 + PRIMARY 按钮下唇共用该角色，所以两个面板的选中条都变淡黄。`SearchlightPanelScreen` 行顺序改为 电源 → 转向 → 俯仰 → **张角(+注释) → 射程(+注释)** → 完成（张角/射程对调）；射程滑条仍 10..200。实机：L 面板 32 段、单灯 -30°/45° 的选中条均为淡黄；+15°→`airport_ptilt_p15`、60°→配置 `100.0 60.0`、恢复 -30°/45° 正常。证据 `docs/evidence/2026-12-10-panel-lip-row-swap.md`。
- **单灯面板俯仰/张角改分段按钮（客户端 26.12.15，D57）**：右键探照灯面板把俯仰 7 档、张角 4 档从 `OreSlider` 换成 `OreSegmentedControl`（无 onChanged → 屏幕 `tick()` 轮询，变化才发 `/trigger airport.ui set 10..16` / 写本机 `setConfig`）；射程仍是无极滑条（10..200）；320×184 布局不变。实机：面板显示 -45..+45 七段与 15/30/45/60 四段、点 +15° 后服务端标签 `airport_ptilt_p15`、点 60° 后配置 `100.0 60.0`，恢复 -30°/45° 正常。证据 `docs/evidence/2026-12-10-searchlight-panel-segmented.md`。
- **光束精度 + 射程上限（客户端 26.12.14，D56）**：L 面板加「探照灯 → 光束精度」六档 **16/24/32/48/64/128**（`OreSegmentedControl`，同时改渲染分段数 + 遮挡射线数；`RenderSettings.setSegments` 清 `BeamOcclusion` 缓存，≤0.2s 重算）；默认射程 50→**100**、上限 100→**200**（`BeamConfigStore` + 右键面板 10..200），遮挡计算范围 96→**208**（`MAX_RANGE+8`）覆盖新上限；`segments` 存 `config/mcoo_lights_render.txt`（默认 32）。实机：面板切换 16/32/128、配置落盘/重启读回、右键面板默认 100/拖到 200、200 格 × 128 段光柱正常；调试日志 2 盏灯（含一盏 200 格开阔光柱）×128 段约 **0.82–1.07ms/次**（每 4 tick）。证据 `docs/evidence/2026-12-10-client-beam-segments-range.md`。
- **客户端渲染面板（客户端 26.12.13，D55）**：右键探照灯面板保留；新增 L 键全局面板（`KeyMapping` 默认 L + `OptionsMixin` 并进按键列表（不依赖 Fabric API）+ `KeyboardHandlerMixin` 在 `keyPress` HEAD 拦截——L 与「进度」同键，tick 轮询会被 Vanilla 先消费，实测只弹进度；面板成功打开才 cancel，HiOre 不可用则放行）。「客户端渲染」分区下 `PAPI灯` / `探照灯` 两个并排开关（`OreSurface(CARD)` + 两个半格 `OreToggle`）；关 = 未启用模组效果（PAPI 走服务端“最近玩家”兜底；探照灯不画光束/不算遮挡/不扩剔除盒，右键面板与每灯射程张角保留）。开关存 `config/mcoo_lights_render.txt`（默认全开、拨动即写、启动读回）。实机：L 开面板、两开关独立、冻结法服务端全红时开=2白2红/关=全红、同机位光柱有/无、按键绑定 `Mcoo Lights / 打开客户端渲染面板 = L` 并写 options.txt、重启读回关闭态、右键探照灯面板仍可用。证据 `docs/evidence/2026-12-10-client-render-panel.md`，契约 `client/docs/CLIENT-SETTINGS-PANEL.md`。
- **探照灯吊装（数据包 26.27.0，D54）**：天花板框（`Facing 0`）放探照灯纸 → `convert_frame_ceiling` → `convert_search_ceiling`；吊装 = 地面姿态绕灯的水平朝向轴转 180°（底座贴格顶、灯头朝下、朝向不变），俯仰取补档（同一 `ptilt` 标签世界角度一致），默认持平；`search_apply_pose` 分派 `_floor`/`_ceiling` 各 112 套；吊装箱 `y=0.75`（面板尺寸不变）；pickup/repair 按安装方式分支；地面输出逐字节未变。实机：5 件 + 1 箱、灯罩 `Rx(180)`、转身/俯仰、回收/修复、天花板框放其它纸不转换、面板俯仰 0°、光柱正常。证据 `docs/evidence/2026-12-10-searchlight-ceiling-mount.md`。
- **玻璃透光 + 染色（客户端 26.12.12，D53）**：`BeamOcclusion` 射线循环加玻璃白名单（`glass` / `*_stained_glass` / `glass_pane` / `*_stained_glass_pane`，**排除遮光玻璃 `tinted_glass`**）：命中后记交点轴向长度 + 染料色，从方块立方体出射点继续 clip；染色取 `DyeColor#getTextureDiffuseColor` 拉满亮度、多层相乘；`SearchlightCone.emitCone` 按交界面把扇区锥面切段——**玻璃前白色、过后乘颜色**，分界正好在玻璃上。实机：普通玻璃穿过、红色玻璃后整段变红、遮光玻璃照常挡、染色玻璃板同样生效、左红右蓝按扇区分别染色。证据 `docs/evidence/2026-12-10-searchlight-glass-tint.md`。
- **探照灯光柱被方块截断（原任务 1，客户端 26.12.11，D52；段数/范围已在 26.12.14 扩到六档 + 208 格）**：新增 `client/.../client/BeamOcclusion.java`——玩家 96 格内每盏开着的灯每 4 tick 沿锥面 **32 个方向** `ClientLevel.clip(ClipContext.Block.COLLIDER, Fluid.NONE)`，按**轴向长度**逐扇区裁剪（三层共用），缓存 `pos → float[32]`；`SearchlightCone` 抽出 `radials()` / `radiusAt()` 给渲染与射线共用（`L = 射程` 时几何与 26.26.0 完全一致），`MinecraftTickMixin` TAIL 挂 `BeamOcclusion.tick`；只算已加载区块（`level.isLoaded`，空区块读作空气，不加载区块），**服务器零开销**；调试开关 `-Dmcoo.searchlight.occlusion=false`。
  实机：同机位立墙后墙后无光柱（旧版有光环）、拆墙恢复满长；14×13 石板侧面看齐平截止；光影开/关都生效；服务端 `tick query` 平均 6.1ms、无 mcoo_lights 报错。证据 `docs/evidence/2026-12-10-searchlight-beam-occlusion.md`。
- **配置残留清理**（上一轮任务 1）：`BeamConfigStore` + `MinecraftTickMixin`；面板打开校验 + 3 秒扫描、连续 2 次缺失才删、删除即落盘。证据 `docs/evidence/2026-12-10-searchlight-config-cleanup.md`。
  未做可选：手动清空入口、key 升级"维度 + 坐标"；回收后 2~6 秒窗口内立刻重放仍可能继承旧值。
- **发布 26.26.0**（上一轮任务 4）：`python tools/build.py`（SHA-1 `9a15487c`）→ tag `v26.26.0` → GitHub Release（数据包 + 客户端 jar `26.12.10+mc26.2`）：https://github.com/RSDPolarbear/Mcoo-Lights-Addition/releases/tag/v26.26.0
  发布网络：直连 `github.com:443` 不通，用系统代理 `127.0.0.1:7890`（git 显式 `-c http.proxy=...`，REST/上传 `curl -x ...`；详见 §6 #45）。
- **HiOre 旧版硬失败**（客户端 26.12.10）：装了 HiOre 但 <26.52.57 → 启动抛错终止并提示更新；没装 HiOre 仍可选。证据 `docs/evidence/2026-12-10-hiore-version-hard-fail.md`（D51）。

### 不做

四显示自动闭塞（D37）、23 号蓝白调车、夜间/雨天自动亮灯（deferred）。

## 3. 按任务选读（不要通读）

| 任务 | 只读 |
| :--- | :--- |
| 任何任务 | 本文件 §0–§3 + `AGENTS.md`（已自动注入）+ `python tools/brief.py` |
| 改「灯光参数复制器」/复制粘贴（D65） | `client/docs/SEARCHLIGHT-COPY.md`（工具/手势/六字段/trigger 契约）+ `client/.../client/SearchlightCopyTool.java` + `client/.../mixin/SearchlightCopyMixin.java` + `client/.../mixin/SearchlightPanelMixin.java`（右键手势参考）+ 数据包 `ui_dir_apply` / `ui_power_apply` / `search_power_on_at|off_at` / `search_toggle_at` + 生成器 `tools/gen_searchlight.py`（16 个 `search_set_dir_N_lens`）+ `search_apply_pose`；证据 `docs/evidence/2026-12-11-searchlight-copy-paste.md` |
| 改 EMP 清理雪球（D67） | `docs/evidence/2026-12-21-emp-snowball.md` + 数据包 `emp_tick` / `emp_is_admin` / `emp_arm` / `emp_clean` + `tick`；管理员标签 `airport_cleaner`；雪球主人用 `execute on origin`（不是 `on owner`）；清理标签清单见 `emp_clean` |
| 改某盏灯几何 | `REQUIREMENTS.md` §3 对应小节 + `docs/DISPLAY-RENDERING.md` §4 对应案例 + 该灯生成器 |
| 改信号灯行为/闪烁 | `vehicle_signal_cycle` / `pedestrian_signal_cycle` / `warning_blink` / `signal_clock` / `tick` + DISPLAY-RENDERING §4、§4.8、§4.9 |
| 改A型区段信号机 / 矿车检测 | `block_signal_update` / `block_signal_state` + `data/airport/tags/entity_type/trains.json` + DISPLAY-RENDERING §4.10 |
| 改B型区段信号机 / 两段式 | `entry_signal_update` / `entry_signal_state` + DISPLAY-RENDERING §4.11（本区段 0..48、预告段 48..96） |
| 改回收 | `take_lamp_*.mcfunction` + REQUIREMENTS §3.4/§3.9/§3.10/§3.11/§3.12；`build.py` 会校验回收标签 |
| 改点击箱 / 交互箱 | `tools/proto_signal_block.py` 的 `interaction_center` / 各 `gen_*.py` 的 `interaction()` + `check_transforms.py check_interaction_boxes`（REQUIREMENTS D38/D39：**y 给箱底**，不是箱心） |
| 改道口灯 / 警铃 | `crossing_update` / `crossing_state` / `crossing_blink` + DISPLAY-RENDERING §4.12 |
| 新增灯型 | AGENTS 铁律三/四/八 + `gen_pedestrian.py` / `gen_warning.py` / `gen_block_signal.py` / `gen_entry_signal.py` / `gen_crossing.py` / `gen_extra_lamps.py` / `gen_searchlight.py` 模板 + REQUIREMENTS §3/§7 + DISPLAY-RENDERING §2 |
| 改探照灯（25 号） | `tools/gen_searchlight.py` + `search_apply_pose`（分派）/ `search_apply_pose_floor` / `search_apply_pose_ceiling` / `search_set_tilt_*_lens` / `search_pickup_at` / `search_migrate_pitch` / `search_toggle*`；**吊装（天花板框）**看 `convert_frame_ceiling` / `convert_search_ceiling` / `airport_search_ceiling` 标签 + 证据 `docs/evidence/2026-12-10-searchlight-ceiling-mount.md`（D54）；**光束/射程张角**看 `client/src/main/java/dev/mcoo/lights/client/SearchlightCone.java` + `client/docs/SEARCHLIGHT-BEAM.md`；**每灯配置/残留清理**看 `client/.../client/BeamConfigStore.java` + `client/.../mixin/MinecraftTickMixin.java`；**光柱方块遮挡 / 玻璃透光染色**看 `client/.../client/BeamOcclusion.java` + `client/docs/SEARCHLIGHT-BEAM.md` §2.3 + 证据 `docs/evidence/2026-12-10-searchlight-beam-occlusion.md`、`...-glass-tint.md`；**光影兼容**看 `client/.../client/IrisCompat.java` + SEARCHLIGHT-BEAM §2.2；**面板**看 `client/.../ui/Searchlight{PanelScreen,Ui}.java` + `SearchlightPanelMixin` + 数据包 `ui_*.mcfunction` + `client/docs/SEARCHLIGHT-PANEL.md`；DISPLAY-RENDERING §4.13 |
| 改 25 号光束灯尺寸 / 纸名（D69，26.35.0） | `tools/gen_searchlight.py`（`VARIANTS` / 缩放 / `convert_search_{small,large}` / `search_apply_pose_{small,large}` / `pickup_at_lines` / `check`）+ `convert_frame(_ceiling)` + `take_lamp_corner` + `search_repair_at` + 客户端 `SearchlightCone` / `SearchlightUi` / `SearchlightPanelScreen` + `client/docs/SEARCHLIGHT-{BEAM,PANEL,COPY}.md` + 证据 `docs/evidence/2026-12-24-searchlight-size-variants.md` |
| 改大光束灯移动头 / 俯仰 ±90°（D70，26.36.0） | `tools/gen_searchlight.py`（`MOVING_PIECES` / 旋转组 `fixed/mount/pan/head` / `LARGE_PITCHES` / `search_apply_pose_large_*` / `migrate_lines` / `set_tilt|dir` / `check`）+ 数据包 `search_rotate_at` / `search_set_dir_*` / `search_set_tilt_*` / `search_migrate_pitch` / `convert_now` 大灯区 + 客户端 `SearchlightCone`（白灯罩识别）/ `SearchlightUi.isLargeBox` / `SearchlightPanelScreen`（俯仰档位文案）/ `SearchlightCopyTool`（俯仰角度量化）+ `client/docs/SEARCHLIGHT-{BEAM,PANEL,COPY}.md` + 证据 `docs/evidence/2026-12-24-searchlight-moving-head.md` |
| 改大光束灯俯仰 13 档（D71，26.37.0） | `tools/gen_searchlight.py`（`LARGE_PITCHES` 13、`set_tilt_large_lines`、旧 `set_tilt_lines` 大灯映射、`search_apply_pose_large` 16×13）+ 数据包 `ui_apply` 动作 17..29 + 客户端 `SearchlightPanel.vue` / `SearchlightPanelScreen`（俯仰下拉 13 档、动作 17..29）/ `SearchlightCopyTool`（大灯 13 档）+ `client/docs/SEARCHLIGHT-{PANEL,COPY}.md` + 证据 `docs/evidence/2026-12-24-searchlight-13step-pitch.md` |
| 改单灯面板打开条件 / 交互箱识别（D72，客户端 26.12.27） | `client/.../ui/SearchlightUi.java`（尺寸匹配 + 同格灯罩 `SearchlightCone.extract` 校验）+ `client/.../mixin/SearchlightPanelMixin.java` + `client/docs/SEARCHLIGHT-PANEL.md` §2 + 证据 `docs/evidence/2026-12-24-panel-only-searchlight.md` |
| 改大光束灯外观/配色（D73，数据包 26.38.0） | `tools/gen_searchlight.py`（`MOVING_PIECES` 17 件 / 旋转组 / `--check` / `--write`）+ 数据包 `convert_now` / `search_apply_pose_large_*` + `docs/DISPLAY-RENDERING.md` §4.13 + 证据 `docs/evidence/2026-12-24-large-lamp-layers.md` |
| 改 26 号激光灯（D74–D80，数据包 26.46.0 + 客户端 26.12.30） | `tools/gen_searchlight.py`（`LASER_PIECES` 13 件独立外观 + `airport_kind_search_laser` + `search_apply_pose_laser_*` + 大灯区域恢复 17 件 + `--check`/`--write`）+ 数据包 `convert_frame` / `convert_frame_ceiling` / `take_lamp_corner`（大灯纸名行排除 `airport_light_laser`）+ 客户端 `SearchlightCone`（小石英灯孔识别 / `modelScale=1.3` / `emitLaser` / `BeamOcclusion` 单射线 / `effectiveConfig`）+ `SearchlightPanel.vue` / `SearchlightPanelScreen`（固定平行光提示，无张角下拉）+ `SearchlightUi` / `SearchlightCopyTool` + `docs/DISPLAY-RENDERING.md` §4.14 + `client/docs/LASER-BEAM.md` + 证据 `docs/evidence/2026-12-24-laser-lamp.md` |
| 改光束灯型号规格 / trigger 命令（issue #1，客户端 26.12.31） | `client/.../client/SearchlightModel.java` + `SearchlightCommands.java` + `SearchlightPanelScreen.java` + `SearchlightCopyTool.java` + `client/docs/SEARCHLIGHT-{PANEL,COPY}.md` + 证据 `docs/evidence/2026-12-24-searchlight-rule-refactor.md` |
| 改客户端模组 / PAPI 覆盖 | `client/AGENTS.md` + `client/docs/PAPI-OVERRIDE.md` + `docs/PAPI-MOD-CONTRACT.md` + `client/src/main/java/dev/mcoo/lights/mixin/PapiDisplayMixin.java` |
| 改 HiOre 2.0 Vue AOT UI（客户端 27.1.4） | `client/AGENTS.md` §2/§4 + `client/docs/HIORE-UI-CONTRACT.md` + `client/src/main/vue/*.vue` + `client/.../ui/{ClientRenderPanel,Searchlight}Screen.java` + `LightsPanelTheme.java` + `HiOreModSwitcher.java` + `client/src/main/resources/fabric.mod.json` + `assets/mcoo_lights/{icon.png,icon.svg,textures/gui/icon.png}` + `client/build.gradle` / `settings.gradle` / `client/.gitignore` + `client/libs` 本地前置说明 + 证据 `docs/evidence/2027-01-01-lights-logo.md`、`2027-01-01-yellow-theme-centered-pitch.md`、`2027-01-01-pitch-stepper.md`、`2027-01-01-lights-ui-redesign.md`（26.12.32 首版证据 `2026-12-30-hiore2-vue-ui.md`） |
| 改单灯面板控件 / 布局 | `client/src/main/vue/SearchlightPanel.vue` + `client/.../ui/SearchlightPanelScreen.java`（Vue AOT Host；自定义 SOFT 512×288；侧栏 + 灯体控制/光束参数两卡；电源/转向/俯仰步进器/张角/射程/亮度；固定页标题 + 灯型副标题）+ `client/docs/SEARCHLIGHT-PANEL.md` + `client/docs/HIORE-UI-CONTRACT.md`（旧 `PanelTheme`/`OreSegmentedControl` 已删除；27.1.1 视觉重塑；27.1.2 俯仰步进器 + 10 tick 防抖；27.1.3 淡黄主题 + 数值 slot 居中） |
| 改单灯面板实时刷新（客户端 27.1.5） | `client/src/main/vue/SearchlightPanel.vue`（Host getter computed 绑定）+ `client/.../ui/SearchlightPanelScreen.java`（`refreshFromWorld`、`WORLD_REFRESH_TICKS=10`、dirty/settle 宽限、`OreToggle.setOn`）+ `client/docs/SEARCHLIGHT-PANEL.md` §3/§7 + `client/docs/HIORE-UI-CONTRACT.md` §4.2/§7 #15 + 证据 `docs/evidence/2027-01-01-panel-live-refresh.md` |
| 改 L 键客户端渲染面板 / 开关 | `client/src/main/vue/ClientRenderPanel.vue` + `client/.../ui/ClientRenderPanel{Screen,Ui}.java` + `client/.../client/RenderSettings.java` + `client/.../client/McooLightsKeys.java` + `client/.../mixin/{OptionsMixin,KeyboardHandlerMixin}.java` + `client/docs/CLIENT-SETTINGS-PANEL.md`（D81；**L 与「进度」同键**，tick 轮询会被 Vanilla 先消费） |
| 改模组中心 / 跨模组切换 | `client/.../ui/HiOreModSwitcher.java`（`HiOreModCatalog.registerLauncher` + `HiOreScreenRegistry`）+ `ClientRenderPanelUi` + `fabric.mod.json`（`suggests.hiore >=26.74.100`、两行中文简介）+ `client/docs/CLIENT-SETTINGS-PANEL.md` §5 + `HIORE-UI-CONTRACT.md` §5（D81；旧左上角汉堡/`OreTabs` 入口已删除） |
| 改探照灯红石联动 | `search_redstone_update/at/on/off/none/force_off.mcfunction` + `search_toggle_at.mcfunction`（红石锁）+ `tick.mcfunction`（5 tick 轮询）+ `search_pickup_at`/`search_repair_at`（保持原样）；语义见 D60，只认附着方块的红石灯 `lit` |
| 修光束灯关灯后无法重新开灯（数据包 26.46.1） | `datapack/data/airport/function/search_toggle_at.mcfunction`（临时 tag 锁存切换前状态，互斥调用 `search_power_on/off_at`）+ `VERSION` + `datapack/pack.mcmeta` + 证据 `docs/evidence/2027-01-01-searchlight-toggle-fix.md` |
| 修 Iris 光影下打开模组 UI 闪黑帧（客户端 27.1.6，本地构建） | `client/.../ui/{ClientRenderPanelScreen,SearchlightPanelScreen}.java`（`blurBackground()` → `!IrisCompat.shadersActive()`）+ `client/docs/HIORE-UI-CONTRACT.md` §3 + `client/AGENTS.md` 版本段 + 证据 `docs/evidence/2027-01-01-ui-black-frame-iris.md` |
| 改张角/射程/亮度共享（D61/D63） | 数据包：`ui_beam_apply` / `search_beam_publish` / `search_beam_bus_ensure` / **宏 `search_beam_name`**（每行必须带 `$(变量)`；`CustomName` 必须写 `{text:"..."}` 组件）+ `ui_beam_light_apply` / `search_beam_light_publish` / `search_beam_light_bus_ensure` / 宏 `search_beam_light_name` + `load.mcfunction`（`airport.range`/`airport.fov`/`airport.beamlight`）+ `tick.mcfunction`（按 range / beamlight 分别轮询）+ `gen_searchlight.py` 的 `pickup_at_lines`（两条总线一起删）；客户端：`BeamConfigStore`（两条总线按坐标合并、每 20 tick 扫 208 格、`refreshAt`、`setLocal`）+ `SearchlightPanelScreen`（**先 fov 后 range** + 亮度独立通道，各自 10 tick 防抖）。契约 `client/docs/SEARCHLIGHT-BEAM.md` §2.1 / `SEARCHLIGHT-PANEL.md` §3.1–3.2；证据 `docs/evidence/2026-12-11-searchlight-beam-sync.md`、`2026-12-11-searchlight-brightness-shared.md` |
| 改光束精度 / 射程上限 | `client/.../client/RenderSettings.java`（六档 16..128）+ `SearchlightCone.segments()` / `BeamOcclusion.LAMP_RADIUS`（208）+ `BeamConfigStore.DEFAULT_RANGE`(100) / `MAX_RANGE`(200) + `SearchlightPanelScreen` 的 10..200 滑条（D56；改片段数要清 `BeamOcclusion` 缓存，且渲染/射线必须同段数） |
| 发布 | `docs/DEPLOY.md` + `tools/build.py`；版本四处一致 |
| 查历史 | `PLAN.md` §5/§6 + `docs/evidence/` 对应文件；**不要全读** |

## 4. 一条命令看状态

```powershell
python tools\brief.py
```

输出：VERSION、git 分支/干净度/领先提交数、灯数、dist 与 SHA、最近提交、下一步提示。
（这就是新会话唯一需要的“状态读取”，比让人读一堆文档便宜。）

## 5. 常用命令

```powershell
python tools\build.py                 # 五道校验 + 出包 + 打印 SHA-1
python tools\gen_searchlight.py --check   # 探照灯 地面/吊装 各 16 朝向 × 7 俯仰几何 / 灯面方向 / 贴地贴顶自检
python tools\gen_entry_signal.py --check   # B型区段信号机几何/四边距自检
python tools\gen_crossing.py --check   # 道口信号灯几何/四边距/灯距自检
python tools\gen_block_signal.py --check   # A型区段信号机几何/四边距自检
python tools\gen_warning.py --check   # 黄闪灯几何/四边距自检
python tools\gen_pedestrian.py --check   # 行人灯几何/四边距自检
python tools\proto_signal_block.py --check   # 机动车灯几何/四边距自检
python tools\check_transforms.py      # 机动车 16 + 黄闪 12 + 区间 16 + 进站 20 条 summon 独立重算
```

客户端模组（可选，`client/`，D40）：

```powershell
$env:JAVA_HOME = "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon"
& "E:\Harness\_tools\gradle-9.9.1\bin\gradle.bat" -p "E:\Harness\Mcoo-Lights-Addition\client" build --no-daemon --console=plain
# 产物 client\build\libs\mcoo-lights-client-<client/VERSION>+mc26.2.jar（版本来自 client/VERSION，当前 27.1.5 本地构建）
# 只装隔离测试 profile（主 PCL 已按用户指示装 27.1.5；未经用户指示不要再替换）：
Copy-Item -LiteralPath "client\build\libs\mcoo-lights-client-27.1.5+mc26.2.jar" `
  -Destination "E:\Harness\_test_lights\mods\mcoo-lights-client-27.1.5+mc26.2.jar" -Force
# 只重启隔离测试客户端（按 gameDir 过滤；别按 KnotClient 全杀，主客户端可能正在运行）：
Get-CimInstance Win32_Process -Filter "name='java.exe'" | Where-Object { $_.CommandLine -match 'KnotClient' -and $_.CommandLine -match '--gameDir "E:\\Harness\\_test_lights"' } | Stop-Process -Force
Start-Process -FilePath "cmd.exe" -ArgumentList '/c','"E:\Harness\_test_lights\launch-ui.bat"' -WorkingDirectory "E:\Harness\_test_lights"
```

测试服（独立进程，按需启动；当前未运行）：

```powershell
cd E:\Minecraft\PCL\airport-test-server
python sync_pack.py          # 仓库 datapack/ → 服务器
python rcon.py "reload"      # 热重载
python rcon.py "list"        # 玩家/RCON 探活
python rcon.py "execute as @e[type=minecraft:block_display,tag=airport_search_head] run data get entity @s Tags"
```

环境速记：
- 实例目录 `E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3`；**游戏目录 = 这个版本文件夹**（`config/`、`logs/`、`screenshots/` 都在这）；HiOre 2.0 `mods\[墨客小筑]hiore2.0-26.74.100+26.2.jar`（当前 UI 需要 ≥26.74.100；26.52.x 旧面板已淘汰）。
- 截图目录 `...\versions\26.2-Fabric 0.19.3\screenshots`；F2 需要窗口在前台（先 ALT tap 再 `SetForegroundWindow`）。
- 客户端日志 `...\versions\26.2-Fabric 0.19.3\logs\latest.log`。

| 项 | 值 |
| :--- | :--- |
| 目录 | `E:\Minecraft\PCL\airport-test-server` |
| Java | `C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe` |
| 端口 / RCON | 25566 / 25575，密码 `test` |
| 世界 | `world-clean`；数据包解包在 `world-clean\datapacks\Mcoo-Lights-addition` |
| 重启 | `Start-Process -FilePath <java> -ArgumentList '-Xmx2G','-jar','fabric-server-launch.jar','nogui' -WorkingDirectory <目录> -WindowStyle Minimized` |

可复用测试脚本（在测试服目录，不属于仓库）：`acceptance_crossing.py`、`acceptance_entry_signal.py`、`acceptance_block_signal.py`、`acceptance_warning.py`、`acceptance_pedestrian.py`、`acceptance_signal_width.py`、`acceptance_t1.py`。

## 6. 关键坑（精简版，详细的看 git 历史和 evidence）

> **26.12.32 起 UI 变更**：低层 HiOre 面板已替换为 Vue AOT；**27.1.1 起**为侧栏布局 + HD 字体 + 模组中心重挂载条件组修复；**27.1.2 起**单灯俯仰为步进器 + 10 tick 防抖；**27.1.3 起**为深海军蓝底板 / 淡黄色强调，俯仰数值 Java slot 居中；**27.1.4 起**模组 logo 换为 `05 Mcoo Lights Client.svg`，HiOre 切换菜单用 `textureIconId` 而非三条杠；**27.1.5 起**单灯面板显示值改从 Host getter 实时读取，打开期间每 10 tick 回读灯罩/共享总线。以下旧条目中 35/40/44/46/50/53/54 关于 `OreBox`/`OreSegmentedControl`/`OreSlider`/`PanelTheme` 的 UI 细节仅作历史。当前 UI 接入、固定场景与 AOT 坑以 `client/docs/HIORE-UI-CONTRACT.md` 为准。

1. **几何只改生成器件表**，然后 `--write` 重写 `convert_now`；绝不手改数据包数值。
2. 所有灯具实体召唤在**方块角**；回收半径普通 **0.2**、机动车信号 **0.1**；行人灯 / 黄闪灯走普通 0.2。
3. 交互箱（26.24.2 起）：**`interaction` 的命中盒以实体位置为“底面中心”**（y 要给箱底，不是箱心）。墙面灯 0.395 系列尺寸见 §0；普通机场灯 0.5×0.5 贴地。
4. **`#vs` 只由 `signal_clock` 自增**；`vehicle_signal_cycle` / `pedestrian_signal_cycle` 都只读；tick 每 5 tick 先调 clock 再调两个循环。
5. **行人灯与同朝向机动车灯同相**（车绿人绿、车红行人红）；反相是 26.17.0 的错误，26.17.1 已修，别再改回去。
6. **纸名是外部契约**：旧名不再转换；改尺寸/材质后已摆放的旧灯要**回收重放**才更新。
7. `build.py` 五道校验：JSON/BOM、pack_format、函数引用、回收标签、data merge 目标；提交前必跑。
8. RCON 带引号命令写 `.txt` 用 `rcon.py --file`；**UTF-8 文件不要用 PowerShell Get/Set-Content**（会加 BOM/吃引号）。
9. `execute positioned <整数>` 会做块中心校正（`420`→`420.5`）；测试精确点要写小数。
10. `data merge entity` 只接受单个实体：必须 `as @e[...] run data merge entity @s`。
11. 空服 60 秒暂停 tick；无人在线时手动 `function airport:tick`。
12. 测相位：`tick freeze` → `scoreboard players set #vs airport.signal N` → `function airport:...` → 读 `brightness`。
13. **测试服上 `tick step` 在冻结态不推进 tick 函数**；验相位用「`function airport:tick` 调 N 次」。
14. 黄闪灯**全场同相**（共用 `#wb`）。
15. **选择器 `dx/dy/dz` 是盒子尺寸（单个 double），不是区间**：写 `dx=-1..1` 会让整个函数加载失败。
16. **A型区段信号机检测的是灯背面**（列车前进方向）48 格，不是灯面方向。
17. **B型区段信号机是两段盒子**：本区段从灯背面 0 开始，预告段从 48 开始；红优先。
18. **客户端 gamma 覆写 / 光影会吃掉 display 的 `brightness`**：闪烁灯“常亮”先查这个。
19. **空服（0 人）会暂停 tick**；验探测铁轨可用 `setblock ... detector_rail[powered=true]`。
20. **信号机探测铁轨是“点占用”**：离轨后 120 tick（6s）倒计时维持红。
21. **本测试服 `/reload` 不会重跑 `#minecraft:load`**：新增 objective 要重启服务器或手动 `function airport:load`。
22. **`playsound ... @a` 在 0 人时会报错**：先用 `if entity @a[distance=..N]` 挡一层。
23. **道口灯检测盒是"左右 ±48、前后 ±4、上下 ±2"**，方向由 `airport_cross_axis_x/z` 决定。
24. **空服验收靠手动 `function airport:tick`**（先 `set #pt airport.papi 5`）。
25. **`interaction` 的命中盒以实体位置为“底面中心”**（y 给箱底）。
26. **`execute ... store result score` 条件不成立时不会归零**：每次先 `scoreboard players set #x obj 0`。
27. **已摆放的灯不会自动换点击箱**：改尺寸后旧灯要回收重放。
28. **客户端模组与 MFS 同装会重复覆盖 `blockRenderState()`**；客户端读不到 `Tags`/NBT/计分板。
29. **探照灯 16 档是 `y_rotation` 分档 + 标签 `airport_dir_*`**：桶区间右端减 0.01，跨 ±180 的桶拆两段。
30. **边判断边改标签会级联**：必须「记 target → 落变换 → 换标签」；`execute at @e[...]` 只改位置不改 `@s`。
31. **全灯回收统一为「潜行 + 右键」**（26.25.0 起，D43）：`take_lamp_step` 三条路径都带 `predicate airport:is_sneaking`。
32. **26.2 的深度是 reverse-Z**：自建管线写 `LESS_THAN_OR_EQUAL` 会被深度测试丢掉（探照灯“只有灯内可见”的真凶）。
33. **自建 `RenderPipeline` 必须登记**：客户端 init 用 `@Invoker("register")`，早于首次资源重载；`RenderType.create` 是包私有。
34. **探照灯姿态按「档位 × 俯仰」成对处理**：`search_apply_pose` 集中落变换（112 分支），`search_rotate_at`/`search_pitch_at` 只写 target；`search_pickup_at` 按姿态精确删箱（**绝不用大半径 kill**）。
35. **HiOre 面板**：HiOre 是 Java 25（class 69）、本模组编译到 21 → 只能 `compileOnly` + **反射实例化屏幕**；HiOre 可选（`suggests`）；客户端读不到 Tag，交互箱识别 = 碰撞盒尺寸 + 同格灯罩（`SearchlightCone.extract`，D72），普通灯 0.5×0.5 通用箱不认；动作走 `/trigger airport.ui`；**面板按钮点击后不关闭、状态要重开才刷新**；`dialog` 注册表只在服务器启动时加载（`/reload` 不生效，已放弃 dialog）。
36. **客户端潜行判定不能只看 `isShiftKeyDown()`**：切换潜行/输入状态会漏判，导致蹲着点灯却弹面板、回收不掉（26.26.0 修）。用 `isShiftKeyDown() || isCrouching() || pose==CROUCHING`。
37. **PowerShell 坑**：写 UTF-8 用 `[System.IO.File]::ReadAllText($p, UTF8)` + `WriteAllText(..., UTF8Encoding($false))`；双引号 here-string 里的反引号会被当转义；**`-like '*[DBG]*'` 是通配符**（曾把 `search_pickup.mcfunction` 的命令全删），过滤调试行用 `-notmatch '\[DBG\]'`；`.mcfunction` 里 `#` 只在行首是注释；**`[System.IO.File]` 等 .NET API 用进程 CWD（工作区），不是 PowerShell 的 `cd` 位置**——改文件一律用绝对路径（2026-12-10 踩过）。
38. **不要按窗口标题杀 java**：服务器窗口标题也含 "Minecraft"，会连带杀服务器（踩过两次）。只杀 `CommandLine -match 'KnotClient'` 的进程。
39. **RCON 模拟数据包交互要带 `at @s`**：`take_lamp` 由 advancement 触发时执行位置是玩家；RCON 里只写 `execute as <玩家>` 会用命令源位置（踩过）。
40. **HiOre 滑条必须从滑块中心按下再拖**；程序化 `setValue` 不触发回调；拖动坐标要 `ClientToScreen` 换算。
41. **探照灯每灯配置清理**：客户端读不到 `airport_search_head` Tag，判定用灯罩 `yellow_concrete` + scale + `blockPosition`；tick 钩子用 `MinecraftTickMixin`（本模组**不依赖 Fabric API**，别用 `ClientTickEvents`）；只校验玩家 64 格内 + `Level#isLoaded`（**不加载区块**），连续 2 次缺失才删。
42. **程序化点客户端 UI**：`mouse_event` 的相对移动对 Minecraft 无效（raw input），但右键用 `SendInput` 能收到；**别用 `SetCursorPos`**——抓取鼠标后光标跳变会被当成转镜头。截图用 `CopyFromScreen` + `SetForegroundWindow`（先 ALT tap 解锁），注意选 `MainWindowTitle -like 'Minecraft*'` 的那个 java 进程（服务器控制台也是 java）。
43. **自建 `RenderPipeline` 与 Iris 光影不兼容**：shaderpack 只给映射表里有的管线编译 program，自建 `mcoo_lights:pipeline/searchlight_beam` 开光影后报 `Missing program ... in override list`，光束不画/画成半透明块（shadow pass 里也报）。用 `IrisCompat` 反射 `IrisApi.isShaderPackInUse()` 切原版 `entity_translucent_emissive`，`isRenderingShadowPass()` 时跳过提交；不要硬依赖 Iris。
44. **HiOre 面板布局坑（26.26.0 实测）**：① 公开 `SceneModel` 构造器的高度只能是 `SizeToken`（160/200…），要 184 这类尺寸得反射包私有 `SceneModel(float,float,OreTheme,Space,Space,List)`（失败回退 token）；② `OreToggle` 绘制按固定 28 宽居中（`TAB_HEIGHT_LG`），控件宽不显式设 28 会整体内缩、右边缘对不齐滑条；③ `OreLabel` 直接作为 `OreBox(COLUMN)` 的子项**不渲染**（同 label 外面包一层 `OreBox(ROW)` 就正常）——注释行用 ROW 容器包。
45. **发布网络（2026-12-10，含 v26.27.0）**：本机直连 `github.com:443` 会超时/重置（DNS 给的 IP 连不上），浏览器实际走系统代理 **`127.0.0.1:7890`**；git 要显式 `-c http.proxy=http://127.0.0.1:7890 -c https.proxy=http://127.0.0.1:7890`，REST / 附件上传用 `curl -x http://127.0.0.1:7890`。Release 附件传 `uploads.github.com` 偶发 `HTTP 000`，**重试即可**（26.26.0 第一次 000、第二次 201；26.27.0 两个附件一次 201）。token 在 Windows 凭据管理器 `git:https://github.com`（`git credential fill` 可取，scope `repo`）。另：`git push` 在 PowerShell 管道里可能显示 `[exit code: 1]` 但实际成功——以 `ls-remote` / `rev-list --count origin/main..HEAD` 为准。
46. **HiOre 版本硬性检查（26.12.10）**：当前 UI 需要 HiOre 2.0 ≥ **26.74.100**（Vue AOT / `HiOreScreen` / 模组中心 API）；26.12.31 及以前的旧面板才需要 26.52.57 / `OreBox`。**没装 HiOre** 仍按可选依赖处理（面板跳过、右键回退数据包开关）；**装了但版本更低**（如 26.46.57）→ 客户端启动阶段 `SearchlightUi.checkRequirementOrCrash()` 抛 `IllegalStateException` 终止游戏并提示更新，避免"右键没反应"的静默失败。实机：26.46.57 启动崩溃（crash report `Initializing game` + 中文提示）、26.52.60 正常开面板。改这一块时注意：MFS（`elytra_flight_simulator`）本身硬依赖 HiOre，测试"移除 HiOre"场景需同时移 MFS，否则 Fabric 先报 MFS 缺依赖。
47. **光柱"穿墙"不是深度问题（D52 已实现，客户端 26.12.11；26.12.14 扩到 208 格 / N 段）**：深度测试只保证不画在方块内部；锥面几何会继续延伸满射程，所以墙后会冒出来。现在由 `BeamOcclusion` 每 4 tick 做 N 条射线（N = 光束精度，默认 32）、按轴向长度逐扇区裁剪（玩家 208 格内、开着的、只算已加载区块）。改这块时注意：① 射线方向必须与渲染**共用** `SearchlightCone.radials()`，否则裁剪点和画出来的锥面对不齐；② 半径公式带 `(L + 0.5)` 顶点后缩量，`L = 射程` 时才和旧几何完全一致；③ 射程/张角/段数变了就作废缓存（返回 `null` = 满射程），别拿旧长度配新射程；④ 灯灭或离开 208 格删条目，避免拿旧数据乱裁；⑤ 客户端空区块 `getBlockState` 读作空气、**不会加载区块**，射线进未加载区就是"没打到"；⑥ 验收时相机别站在光柱轴线/射程内（否则看到的是墙前那截），立墙后同机位开/拆墙对比最直观，侧面用一块刚好盖住锥面横截面的小石板更容易看出"齐平截止"。
48. **玻璃透光/染色（D53 已实现，客户端 26.12.12）**：白名单按注册名匹配（`minecraft:glass` / `*_stained_glass` / `glass_pane` / `*_stained_glass_pane`），**`tinted_glass`（遮光玻璃）必须排除**；玻璃板碰撞箱只有 1/16 厚，命中后要按**方块立方体出射点**继续 clip（只 `hit + eps` 会立刻再次命中同一块玻璃）；染色必须**按交界面切段**（玻璃前白、过后乘色），整条光柱一起变色会让玻璃前那段也染色；颜色取 `DyeColor#getTextureDiffuseColor` 后按最大通道拉满亮度（否则深色玻璃把光柱压暗），多层相乘。
49. **探照灯吊装（D54 已实现，数据包 26.27.0）**：天花板框 `Facing 0` → `convert_frame_ceiling`（**只认探照灯纸**，其它纸保持原样）→ `convert_search_ceiling`；`tick` 只多两条 Facing 0 扫描，别的灯型不受影响。**吊装不是镜像**（display 变换不能负 scale）：做法是地面姿态整体绕**灯的水平朝向轴**转 180°，俯仰取**补档**（`comp_pitch`），这样同一个 `airport_ptilt_*` 标签在两种安装下世界俯仰角一致（客户端面板读几何算角度，别搞反）；底座/立柱在轴上只需 y 镜像。吊装默认**持平**（上仰会顶天花板被遮挡裁掉）。`search_apply_pose` 必须按 `airport_search_ceiling` 分派到 `_floor`/`_ceiling` 两份，**不要合并**；吊装交互箱箱底 `y=0.75`，`search_repair_at` 要按安装方式补箱；`--check` 对吊装断言 `y_max=1`（贴顶）。
50. **L 键客户端渲染面板（D55 已实现，客户端 26.12.13）**：`L` 同时是原版「进度」默认键，**不要用 tick `consumeClick()`**——`Gui.handleKeybinds()` 会先消费 `keyAdvancements` 打开进度，`setScreen` 的 `KeyMapping.releaseAll()` 又清掉 clickCount，实测只弹进度；改为 `KeyboardHandlerMixin` 在 `KeyboardHandler.keyPress(JILKeyEvent;)V` HEAD 拦截（只 PRESS、无界面、玩家存在、`matches`），**面板成功打开才 cancel**，HiOre 不可用要放行（否则进度也打不开）。按键进原版列表靠 `OptionsMixin` 注入 `Options.load()V` HEAD，用 `@Shadow @Final @Mutable` 重建 `keyMappings`（Fabric API 的 OptionsMixin 也在同一位置追加，两者可共存；本模组不依赖 Fabric API）。面板：`OreSurface(CARD)` + 两个半格 `OreToggle`（开关宽仍显式 28）。关 PAPI/探照灯三处门控：`PapiDisplayMixin` HEAD、`SearchlightCone.submit`/`cullingBox`、`BeamOcclusion.tick`；开关存 `config/mcoo_lights_render.txt`（默认全开）。**测试坑**：`sendkey.ps1` 的 ALT tap 会被「按键绑定」界面当成输入（把键绑成左 Alt），给绑定画面发键要用不带 ALT 的 `rawkey.ps1`。
51. **光束精度 / 射程上限（D56 已实现，客户端 26.12.14）**：段数是**运行时值** `RenderSettings.segments()`（六档 16/24/32/48/64/128，默认 32），渲染 `SearchlightCone.radials()` / `emitCone` 与遮挡 `BeamOcclusion.cast` 必须读同一个值；**改段数必须 `BeamOcclusion.reset()`**（否则 `Sector[]` 长度和渲染循环对不上），且 `Entry` 记段数、`sectorsFor` 不匹配也返回 `null`。默认射程 100 / 上限 200 是**每灯配置**（`BeamConfigStore`）：配置里已显式写的旧值（如 50）不自动迁移，只有没配过的灯按新默认 100。`LAMP_RADIUS = MAX_RANGE + 8 = 208`；HiOre 的 `OreSegmentedControl` **没有 onChanged 回调**，屏幕 `tick()` 轮询 `selected()` 再写设置。实测 2 盏灯（含 1 盏 200 格开阔光柱）×128 段约 **0.82–1.07ms/次**（每 4 tick），`-Dmcoo.searchlight.occlusion.debug=true` 可复测。
52. **单灯面板离散档位（D57 已实现，客户端 26.12.15；D71 扩 13 段）**：俯仰 / 张角改 `OreSegmentedControl`，射程仍 `OreSlider`（无极）。控件同样没有 onChanged：`SearchlightPanelScreen.tick()` 每 tick 轮询 `selected()`，变化才发 `/trigger airport.ui set`（俯仰）或本机 `SearchlightCone.setConfig`（张角）。旧/小面板 320 宽、俯仰 7 段每段约 30；**大灯 26.12.26 起面板 480 宽、13 段每段约 28（`-90°..+90°`）**，张角 4 段仍约 53；别再缩面板宽度。张角按钮文案不要带 `+`（15/30/45/60，正数加号只给俯仰）。
53. **面板选中条配色 / 行顺序（D58 已实现，客户端 26.12.16）**：HiOre 的选中段下唇颜色是 `ColorRole.ACCENT_LIP`（`OreSegmentedControl` 里写死），PRIMARY 按钮下唇也用同一角色；我们用 `ui/PanelTheme.DARK_GLOW = OreTokens.DARK.derive().override(ACCENT_LIP, 0xFFFFE08A).build()` 只改这一种颜色（`ACCENT_DEFAULT` 等主色不动）。两个面板的 `SceneModel` 都用它。单灯面板行顺序：电源→转向→俯仰→张角→射程→完成（张角/射程对调）；初始 `rangeBlocks`/`coneIndex` 在 `init()` 里一次读好，别依赖行构建顺序。
54. **HiOre 跨模组切换 + 设置/关于页（D59 已实现，客户端 26.12.17）**：注册走 `HiOreScreenRegistry.register(new Entry(id, LiteralText, OreIcons.MENU, null, priority, available, opener))`；抽屉入口是**实例方法** `HiOreHost#openModSwitcher(currentId)`（左侧 160 逻辑像素、`OverlayManager.Layer.MODAL`、当前项 `ACCENT` 强调条、点条目执行 opener、再点开关切换；26.52.60 起不叠层）。条目 id 必须与 `currentId` 完全一致（我们用 `mcoo_lights:panel`）。`OreIconButton(OreIcons.MENU, 16)` 默认无背景，`setHitPadding(4)` 扩大命中。顶栏页签用 `OreTabs`（`TabSizing.AUTO`，默认高 `SizeToken.TAB_HEIGHT`=22，选中条 `ACCENT_DEFAULT` 绿）；切页不要重建 host：页签回调只记 `pendingPage`，下一 tick 在 root 上 `removeChild`/`addChild` 换页面 `OreBox` 后 `root.markDirty()`。**只注册 L 全局面板**；右键单灯面板不注册、`/trigger` 与渲染逻辑不动。屏幕类仍由 `ClientRenderPanelUi` 反射实例化。MFS 26.6.0 已注册 `elytra_flight_simulator:panel`，可作双向切换对照。证据 `docs/evidence/2026-12-10-hiore-mod-switcher.md`。
55. **探照灯红石灯联动（D60 已实现，数据包 26.28.0）**：附着方块固定为红石灯（地面灯 `~ ~-1 ~` / 吊装灯 `~ ~1 ~`），数据包只读 `redstone_lamp[lit]`；`search_redstone_update` 每 5 tick 遍历 `airport_search_head`，没有探照灯直接跳过。边沿语义：亮→强制开（`search_toggle_at` 开头 `return 0`，右键/面板手动锁）；亮→灭→强制关一次；之后灭=手动模式；非红石灯清红石 tag、保持原手动。tag：`airport_search_off` / `airport_search_redstone`（上次亮）/ `airport_search_redstone_init`（已初始化）；新灯放在未点亮红石灯上首次轮询会初始化为关（≤5 tick）。红石灯会亮、客户端面板亮时可能先画成关（服务端拒绝，用户已接受；未改客户端）。证据 `docs/evidence/2026-12-10-searchlight-redstone.md`。
56. **张角/射程全服共享（D61 已实现，数据包 26.29.0 + 客户端 26.12.18）**：原版**没有**"服务端下发文件/自定义包"的通道，数据包也不能写文件；跨玩家同步只能借已同步的实体元数据。方案是 0 尺寸 `interaction`（`width/height=0`、`response=0`、tag `airport_search_bus`）的 `CustomName`。**三个必踩的坑**：① `CustomName` 写成字符串 `'{"text":...}'` 会被当**字面文本**（Jade 显示整串 JSON、客户端 `getString()` 带大括号匹配失败），必须写组件 `{text:"..."}`；② 宏函数**每一行**都必须带 `$(变量)`，否则原版拒绝加载（`No variables in macro`）且整条链路静默失败——所以"确保总线存在"拆成普通函数 `search_beam_bus_ensure`；③ 不能写在可点击底座箱上，**Jade 会把 CustomName 当实体名显示**（`CustomNameVisible:0` 也显示），0 尺寸才既不渲染也指不到。客户端→服务端用 `/trigger`：**先发 fov 再发 range**，tick 只按 `airport.range=10..` 轮询（fov 单独到达不被消费），否则跨 tick 会丢角度。回收时 `search_pickup_at` 删总线（半径 0.9）；新灯没总线=默认 100/45。**版本配套**：客户端 26.12.18+ **必须配数据包 26.29.0+**（旧数据包没有 `airport.range`/`airport.fov` 目标，面板改值会报 `Unknown scoreboard objective`、1 秒内回落到默认；旧客户端 ≤26.12.17 配新包仍按本地文件画、不崩但不同步）。证据 `docs/evidence/2026-12-11-searchlight-beam-sync.md`。
57. **亮度共享（D63 已实现，数据包 26.30.0 + 客户端 26.12.20）**：亮度**不能**塞进 `mcoo_beam` 字符串——旧客户端（26.12.18/19）解析要求"正好两个数，否则整条作废"，加第三个字段会连射程/张角一起失效。做法是**同格第二条 0 尺寸总线** `airport_search_bus_light`（`CustomName = {text:"mcoo_beam_light <百分比>"}`），`/trigger airport.beamlight` 独立通道、独立 10 tick 防抖；客户端 `BeamConfigStore` 按 `blockPosition` 把两条总线**合并**（谁先到都行，缺哪条用默认），`SearchlightCone.emitCone` 里 `apexAlpha = LAYERS[i].alpha × 亮度/100`（100% = 原来的 0.10/0.11/0.12）。回收时 `pickup_at_lines` 两条一起删。证据 `docs/evidence/2026-12-11-searchlight-brightness-shared.md`。
58. **改名「探照灯」→「光束灯」（D64 已实现，数据包 26.31.0 + 客户端 26.12.21）**：纸名是**外部契约**，只有 3 个地方真匹配/返还它——`convert_frame.mcfunction` / `convert_frame_ceiling.mcfunction`（各两种写法：纯字符串 + `{text:"..."}`，**两种都要改**，否则只认一半）、`take_lamp_corner.mcfunction` 的 `give` 纸名；客户端只是 UI 文案（单灯面板标题、L 面板「光束灯」分节与开关、HiOre 版本提示）。**内部 tag / 函数名 / 脚本名 / 文档路径一律不动**（玩家看不到，改了只会让 39 个文件、70 处注释漂移）。旧纸名按用户要求**不兼容**：放框里保持原样、不吞纸；历史 D 记录里的"探照灯"是内部类型名，不重写。验证方法：RCON `summon item_frame … {Facing:1b,Item:{id:"minecraft:paper",count:1,components:{"minecraft:custom_name":"…"}}}`（**记得先 forceload，且框要贴实心方块，否则 `Block-attached entity at invalid position` 会把它丢掉**），等 2 秒查框/实体；回收用 `execute as <玩家> at <灯罩> run function airport:take_lamp_corner` + `clear <玩家> paper[custom_name="光束灯"] 0` 数数量。证据 `docs/evidence/2026-12-11-searchlight-rename.md`。
59. **左键检测只能靠客户端模组（2026-12-11 结论）**：数据包能看见的交互只有**右键**（`minecraft:player_interacted_with_entity`，回收/开关在用）；左键是 `ATTACK` → `entity.hurt()`，`interaction` 没有血量、`hurt` 返回 false，**原版没有"玩家攻击实体"的触发器**。可受伤命中盒 / 可破坏方块能模拟左键，但会给干净的展示实体灯加杂物（击退、受击音效、可被误伤、占方块），**已决定不做**。所以"复制/粘贴工具"是**客户端模组层功能**（用户已确认：没装模组看不到光柱/面板，这功能本来就没意义）；服务端只按 `/trigger` 执行。
60. **复制/粘贴（D65 已实现，数据包 26.32.0 + 客户端 26.12.22；D71 扩 13 档）**：`MultiPlayerGameMode#attack` **按住左键会每 tick 调**，必须"本次按下只处理一次 + 每 tick 松开重置"去抖，否则按住会连续粘贴；客户端认灯用命中实体的 `blockPosition` 反查同格 `block_display` 灯罩（瞄准底座/灯鼓/后盖都算），**不要按半径扫邻居**（相邻灯只隔 1 格）。绝对朝向/电源各用**独立 objective**（`airport.dir` 1..16 / `airport.power` 1/2）：都塞进 `airport.ui` 会在同一 tick 被后一条覆盖；俯仰旧/小用 `airport.ui 10..16`（7 档 ±45°），大灯用 `airport.ui 17..29`（13 档 ±90°）；张角/射程必须**先 fov 后 range**。工具判定 `custom_name` 要同时兼容文本组件与字符串 JSON（命令/存档可能给整串 JSON）。
61. **大光束灯移动头（D70 已实现，数据包 26.36.0 + 客户端 26.12.25；D71 俯仰 13 档；D73 17 件分层配色）**：大灯 17 件（D73 起：灰底座+浅灰顶缘+铁色提手、铁灰 U 型支架+灰色转轴盖、黑灯箱+浅灰后盖+灰前框+白玻璃灯罩+白衬板，顶部不贴浅灰盖板），旋转组必须分开——底座/顶缘/提手是 `mount`（地面不转、吊装随整个安装绕朝向轴翻 180°，**不能只镜像件心**，否则非正方形底座/提手会出格）；U 型支架/转轴盖 `pan` 只随水平；灯箱/后盖/前框/灯罩/衬板 `head` 随水平+俯仰。**26.37.0 起俯仰按尺寸分派：大灯 13 档 −90..+90 每 15°（动作号 17..29），旧/小 7 档 −45..+45 每 15°（动作号 10..16）；旧动作号 10..16 对大灯仍映射旧 7 角度（动作 11→m60），新 13 档走 17..29**；面板/复制器必须按底座箱尺寸选档位/动作基址。客户端识别大灯 = **白染色玻璃（兼容旧白混凝土）+ 1.3×**（只认 1.3，避免误认其它白灯）；灯罩 scale 保持 `[0.40625,0.40625,0.08125]`，大灯锥面顶点后缩 `0.32×1.3`（旧/小 `0.5×模型缩放`），落进灯箱体避免背面露光源。地板/吊装/16 向/±90° 必须全在 0..1 格内（`gen_searchlight.py --check`）；大灯地面最大包围盒约 0.966×0.998×0.966（吊装同尺寸，顶部贴格顶）；灯箱体 y 0.32..0.82、z 0.29..0.83 + 浅灰后盖到 z 0.85，灯臂顶 y=0.70，前框 z 0.15..0.29，下方缝 0.11；灯箱抬高 0.02、横梁顶 0.21，前后各突出 0.10，后盖为浅灰独立件、顶部不贴浅灰盖板（用户 D73 确认）、灯箱与前后框同高（无单侧台阶）；实测 17 个 `block_display`（底座按来源框两路条件只命中一路）+ 1 个交互箱；`/trigger airport.ui 16` 也验过落到 `p90`（旧动作）；新动作 17..29 见 D71。灯罩是半透明方块，`block_display` 的 `brightness` 仍按开/关写 15/2。
62. **26 号激光灯（D80 外观定稿，数据包 26.46.0 + 客户端 26.12.30）**：激光灯是**独立 13 件移动头**（`LASER_PIECES`）：黑色单底板 0.75×0.0625×0.5，枢轴 0.38，**灰色混凝土**灯弓（横梁 0.52×0.05×0.25、臂 0.018×0.37×0.25 @ x=0.249/0.751、**黑色转轴盖** 0.02×0.10×0.14），扁长黑灯箱 0.46×0.22×0.46 @ z=0.51，前脸 4 条挡板围出 0.14² 小孔，小石英灯孔 0.125×0.125×0.0625 @ z=0.29125（前表面比挡板靠后 0.02，内嵌不凸出）；沿用大灯 13 档俯仰、0.65×0.325 箱、面板/共享总线/回收/复制器。客户端识别 **`quartz_block` + 小灯孔 scale**，`BeamState.modelScale` 固定 1.3，`beam.laser()` 用于平行光束/隐藏张角。数据包转换 `airport_kind_search_laser(_ceiling)` + `airport_search_size_large` + `airport_laser`，姿态独立 `search_apply_pose_laser_*`；`search_apply_pose` 先按 `airport_laser` 分派，大灯区域保持普通 17 件。回收/拾取靠 `airport_light_laser` / `airport_light_search`；大灯纸名行保留 `tag=!airport_light_laser`。客户端光束是 **1/16 格宽、无张角的白色方柱**，遮挡用单射线。面板 6 行/480×156；客户端 26.12.30 无需升级。
63. **Vue AOT 界面重挂载与标题宽度（客户端 27.1.1）**：HiOre 26.74.100+26.2 的 AOT 条件组在同一个 `SceneModel` 重新挂载后不会自动填回；重入时 L 面板要经 `Host.setTab` 记录当前页，再对未选中页签按钮 `keyPressed(ENTER,0)` 切走切回，单灯面板用侧栏按钮切换内部 `refreshPulse` 条件两次，最后 `syncPage()`。`label role="title"` 的 AOT 默认测量宽是 `MODAL_OK_W`=60（构造时已省略），CSS 宽度不会重测；单灯页用固定 4 字标题「灯具控制」，灯型放副标题。面板显示时启用 HarmonyOS Sans，关闭/移除恢复 `OreFonts` 快照。证据 `docs/evidence/2027-01-01-lights-ui-redesign.md`。
64. **HiOre 下拉高度与俯仰防抖（客户端 27.1.2）**：`OreDropdown` 弹层高度固定 `items×18+2` 且无滚动，13 档在 512×288 会被裁掉末尾；单灯俯仰改为 `− / 当前角度 / +` 步进器，Host `stepPitch(index,direction)` 按型号 7/13 档夹取、`pitchLabel(index)` 返回角度。俯仰改动走 `tiltDirty` 10 tick 防抖，同档位不重发，关闭面板 `flush()`；快速连点只发最终 `airport.ui`，避免刷命令被踢。Vue AOT 脚本不支持嵌套 Host 调用、一元负号、动态数组下标，步进与标签放 Java Host。证据 `docs/evidence/2027-01-01-pitch-stepper.md`。
65. **淡黄主题与居中数值（客户端 27.1.3）**：`LightsPanelTheme` 只改 `ACCENT_*` / `SECONDARY_*` / 焦点 / 滑条 / 开关等强调色为淡黄色，`SURFACE_*` 深海军蓝底色保持原值。俯仰数字不能靠按钮动态更新（`OreButton.setText` 不 `markDirty`，实测停在旧值）；用模板 `<slot name="pitch-value">` 由 Java 放入 `OreLabel(..., TextAlign.CENTER)`，在 `setPitch` 里 `setText(pitchLabel(index))` 才能居中且实时刷新。证据 `docs/evidence/2027-01-01-yellow-theme-centered-pitch.md`。
66. **模组 logo 与 HiOre 菜单图标（客户端 27.1.4）**：Fabric/PCL 模组图标走 `fabric.mod.json` 的 `"icon": "assets/mcoo_lights/icon.png"`（128×128 PNG；源 SVG 保存于 `assets/mcoo_lights/icon.svg`）。HiOre 切换菜单的 `HiOreScreenRegistry.Entry` 第三参 `icon` 为 null，第四参 `textureIconId` 用 `mcoo_lights:textures/gui/icon.png`（文件放 `assets/mcoo_lights/textures/gui/icon.png`），才会显示菜单行 logo；继续传 `OreIcons.MENU` 会保留三条杠。证据 `docs/evidence/2027-01-01-lights-logo.md`。
67. **单灯面板实时刷新（客户端 27.1.5）**：AOT 的 `ref` 只在构造时取 `defineProps` 初值，`page.sync()` 不会重读 props；需要宿主周期回显的绑定要写 `computed(() => props.host.xxx())`（生成 `syncBindings()` 每次调用 Host getter）。`OreToggle` 的 value 不生成在同步绑定里，外部改动要 Host 用公开 `setOn` 回填；`OreDropdown.select` 会触发 `onSelect`，程序性回填回调需幂等。面板每 10 tick 回读灯罩/共享总线，`beamDirty/lightDirty` 或 10 tick settle 宽限期间不调用 `refreshAt`，避免全局光束缓存与滑条被旧值抢回。证据 `docs/evidence/2027-01-01-panel-live-refresh.md`。
68. **关灯后无法重新开灯（数据包 26.46.1）**：同一个函数里两条顺序 `execute` 不能分别以会变化的状态标签做分支——第一条电源函数移除 off 标签后，第二条会再次匹配并反向执行。切换函数应先用临时 tag 或等价方式锁存“操作前状态”，再互斥调用目标函数，最后清理临时状态；红石锁定的 `return 0` 只结束子函数，外层清理仍要执行。已随 `v26.46.1` 发布；证据 `docs/evidence/2027-01-01-searchlight-toggle-fix.md`。

## 7. 近期改动（26.13 → 26.39）

| 版本 | 内容 |
| :--- | :--- |
| 26.13.0 | 13 号改名机动车信号灯，整灯 1.1→1.0 宽 |
| 26.14.0 | 机动车灯三色循环（绿 10s/黄闪 3s/红 5s，18s） |
| 26.15.0 | 两轴交替 20s：Z 绿 7+黄 3 / X 红 10，反之 |
| 26.16.0 | 机动车灯四边等距：1.0×0.375，四边距/间隙 0.0625 |
| 26.17.0 | 新增 19 号行人灯（竖向双灯、3 件 + 1 全高交互） |
| 26.17.1 | 行人灯相位修正：与同朝向机动车灯同相（原反相错误） |
| 26.18.0 | 行人灯缩小：0.375×0.6875，灯罩 0.25 |
| 26.19.0 | 新增 20 号黄闪警示灯：0.375×0.375 墙面单灯头，1 Hz 常闪 |
| 26.20.0 | 新增 21 号A型区段信号机：矿车占用自动闭塞（背面 48 格） |
| 26.21.0 | 新增 22 号B型区段信号机：三显示（红/黄/绿），本区段红 / 预告段黄 |
| 26.22.0 | 信号系材质区分：21/22 外壳改下界合金块；资源包冻结，只发数据包（D31/D32） |
| 26.22.1 | 信号机检测盒收紧：纵向下 1 上 1、横向左右各 1 格 |
| 26.23.0 | 信号机优先读探测铁轨：紧贴 detector_rail 有车红/无车绿 |
| 26.23.1 | 探测铁轨离轨计时：压轨重置，离轨倒计时，期间再压轨重计 |
| 26.23.2 | 倒计时改为 6s（120 tick） |
| 26.23.3 | B型探测模式两段：前 3s 红、后 3s 黄、归零绿 |
| 26.23.4 | 两盏信号机改名：A型/B型区段信号机；旧名兼容 |
| 26.24.0 | 新增 24 号道口信号灯：横向双红大板、只检测左右 ±48、交替闪 + 警铃（D37） |
| 26.24.1 | 墙面灯点击箱收紧：整格 → 贴合箱 + 灯体深度中心（D38） |
| 26.24.2 | 点击箱改底面锚定：y 给箱底、整箱下移半个箱高（D39） |
| 26.25.0 | 新增 25 号探照灯：地面 16 档朝向 + 15° 仰角，5 件全原版方块；v2 交互 + v3 客户端锥形光束 + 自建无雾管线（D41–D46） |
| 26.26.0 | 探照灯 **7 档俯仰 ±45°**（角度标签 `airport_ptilt_*`，112 套姿态，旧标签自动迁移，D47）；**HiOre 六行面板**（开关/转向/俯仰/射程/张角，trigger 协议免 OP，D48）；**射程 10–100 无极、张角 15/30/45/60° 按灯存客户端配置**（`config/mcoo_lights_beam.txt`，默认 50/45，三层半径 1.00/0.88/0.74）；修客户端潜行判定与 `search_pickup` 被误删的命令；**光束配置残留清理**（面板打开校验 + 每 3 秒扫描 64 格内已加载条目、连续 2 次缺失才删，删除即落盘，D49）；**Iris 光影兼容**（光影下自动切原版自发光半透明 RenderType + 跳过阴影 pass，D50） |
| 26.27.0 | 探照灯**吊装**：天花板框（`Facing 0`）放探照灯纸 → 吊装灯（底座贴格顶、灯头朝下，地面/吊装共用 112 套姿态，D54）；客户端 26.12.11–17 另有光柱方块遮挡 / 玻璃透光染色（D52/D53）、L 键面板（D55）、光束精度 + 射程 100/200（D56）、单灯面板分段按钮（D57）、选中条淡黄 + 张角/射程对调（D58）、HiOre 跨模组切换（D59） |
| 26.28.0 | 探照灯**红石灯联动**（D60，本地构建）：地面灯下方 / 吊装灯上方附着方块放红石灯，亮=强制开+手动锁、亮→灭复位一次、之后手动；新增 `search_redstone_*` + tick 5 tick 轮询 + `search_toggle_at` 红石锁 |
| 26.29.0 | 探照灯**张角/射程全服共享**（D61，本地构建）：0 尺寸 `airport_search_bus` 交互箱 `CustomName` 总线 + `/trigger airport.fov|range` + 宏发布；客户端 26.12.18 只读、删除本地文件；回收连带删总线（105 文件 93009 字节，SHA-1 `91497ddd`） |
| 26.30.0 | 探照灯**光束亮度全服共享**（D63，本地构建）：第二条 0 尺寸总线 `airport_search_bus_light`（`mcoo_beam_light <百分比>`）+ `/trigger airport.beamlight`，面板第七行「亮度」无极滑条 10–150%；客户端 26.12.20 合并两条总线、`apexAlpha × 亮度/100`（109 文件 95426 字节，SHA-1 `bf8760b2`） |
| 26.31.0 | 25 号**改名「光束灯」**（D64，本地构建）：只改外部可见名（纸名 / 面板文案），旧纸名「探照灯」不再转换；内部 `search` 命名不动（109 文件 95461 字节，SHA-1 `3c52506b`） |
| 26.32.0 | 新增**灯光参数复制器**（D65，已随 `v26.32.0` 发布）：客户端 26.12.22 的 `attack` mixin + 数据包 `airport.dir`（绝对朝向 1..16）/ `airport.power`（1 开 / 2 关）两条 trigger + 16 个 `search_set_dir_N_lens` + 复用 `search_power_*_at`；复制/粘贴六字段、只发差异、剪贴板内存（129 文件 105602 字节，SHA-1 `e61b62a4`） |
| 26.33.0 | 新增 **EMP 清理雪球**（D67，已发布 `v26.33.0`）：管理员（`airport_cleaner` 标签）投出改名 `EMP` 的雪球，碎后落点 32 格内删除本模组全部灯光实体（含旧信号灯/老点击箱/总线），不返还（133 文件 107872 字节，SHA-1 `242445b6`） |
| 26.34.0 | **9/10 号扁平大灯罩加厚 0.5px**（D68，已发布 `v26.34.0`）：灯罩高度 0.03125→0.0625、底面不动、顶面 0.0625→0.09375；4–8 号小灯罩与底板不变（133 文件 107871 字节，SHA-1 `fe2bd23b`） |
| 26.35.0 | **25 号光束灯三尺寸**（D69，本地构建）：旧 `光束灯` 1.0× 保留；新增 `小光束灯` 0.5×、`大光束灯` 1.3×；模型与底座箱整体缩放、三套姿态表、旧纸名/新纸名并存（141 文件 149763 字节，SHA-1 `e050ab41`） |
| 26.36.0 | **大光束灯移动头**（D70，本地构建）：大灯改 12 件移动头模型（黑壳/白染色玻璃灯罩/前框四条、窄 U 型支架），俯仰 −90°..+90° 每 30°；旧/小灯仍 5 件旧模型 ±45°（141 文件 163852 字节，SHA-1 `8d3f6b5e`） |
| 26.37.0 | **大灯俯仰 13 档**（D71，已随 `v26.38.0` 发布）：每 15° −90..+90；面板大灯 13 段 480×180，新动作 17..29，旧 7 档动作 10..16 对大灯映射旧角度；客户端 26.12.26（154 文件 192118 字节，SHA-1 `a50fc7c1`） |
| 26.38.0 | **大光束灯 17 件分层配色**（D73，已发布 `v26.38.0`）：灰底座/浅灰顶缘/铁色提手 + 铁灰灯弓/转轴盖 + 黑灯箱/浅灰后盖/灰前框/白玻璃灯罩/白衬板；客户端 26.12.27 不变（154 文件 210020 字节，SHA-1 `5cefe39e`） |
| 26.40.0 | **激光灯白色平行光**（D74，本地构建）：复用大灯 17 件移动头 / 白石英灯罩、地面+吊装、16 向×13 俯仰、面板 6 行无张角；客户端 26.12.29 白色 1 像素平行光束（156 文件 212163 字节，SHA-1 `17f61cfb`） |
| 26.41.0 | **激光灯外观改版**（D75，本地构建）：独立 13 件扁灯箱/细灯弓/小石英灯孔；地面+吊装、16×13、面板 6 行无张角、回收/共享总线不变；客户端 26.12.30 识别新灯孔（158 文件 253772 字节，SHA-1 `2e381f4f`） |
| 26.42.0 | **激光灯底座/灯弓再简化**（D76，本地构建）：黑色单底板、灯弓降矮变细（10 件）；独立外观/白色 1 像素平行光束/13 档/面板无张角不变；客户端 26.12.30 无需升级（158 文件 252822 字节，SHA-1 `c7714225`） |
| 26.43.0 | **激光灯灯弓改灰色混凝土**（D77，本地构建）：铁块→gray_concrete，几何/外观/客户端不变（158 文件 252828 字节，SHA-1 `6ac316ae`） |
| 26.44.0 | **激光灯灯弓厚度恢复/宽度收窄**（D78，本地构建）：横梁 0.566→0.52、厚 0.05，臂厚 0.018、转轴盖恢复；客户端 26.12.30 不变（158 文件 252655 字节，SHA-1 `47bfe080`） |
| 26.45.0 | **激光灯加长灯箱/内嵌灯孔/灯弓前后宽 4px**（D79，本地构建）：body 0.46×0.22×0.46，前脸 4 挡板+内嵌灯孔，yoke Z=0.25，件数 10→13；客户端 26.12.30 不变（158 文件 270193 字节，SHA-1 `9688045e`） |
| 26.46.0 | **激光灯转轴盖改黑色**（D80，简单替换，本地构建）：gray_concrete→black_concrete；几何/客户端不变（158 文件 270196 字节，SHA-1 `228ccdf4`） |
| 26.46.1 | **修复光束灯关灯后无法重新开灯**（D86，已发布 `v26.46.1`）：`search_toggle_at` 用临时 tag 锁存切换前状态，互斥调用电源函数；同 Release 附客户端 27.1.5 单灯面板实时刷新（158 文件 270346 字节，SHA-1 `d0aaea60`） |

> 客户端模组版本独立于数据包：26.12.9 = 首版（PAPI 每帧着色），26.12.10 = HiOre 版本硬性检查（D51），26.12.11 = 光柱方块遮挡（D52），26.12.12 = 玻璃透光/染色（D53），26.12.13 = L 键客户端渲染面板（D55），26.12.14 = 光束精度六档 + 默认射程 100 / 上限 200（D56），26.12.15 = 单灯面板俯仰/张角改分段按钮（D57），26.12.16 = 选中条淡黄 + 单灯面板张角/射程对调（D58），26.12.17 = HiOre 跨模组切换 + 设置/关于页（D59，已发布），26.12.18 = 张角/射程全服共享（D61，本地构建），26.12.19 = 面板去掉张角/射程注释行（D62，本地构建），26.12.20 = 光束亮度全服共享（D63，本地构建），26.12.21 = 改名「光束灯」UI 文案（D64，本地构建），**26.12.22 = 灯光参数复制器（D65，本地构建）**，**26.12.24 = 光束灯三尺寸（D69，本地构建）**，**26.12.25 = 大光束灯移动头（D70，本地构建）**，**26.12.26 = 大灯 13 档俯仰/面板 13 段（D71，本地构建）**，**26.12.27 = 单灯面板只对光束灯家族打开（D72，本地构建）**，**26.12.28 = 26 号激光灯细光束初版（D74）、26.12.29 = 激光灯改大灯移动头（D74）、26.12.30 = 激光灯独立外观（D75，本地构建）、26.12.31 = issue #1 客户端规则重构（已发布 `v26.12.31`）、26.12.32 = HiOre 2.0 Vue AOT UI 首版（D81，本地构建）、27.1.1 = UI 视觉重塑（D82，本地构建）、27.1.2 = 俯仰步进器 + 10 tick 防抖（D83，本地构建）、27.1.3 = 淡黄色主题 + 俯仰数值居中（D84，本地构建）、27.1.4 = 模组 logo + HiOre 菜单图标（D85，已发布 `v27.1.4`）、27.1.5 = 单灯面板实时刷新（已随 `v26.46.1` 发布）**。

## 8. 新会话开场提示（可直接粘）

模板单独放在 [`docs/NEW-SESSION-PROMPT.md`](NEW-SESSION-PROMPT.md)。每次开新会话复制“通用版”并把最后一行换成新需求即可；
当前版本、测试服、客户端等状态从本文件 §0–§3 和 `python tools/brief.py` 读取，不需要再把状态粘进对话。

## 9. 工作偏好

- 中文回复、结论先行、直接动手；视觉参数会反复迭代，改完列「当前数值 + 可调旋钮」。
- 每轮：跑校验 → 同步测试服 + `reload` → 更新文档（PLAN/REQUIREMENTS/DISPLAY-RENDERING）→ 本地 commit；**推送 / Release 需用户明确指示**（`v26.27.0` / `v26.12.17` 已按授权发布）。
- 同一轮微调共用同一个版本号，定稿再重出 dist。
