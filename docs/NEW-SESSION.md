# docs/NEW-SESSION.md — 新会话交接

> **用途**：换会话/换人接手时先读这一页，再按下面"先读什么"的顺序补上下文。
> **维护规则**：每次会话结束（或阶段收尾）原地覆写本文件，只保留"当前有效"的信息；历史过程看 `PLAN.md` 与 `docs/evidence/`。
> **最后更新**：2026-12-08（**26.18.0 人行横道信号灯缩小完成**；公路灯光继续，等用户下一盏规格）

---

## 0. 一句话现状

**26.18.0 已落地**：新增 **19 号 `人行横道信号灯`**（26.17.0）——墙面竖向双灯（上红下绿）；26.17.1 修正相位为与同朝向机动车灯**同相**；26.18.0 缩小到 **外壳 0.375 × 0.6875、灯罩 0.25（与机动车灯罩同大）**、四边距 0.0625。机动车绿/黄时行人绿 7s + 绿闪 3s；机动车红时行人红（行人横穿的是垂直方向道路），共用 20s 时钟。四朝向、双相位/绿闪、同轴同色、普通回收、边界全绿。
**公路灯光继续**：机动车灯已定稿，行人灯已落地并修正/缩小，下一盏由用户给。航空灯 T1 的人眼观感 + 关资源包复看仍未做。

## 1. 先读什么

1. `AGENTS.md` —— 12 条铁律，最高优先级；
2. `PLAN.md` —— 当前阶段、任务卡 T1–T5、待办（含 deferred 的"夜间/雨天自动亮灯"）；
3. `REQUIREMENTS.md` §3（灯具规格 1–19）/ §6（档位表）/ §7（D1–D26）/ §8（验收标准）；
4. 涉及变换/新灯型：`docs/DISPLAY-RENDERING.md`（§4 案例：信号灯 / 机场灯 / 端灯 / PAPI / 警戒灯 / 翼排 / 障碍 / 坪灯 / 行人灯）；
5. 最近一次验收细节：`docs/evidence/2026-12-08-pedestrian-resize.md`（26.18.0 缩小）；历史见 `docs/evidence/2026-12-08-pedestrian-phase-fix.md`、`docs/evidence/2026-12-08-pedestrian-signal.md`、`docs/evidence/2026-12-08-signal-margins.md`、`docs/evidence/2026-12-08-t1-acceptance.md`。

## 2. 仓库状态（2026-12-08 收尾时）

| 项 | 值 |
| :--- | :--- |
| 版本 | `26.18.0`（唯一事实源 `VERSION`） |
| 工作区 | 干净（全部已提交） |
| 与远程 | 本地领先 `origin/main` **38** 个提交，**未推送**（推送必须用户明确说"推"） |
| 产物 | `dist/Mcoo-Lights-addition-26.18.0-{datapack,resourcepack}.zip`，资源包 SHA-1 见 `docs/DEPLOY.md` |
| 灯具 | 1–19 号；实体数（含交互箱）：立式 4、扁平 3、端灯 5、PAPI 12、**信号灯 5**、警戒 6、翼排 4、障碍 4、坪灯 3、**行人灯 4** |

### 2.1 这一轮改了什么（26.4.0 → 26.18.0）

