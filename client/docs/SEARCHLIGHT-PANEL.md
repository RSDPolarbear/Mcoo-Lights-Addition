# 探照灯控制面板（客户端，HiOre）

> 本文是 uclient/u 里"25 号探照灯控制面板"的实现契约：入口、依赖、动作协议、如何给别的灯复用。
> 数据包侧动作函数见 u../../datapack/data/airport/function/ui_*.mcfunctionu；证据见
> u../../docs/evidence/2026-12-09-searchlight-panel.mdu。

## 1. 依赖

| 项 | 说明 |
| :--- | :--- |
| HiOre | 服主的统一 UI 库（客户端模组，LGPL-3.0），umod id = hioreu，本模组在 ufabric.mod.jsonu 里 usuggests: >=26.52.57u（面板用到 uOreBoxu/低层 widget API） |
| 编译 | uclient/build.gradleu 用 ucompileOnly files(<hiore.jar>)u；默认找客户端 mods 目录的 uhiore-*.jaru，可用 u-Phiore_jar=<path>u 覆盖 |
| 运行 | 没装 HiOre 时面板入口自动跳过（uFabricLoader.isModLoaded("hiore")u），右键回到数据包原生交互 |
| class 版本 | HiOre 是 Java 25（class 69），本模组编译到 21（Mixin 上限），所以屏幕类只反射实例化 |

## 2. 打开流程

1. uSearchlightPanelMixinu 注入 uMultiPlayerGameMode.interactu 的 HEAD（客户端右键实体）。
2. 放行的情况：**潜行**（数据包回收）、非探照灯交互箱、没装 HiOre。
3. 否则 uSearchlightUi.open(boxEntityId)u → 反射 uSearchlightPanelScreenu → uMinecraft.setScreenAndShowu，
   并 uInteractionResult.SUCCESSu 取消这次交互（不发交互包，服务端不会同时跑原生动作）。

**交互箱识别**：客户端拿不到实体 Tag，只用同步的碰撞盒尺寸判断——
u0.5×0.25u（底座开关箱）、u0.5×0.5u（灯头转向箱）、u0.375×0.25u（后盖俯仰箱）。
改箱子尺寸时**必须同步** uSearchlightUi.isSearchlightBoxu。

## 3. 面板内容

uSearchlightPanelScreenu **不用 SceneBuilder DSL**，而是低层 widget API：
unew SceneModel(SizeToken.MODAL_W_MD, SizeToken.MODAL_W_SM, OreTokens.DARK, Space.XS, Space.XXS, factories)u
（320×220，公开构造器）+ uHiOreHost.mount(screen, model)u。

| 控件 | 动作 id（u/trigger airport.ui set Nu） |
| :--- | :--- |
| 顶部状态标签 | 读旁边灯罩：uleft_rotationu 的俯仰角 → u当前俯仰：-15°u（滑条拖动时同步刷新） |
| **电源行**：uOreBox(ROW)u 内 左"电源"标签 + 右 uOreToggleu | 1（初始 usetOn(brightness)u：绿 = 开、灰 = 关） |
| **旋转行**：uOreBox(ROW)u 内两个 uOreButtonu，各 ustyle().width(150f)u | 左「逆时针旋转」= 3（−22.5°），右「顺时针旋转」= 2（+22.5°） |
| **俯仰行**：uOreBox(ROW)u 内 左"俯仰"标签 + 右 uOreSlideru（250 宽） | **10..14** = 直接设到第 0..4 档（−30° / −15° / 0° / +15° / +30°） |
| **完成**（uButtonVariant.PRIMARYu，绿色） | 直接 uonClose()u（不走 trigger） |

滑条是 uSliderMode.CONTINUOUSu + 回调里**四舍五入到 5 档**（uround(v*4)u），档位没变就不发命令；
拖动时同步 uslider.setValue(档位/4)u 与顶部标签。面板尺寸 **320×160**（uMODAL_W_MDu × uTAB_WIDTH_LGu）。

> **为什么不用 DSL**（2026-12-09 查作者 wiki + demo 实测）：uSceneBuilderu 的 ubuttonu 只有在它是
> **场景直接子项**时才撑满宽度，放进 urow()u/ugroup()u/ubox(w,h,content)u 都会塌成 ~0 宽
> （26.46.57 / 26.52.60 都试过）。作者自己的 demo 模组（uHiOreComponentShowcaseScreen.buildFooter()u
> / uaddButton()u）也是用低层 uOreBoxu + uOreButton.style().width(...)u 拼行的，本面板照此实现。
> 这条路径需要 **HiOre ≥ 26.52.57**（uOreBoxu 在 26.52.57 才加入）；uSearchlightUiu 会检查版本，
> 更旧的版本不打开面板、右键回退数据包原生交互。

## 4. 动作协议（数据包侧）

- 计分板 uairport.uiu（trigger 类型），由 uload.mcfunctionu 创建，utick.mcfunctionu 每 tick
  uscoreboard players enable @a airport.uiu 并轮询 u@a[scores={airport.ui=1..}]u。
- uui_apply.mcfunctionu 按分数分发到 uui_toggleu / uui_rotateu / uui_rotate_revu /
  uui_pitch_up|level|downu，最后把分数清 0。
- 动作函数取**玩家 4.5 格内最近的探照灯交互箱**，再调用原来的 usearch_*u（与右键交互共用一套逻辑）。
- 新增动作 = 加一个 id + 一个 uui_*.mcfunctionu + 面板加一个按钮；超过 9 个 id 记得同步本文档。

## 5. 给别的灯复用

1. 新建 uSearchlightPanelScreenu 同级的 uXxxPanelScreenu（HiOre scene）+ 一个 uXxxUiu 反射入口；
2. 在自己的 mixin 里判断"点中的交互箱属于这盏灯"（尺寸/位置，客户端可见的字段）；
3. 数据包侧加自己的 trigger 计分板和 uxxx_applyu 分发；
4. 若一个面板要管多种灯，可以按 HiOre 的 PageLayout / tabs 分页，或一个下拉（uchoiceBoxu）切换目标。
