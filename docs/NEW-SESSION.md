# docs/NEW-SESSION.md — 新会话交接

> **用途**：换会话/换人接手时先读这一页，再按下面"先读什么"的顺序补上下文。
> **维护规则**：每次会话结束（或阶段收尾）原地覆写本文件，只保留"当前有效"的信息；历史过程看 `PLAN.md` 与 `docs/evidence/`。
> **最后更新**：2026-12-08（26.12.0「机场助航灯光」阶段性收尾）

---

## 0. 一句话现状

**机场助航灯光阶段性完成**：灯具总数 **18 种**（机场灯 17 + 墙面信号灯 1），全部原版方块拼装，数据包对自定义模型 / `light` 档位 / `barrier` / `structure_void` / `void_air` / `cave_air` 的引用**全部为 0**；用户已确认"先告一段落，明天开始做后续内容"。

## 1. 先读什么

1. `AGENTS.md` —— 12 条铁律，最高优先级；
2. `PLAN.md` —— 当前阶段、任务卡 T1–T5、待办（含 **deferred 的"夜间/雨天自动亮灯"**）；
3. `REQUIREMENTS.md` §3（灯具规格 1–18）/ §6（档位表）/ §7（D1–D19 决策）/ §8（验收标准）；
4. 涉及变换或新灯型时：`docs/DISPLAY-RENDERING.md`（§4 案例：信号灯 / 机场灯 / 端灯 / PAPI / 警戒灯 / 翼排 / 障碍 / 坪灯）。

## 2. 仓库状态（2026-12-08 收尾时）

| 项 | 值 |
| :--- | :--- |
| 版本 | `26.12.0`（唯一事实源 `VERSION`） |
| 工作区 | 干净（全部已提交） |
| 与远程 | 本地领先 `origin/main` 29 个提交，**未推送**（推送必须用户明确说"推"） |
| 产物 | `dist/Mcoo-Lights-addition-26.12.0-{datapack,resourcepack}.zip`，资源包 SHA-1 `43fe91377b0f8660937bd246ed4ad652a900ea6f` |
| 灯具 | 1–18 号，全部零资源包、零档位；实体数：立式 3、扁平 2、端灯 4、PAPI 12、警戒 6、翼排 4、障碍 4、坪灯 3（含交互箱） |

### 2.1 这一轮改了什么（26.4.0 → 26.12.0）

| 版本 | 内容 |
| :--- | :--- |
| 26.4.0 | 信号灯改混合方案（原版方块结构 + CMD 玻璃罩） |
| 26.5.0 | 信号灯红灯罩改 `red_concrete`，整灯零资源包 |
| 26.6.0 | 1–10 号机场灯改原版方块（立式 3 + 扁平 7），释放 10 个档位 |
| 26.7.0 | 跑道端灯改原版方块（长条 + 2 绿 1 红灯罩，四朝向逐元素生成） |
| 26.8.0 | PAPI 改原版方块（7 块灯体 + 4 个混凝土灯头）；**13/13 零资源包、档位全清** |
| 26.8.1 | 修 PAPI 灯头回归：灯头 summon 谓词误含 `airport_papi_i0..i3`；三个生成器改为可反复 `--write` |
| 26.9.0 | 新增 **14 号跑道警戒灯**（黑黄黑警示条 + 灯头，四朝向绕方块中轴） |
| 26.9.1 | 修"回收不还纸"：端灯/PAPI 灯罩漏打 `airport_light_*` 标签；`build.py` 新增回收标签校验 |
| 26.10.0 | 警戒灯压扁（总高 0.0625）+ 两个黄灯头交替闪（`guard_blink`，半周期 0.5s） |
| 26.11.0 | 新增 **15 翼排 / 16 障碍 / 17 直升机坪**（`gen_extra_lamps.py` 管一段独立区域） |
| 26.12.0 | 17 号改名 **绿色直升机坪灯**；新增 **18 白色直升机坪灯**（同几何换灯罩色） |

### 2.2 资源包的现状（待决策）