| 版本 | 内容 |
| :--- | :--- |
| 26.4.0 | 信号灯改混合方案（原版方块结构 + CMD 玻璃罩） |
| 26.5.0 | 信号灯红灯罩改 `red_concrete`，整灯零资源包 |
| 26.6.0 | 1–10 号机场灯改原版方块（立式 3 + 扁平 7），释放 10 个档位 |
| 26.7.0 | 跑道端灯改原版方块（长条 + 2 绿 1 红灯罩，四朝向逐元素生成） |
| 26.8.0 | PAPI 改原版方块（7 块灯体 + 4 个混凝土灯头）；**13/13 零资源包、档位全清** |
| 26.8.1 | 修 PAPI 灯头回归；生成器改为可反复 `--write` |
| 26.9.0 | 新增 **14 号跑道警戒灯** |
| 26.9.1 | 修"回收不还纸"（端灯/PAPI 灯罩漏标签）；`build.py` 加回收标签校验 |
| 26.10.0 | 警戒灯压扁到 0.0625 高 + 两个黄灯头交替闪（`guard_blink`） |
| 26.11.0 | 新增 **15 翼排 / 16 障碍 / 17 直升机坪**（`gen_extra_lamps.py` 独占区域） |
| 26.12.0 | 17 号改名**绿色直升机坪灯**；新增 **18 白色直升机坪灯** |
| 26.13.0 | 13 号改名 **机动车信号灯**（原公路-机动车灯红）；整灯 1.1 → **1.0 格宽**，交互箱 1.2 → 1.0；四朝向/回收/旧名不转/天花板/相邻隔离实机通过 |
| 26.14.0 | 信号灯**三色循环**：红/黄/绿三色灯罩（左→右）+ `vehicle_signal_cycle`；绿 10s → 黄闪 3s → 红 5s，18s 周期；五相位亮度实机通过 |
| 26.15.0 | 信号灯**两轴交替 20s**：X 轴（Facing 4/5）/ Z 轴（Facing 2/3）反相，绿 7s + 黄闪 3s + 红 10s；七相位 + 轴向标签实机通过 |
| 26.16.0 | 信号灯**四边等距**：外壳 1.0 × 0.45 → **1.0 × 0.375**，灯罩中心 0.15/0.50/0.85 → 0.1875/0.50/0.8125；四边距/灯罩间隙统一 0.0625（1px） |
| 26.17.0 | 新增 **19 号人行横道信号灯**：竖向双灯（上红下绿），0.5×0.9375，3 件 + 1 全高交互；共用 `signal_clock` 20s 时钟；双相位/绿闪/回收/边界全过 |
| 26.17.1 | 修正行人灯相位：与同朝向机动车灯**同相**（原反相错误）；Z 绿 0..27/闪 28..39/红 40..79，X 红 0..39/绿 40..67/闪 68..79；同轴同色实机通过 |
| 26.18.0 | 行人灯**缩小**：外壳 0.5×0.9375 → **0.375×0.6875**，灯罩 0.375 → **0.25**（与机动车灯罩同大）；四边距仍 0.0625，相位/回收/交互不变 |

### 2.2 资源包的现状（待决策）

数据包完全不引用资源包；资源包只剩 49 个文件 / 63.6 KB 退役模型。
按铁律二仍两个 zip 一起发；**是否停止发布资源包 / 改单端发布**仍是待决策项（动 D9 + 基线表 + `DEPLOY.md`）。

## 3. 当前任务（优先级从高到低）

1. **T1 收尾（人眼两项）** —— ① 沿验收场走一圈看 19 种灯外观；② 关掉资源包复看（预期无变化）。
   验收场仍在：**x=300…402、z=300、y=100**（18 盏一字排开，地板 y=99）；行人灯在 **x=374、z=300**（372 机动车灯旁边）。
2. **T2 发布 26.18.0** —— 包已出好；`git tag v26.18.0` + Release 文案（推送等用户点头）。
3. **公路灯光（当前主线，用户已解冻）** —— 机动车灯已定稿（两轴 20s + 等距），行人灯已落地；下一盏由用户给规格。
   沿用「件表 → `proto_signal_block.py` / `gen_pedestrian.py` / `gen_*.py` → `--write` → `check_transforms.py` / `build.py` → 测试服 → 文档 + `F+1`」。
4. **夜间/雨天自动亮灯（deferred）** —— 用户说"先不做、常亮、以后再说"；方案与实测见
   `docs/evidence/2026-12-08-light-weather-probe.md`（`light ≤ 7 OR raining`，注意与闪烁的 merge 冲突）。
5. **机动车信号灯（13 号）** —— 已定稿；26.13.0 改名 + 1.0 宽、26.14.0 三色循环、26.15.0 两轴交替 20s、26.16.0 四边等距完成。
6. **人行横道信号灯（19 号）** —— 26.17.0 完成；26.17.1 修正相位：与同朝向机动车灯**同相**（原反相错误）；26.18.0 缩小到 0.375×0.6875、灯罩 0.25，共用 20s 时钟。
7. **PAPI 模组契约** —— 已完成（模组 26.4.0 联调），除非再改几何。

## 4. 工具（全部在 `tools/`）

> **铁律**：改几何只改生成器的件表，然后 `--write` 重写 `convert_now.mcfunction`；**不要手改数据包里的数值**。

| 脚本 | 用途 |
| :--- | :--- |
| `gen_airport_lamps.py` | 1–10 号机场灯（立式 3 + 扁平 7） |
| `gen_end_lamp.py` | 跑道端灯（11）：逐元素读 `end_lens_r*.json` |
| `gen_papi.py` | PAPI（12）：灯体 7 件 + 灯头 4 件 |
| `gen_guard.py` | 跑道警戒灯（14）：四朝向绕方块中轴 + 交替闪标签 |
| `gen_extra_lamps.py` | 15–18 号（翼排 / 障碍 / 坪灯绿白）：自管 `convert_now` 底部一段区域 |
| `proto_signal_block.py` / `check_transforms.py` | 机动车信号灯三色/轴向/等距生成与独立校验（4 件 × 4 朝向；四边距/间隙 0.0625） |
| `gen_pedestrian.py` | 人行横道信号灯（19）：竖向双灯、四朝向、四边距 0.0625、全高交互箱 |
| `signal_clock.mcfunction` | 机动车 + 行人共用时钟：`#vs` 0..79（20s），每 5 tick 推一格 |
| `vehicle_signal_cycle.mcfunction` | 机动车两轴交替：Z 绿7+黄3/红10，X 红10/绿7+黄3 |
| `pedestrian_signal_cycle.mcfunction` | 行人灯反相：Z 红/绿7+绿闪3，X 绿7+绿闪3/红 |
| `build.py` | 校验 JSON / pack_format / 函数引用 / **回收标签** / **data merge 目标** → 出包 → 打印 SHA-1 |

```powershell
python tools\build.py                 # 全部校验 + 出包
python tools\gen_extra_lamps.py --check   # 只自检（其余生成器同）
```

## 5. 测试服（独立进程，**保持运行**）

| 项 | 值 |
| :--- | :--- |
| 目录 | `E:\Minecraft\PCL\airport-test-server` |
| Java | `C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe`（Java 25） |
| 端口 | 25566；RCON 25575 / 密码 `test` |
| 世界 | `world-clean` |
| 数据包 | 解包目录装在 `world-clean\datapacks\Mcoo-Lights-addition` |
| 现场 | 18 盏验收灯仍在（见 §3.1）；`forceload` 保留 280 280 440 340 |

```powershell
cd E:\Minecraft\PCL\airport-test-server
python sync_pack.py          # 仓库 datapack/ → 服务器
python rcon.py "reload"      # 热重载
```

重启电脑后拉起：

```powershell
Start-Process -FilePath "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe" `
  -ArgumentList '-Xmx2G','-jar','fabric-server-launch.jar','nogui' `
  -WorkingDirectory 'E:\Minecraft\PCL\airport-test-server' -WindowStyle Hidden
```

**测试脚本**（不属于仓库，可复用）：`acceptance_t1.py`（18 盏布置+件数）、`acceptance_pickup*.py`（回收还纸）、
`acceptance_adjacent*.py`（相邻隔离）、`acceptance_rot.py`（四朝向）、`acceptance_ceiling.py`（天花板保护）。

## 6. 已知坑（都踩过，别再踩）