数据包已完全不引用资源包内容；资源包只剩 49 个文件 / 63.6 KB 的退役模型（`edge_light`、`centerline_body`、`papi_body`、`paper.json` 的 CMD 分派等）。
按铁律二仍两个 zip 一起发；**是否停止发布资源包 / 改单端发布**是待决策项（要动 D9 发布形态 + 基线表 + `DEPLOY.md`）。

## 3. 当前任务（优先级从高到低）

1. **T1 26.12.0 全量验收** —— **18 种灯**逐个放 / 右键回收 / 相邻隔离 / 天花板保护，并**关掉资源包复看**。已探针验过：各灯转换件数与几何、端灯/PAPI/警戒灯/15–18 号回收还纸；**未验**：全部灯的右键回收观感、相邻两格隔离、天花板框、关资源包复看。
2. **T2 发布 26.12.0** —— `python tools/build.py` → `git tag v26.12.0` → Release 文案（推送等用户点头）。
3. **下一步新内容（用户明确"明天开始做后续内容"）** —— 候选见 `PLAN.md` 待办；用户口头提过：停止排灯、跑道入口灯、更多灯型。新灯按 14/15–18 号的流程走（件表 → 生成器 → 校验 → 探针 → 文档）。
4. **夜间/雨天自动亮灯（deferred）** —— 用户说"先不做、常亮、以后再说"。**可行性已实测**，方案与数据在 `docs/evidence/2026-12-08-light-weather-probe.md`，捡起来不用重测。
5. **公路信号灯（13 号）** —— 用户明确"先放放"，冻结不动。
6. **PAPI 模组契约** —— 已完成（模组 26.4.0 联调通过），除非再改几何才需重新交接。

## 4. 工具（全部在 `tools/`）

> **铁律**：改几何只改生成器的件表，然后 `--write` 重写 `convert_now.mcfunction`；**不要手改数据包里的数值**。

| 脚本 | 用途 |
| :--- | :--- |
| `gen_airport_lamps.py` | 1–10 号机场灯（立式 3 + 扁平 7）件表 + `--write` |
| `gen_end_lamp.py` | 跑道端灯（11）：逐元素读 `end_lens_r*.json` + `--write` |
| `gen_papi.py` | PAPI（12）：灯体 7 件（读 `papi_body.json`）+ 灯头 4 件 + `--write` |
| `gen_guard.py` | 跑道警戒灯（14）：警示条 + 双灯头，四朝向绕方块中轴 + `--write` |
| `gen_extra_lamps.py` | 15–18 号（翼排 / 障碍 / 坪灯绿白）：自管 `convert_now` 底部一段区域 + `--write` |
| `proto_signal_block.py` | 信号灯：枢轴式公式 + `--write`；`--at X Y Z --facing N --out 文件` 原地预览 |
| `check_transforms.py` | 解析数据包文本，独立重算信号灯四朝向包围盒 |
| `build.py` | 校验 JSON（含 BOM）/ `pack_format` / 函数引用 / **回收标签** / **data merge 目标** → 出包 → 打印资源包 SHA-1 |

常用：

```powershell
python tools\build.py                 # 全部校验 + 出包
python tools\gen_guard.py --check     # 只自检件表（其余生成器同）
python tools\gen_extra_lamps.py --check
python tools\check_transforms.py
```

## 5. 测试服（用户在里面实测，**保持运行**）

| 项 | 值 |
| :--- | :--- |
| 目录 | `E:\Minecraft\PCL\airport-test-server` |
| Java | `C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe`（Java 25） |
| 端口 | 25566；RCON 25575 / 密码 `test` |
| 世界 | `world-clean` |
| 数据包 | 以**解包目录**装在 `world-clean\datapacks\Mcoo-Lights-addition` |
| 资源包 | 客户端手动安装（`C:\Users\Lenovo\AppData\Roaming\.minecraft\resourcepacks`），服务端不下发 |

更新流程：

```powershell
cd E:\Minecraft\PCL\airport-test-server
python sync_pack.py          # 把仓库 datapack/ 同步到服务器
python rcon.py "reload"      # 热重载
python rcon.py "list"        # 看在线玩家
```

服务器是**独立进程**（不是会话后台任务），换会话/归档不影响；重启电脑后用：

```powershell
Start-Process -FilePath "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe" `
  -ArgumentList '-Xmx2G','-jar','fabric-server-launch.jar','nogui' `
  -WorkingDirectory 'E:\Minecraft\PCL\airport-test-server' -WindowStyle Hidden
```