1. **PAPI 灯头 transformation 有两处写入**：`convert_now`（召唤）+ `papi_head_update`（每 5 tick merge）；改几何必须两处同改。
2. **`execute positioned <整数>` 会做块中心校正**（`420` → `420.5`）；要精确点写小数（`420.0`）。测试计数因此错过一次。
3. **`execute as <玩家>` 不带位置/朝向**：RCON 里跑 `take_lamp` 必须 `as @s at @s` 才有正确的视线射线；游戏内右键由 advancement 触发天然带位置。
4. `pack.mcmeta` 等 UTF-8 文件**不要**用 PowerShell `Get-Content/Set-Content`；PowerShell 传参会吃掉命令里的双引号，带引号命令写进 `.txt` 用 `rcon.py --file`。
5. 发版前四处一致：`VERSION` / 两个 `pack.mcmeta` 描述 / dist 文件名 / `DEPLOY.md` 示例；**改描述会改资源包 SHA-1**，要同步 DEPLOY。
6. 回收半径：普通灯 **0.2**、信号灯 **0.1**，都在方块角；信号灯结构件不能带 `airport_lamp` 标签。26.13.0 起信号灯正好 1.0 格宽、在本格内，但半径仍不放大。
7. 灯罩全亮靠实体 `brightness:{block:15,sky:15}`（渲染，不照明）；灯体不设 brightness。
8. **测试服空服 60 秒暂停 tick**：无人在线时 RCON 放框不会自动转换，要么玩家进服、要么手动 `function airport:tick`。
9. **标签两类**：谓词看展示框（`airport_kind_*`/`airport_rot_*`/`airport_src_*`）；回收看**灯罩实体**（`airport_light_*`）。写错会"灯头不召唤"或"回收不还纸"；`build.py` 已校验后者。
10. **`data merge entity` 只接受单个实体**：必须 `as @e[...] run data merge entity @s`；否则整段函数解析失败（`Unknown function`）。
11. **信号灯显示实体不带 `airport_lamp`**：清理测试场要额外 kill `airport_signal_v1`，否则会一层层叠。
12. 生成器任意顺序反复 `--write` 都是 no-op；15–18 号由 `gen_extra_lamps.py` 独占 `# ---- 扩展灯 …` 段，19 号由 `gen_pedestrian.py` 独占 `# ---- 人行横道信号灯 …` 段（插在机动车灯段之前）。
13. 纸名是**外部契约**：26.12.0 改过名（`直升机坪灯` → `绿色直升机坪灯`），26.13.0 又把 `公路-机动车灯红` 改成 `机动车信号灯`；旧纸都不再转换。
14. 展示台 10 个手工旧灯罩无种类标签，回收只还框，属道具残留。
15. **信号灯两轴交替**：Facing 2/3 = Z 轴（`airport_sig_axis_z`），Facing 4/5 = X 轴（`airport_sig_axis_x`），两轴反相；26.14.0 及更早摆下的旧灯没有轴向标签，26.15.0 后只会变暗，需回收重放一次。26.15.0 的灯有轴向标签但仍是旧 0.45 高几何，重放才变 26.16.0 等距版。
16. 测循环相位用 `tick freeze` + `scoreboard players set #vs airport.signal N` + `function airport:vehicle_signal_cycle`，再读两盏灯三色 `brightness`；不用等 20s 真实时间（0..79，1 格 = 0.25s）。
17. `proto_signal_block.py --check` 已断言**四边距与灯罩间隙等宽**（0.0625）；`gen_pedestrian.py --check` 同样断言行人灯四边距/间隙 0.0625。改灯罩尺寸/位置后先跑它们，别靠目测。
18. **行人灯走普通灯回收路径**（0.2 格，不是 `take_signal`）：自带 1.0×1.0 全高交互箱；`convert_now` 的普通 0.5 高小箱已加 `unless tag=airport_kind_pedestrian`，别把这条条件删掉，否则会多出一个够不着上半部分的箱。
19. **`#vs` 只由 `signal_clock` 自增**：`vehicle_signal_cycle` / `pedestrian_signal_cycle` 都只读；tick 每 5 tick 先调 clock，再调两个循环。别在任一循环里再加自增，否则相位会双倍速。
20. 测行人灯相位：`tick freeze` → `scoreboard players set #vs airport.signal N` → `function airport:pedestrian_signal_cycle`，分别读 406（Z 向）和 410（X 向）的 `airport_ped_red/green` 亮度。
21. **行人灯相位语义**：行人面对的方向 = 行人走的方向，横穿的是**垂直方向**道路；同一面墙上应与机动车灯**同相**（车绿人绿、车红行人红），不是反相。26.18.0 已修正；不要按“反相才安全”改回去。

## 7. 工作偏好

- 中文回复、结论先行、直接动手；
- 视觉参数会反复迭代：改完要列出「当前数值 + 还能调哪些旋钮」；
- 每轮改完：跑校验 → 同步测试服 + `reload` → 更新文档（PLAN/REQUIREMENTS/DISPLAY-RENDERING）→ 本地提交（不推送）；
- 同一轮微调共用同一个版本号，定稿再重出 dist。