停止：`python rcon.py "stop"`（正常存档退出）。

展示台：出生点平台 `y=100`，`tag=airport_showcase`（10 种机场灯 + 4 朝向端灯 + 1 台 PAPI）；14–18 号需自己改名放。补给箱 `(-2,100,3)` 里有 10 张灯纸 + 框。

## 6. 已知坑（都踩过，别再踩）

1. **PAPI 灯头 transformation 有两处写入**：`convert_now.mcfunction`（召唤）+ `papi_head_update.mcfunction`（每 5 tick 的 `data merge`）。改几何必须两处同改，否则灯头被覆盖回 `scale 1.6667`。
2. `execute positioned 3 -55 18` 的整数坐标会做**块中心校正**（落到 3.5/18.5）；预览脚本必须再 `align xyz` 才落回方块角（手测回收选择器时也会被它骗）。
3. `pack.mcmeta` 等 UTF-8 文件**不要**用 PowerShell `Get-Content/Set-Content`（会写 BOM 且按 GBK 解码损坏中文），用 Python 或 edit 工具；PowerShell 传参会把命令里的双引号吃掉，带引号的命令**写进 `.txt` 用 `rcon.py --file`** 执行。
4. 发版前四处一致：`VERSION` / 两个 `pack.mcmeta` 描述 / dist 文件名 / `docs/DEPLOY.md` 示例；资源包 SHA-1 变了要同步 DEPLOY（改 `pack.mcmeta` 描述就会变）。
5. 回收半径：普通灯 **0.2 格**、信号灯 **0.1 格**，都在方块角上删；信号灯结构件**不能**带 `airport_lamp` 标签，否则回收同格普通灯时会误删。
6. 灯罩全亮靠实体 NBT `brightness:{block:15,sky:15}`（只影响渲染、不照明）；灯体/底座不设 brightness，跟随环境光。
7. **测试服空服 60 秒会暂停 tick**（`pause-when-empty-seconds=60`）：没人在线时用 RCON 放展示框不会自动转换。要么让玩家进服，要么手动 `function airport:tick`。
8. **生成器 summon 谓词只能看展示框上的标签；回收要用的标签必须写进「召唤出来的实体」的 Tags**：写错会在"灯头不召唤"（26.8.0）或"回收不还纸"（26.9.1）之间二选一地翻车；`build.py` 已校验回收标签。
9. 五个生成器**任意顺序反复 `--write` 都是 no-op**；不要手改 `convert_now.mcfunction` 的数值，也不要手删注释。15–18 号由 `gen_extra_lamps.py` 独占 `# ---- 扩展灯 …` 到 `# ---- 扩展灯结束 ----` 之间那段。
10. **`data merge entity` 只接受单个实体**：写 `@e[...]` 会在解析期让整个函数加载失败（表现为 `Unknown function`），必须 `as @e[...] run data merge entity @s`；`build.py` 已 lint。
11. **闪烁类功能（`guard_blink` / `obstruction_blink`）直接 merge `brightness`**：将来若加"夜间/雨天自动亮灯"，必须把 lit/dark 做成外层门控、闪烁只在 lit 时改亮度，否则两套 merge 互相覆盖。
12. 展示台上还有 **10 个手工命令摆出来的旧灯罩**（只带 `airport_showcase` / `airport_lens`，没有种类标签）：它们不是转换产生的，回收只还框、不还纸，属道具残留，可随时清掉重放。
13. 纸名是**外部契约**：26.12.0 把 `直升机坪灯` 改名为 `绿色直升机坪灯`，旧名字的纸不再转换（未加兼容别名）；以后尽量只改几何、不改名字。

## 7. 工作偏好

- 中文回复、结论先行、直接动手；
- 视觉参数会反复迭代：改完要列出「当前数值 + 还能调哪些旋钮」；
- 每轮改完：跑校验 → 同步测试服 + `reload` → 更新文档（PLAN/REQUIREMENTS/DISPLAY-RENDERING）→ 本地提交（不推送）；
- 同一轮微调可以共用同一个版本号，等定稿再重出 dist。
