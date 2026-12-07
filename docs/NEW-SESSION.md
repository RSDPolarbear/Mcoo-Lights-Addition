# docs/NEW-SESSION.md — 新会话交接

> **用途**：换会话/换人接手时先读这一页，再按下面"先读什么"的顺序补上下文。
> **维护规则**：每次会话结束（或阶段收尾）原地覆写本文件，只保留"当前有效"的信息；历史过程看 `PLAN.md` 与 `docs/evidence/`。
> **最后更新**：2026-12-08（26.12.0 新增白色直升机坪灯、绿色坪灯改名时）

---

## 0. 一句话现状

14 种灯**全部改成原版方块拼装**，数据包对自定义模型 / `light` 档位 / `barrier` / `structure_void` / `void_air` / `cave_air` 的引用**全部为 0**；PAPI 的多人各自视角由飞行模拟模组 `26.4.0` 接管，已实机联调通过。

## 1. 先读什么

1. `AGENTS.md` —— 12 条铁律，最高优先级；
2. `PLAN.md` —— 当前阶段、任务卡 T1–T5；
3. `REQUIREMENTS.md` §3（灯具规格）/ §6（档位表）/ §7（D 决策）/ §8（验收标准）；
4. 涉及变换或新灯型时：`docs/DISPLAY-RENDERING.md`（§4 三个案例：信号灯 / 机场灯 / 端灯 / PAPI）。

## 2. 仓库状态（2026-12-08 结束时）

| 项 | 值 |
| :--- | :--- |
| 版本 | `26.12.0`（唯一事实源 `VERSION`） |
| 工作区 | 见 `git status`（本轮改动已提交） |
| 与远程 | 本地领先 `origin/main`，**未推送**（推送必须用户明确说"推"） |
| 产物 | `dist/Mcoo-Lights-addition-26.12.0-{datapack,resourcepack}.zip`，资源包 SHA-1 `43fe91377b0f8660937bd246ed4ad652a900ea6f` |

### 2.1 这一轮改了什么（26.4.0 → 26.12.0）

| 版本 | 内容 |
| :--- | :--- |
| 26.4.0 | 信号灯改混合方案（原版方块结构 + CMD 玻璃罩） |
| 26.5.0 | 信号灯红灯罩改 `red_concrete`，整灯零资源包 |
| 26.6.0 | 1–10 号机场灯改原版方块（立式 3 + 扁平 7），释放 10 个档位 |
| 26.7.0 | 跑道端灯改原版方块（长条 + 2 绿 1 红灯罩，四朝向逐元素生成） |
| 26.8.0 | PAPI 改原版方块（7 块灯体 + 4 个混凝土灯头）；**13/13 零资源包、档位全清** |
| 26.8.1 | 修 PAPI 灯头回归：灯头 summon 谓词误含 `airport_papi_i0..i3`，纸放 PAPI 只剩 7 块灯体；三个生成器改为可反复 `--write` |
| 26.9.0 | 新增 **14 号跑道警戒灯**（黑黄黑警示条 + 红/黄灯头，5 件 + 1 交互箱，四朝向绕方块中轴）；回收返还对应纸 |
| 26.9.1 | 修"回收不还纸"：端灯/PAPI 灯罩漏打 `airport_light_*` 标签；`build.py` 新增回收标签校验 |
| 26.10.0 | 警戒灯压扁（总高 0.25→0.0625）+ 红/黄双灯改**两个黄灯头交替闪**（`guard_blink`，半周期 0.5s） |
| 26.11.0 | 新增 **15 跑道入口翼排灯 / 16 障碍灯 / 17 直升机坪灯**（全原版方块，`gen_extra_lamps.py` 管一段独立区域） |
| 26.12.0 | 17 号改名 **绿色直升机坪灯**；新增 **18 白色直升机坪灯**（同几何换灯罩色） |

### 2.2 资源包的现状（待决策）

数据包已完全不引用资源包内容；资源包只剩 49 个文件 / 63.6 KB 的退役模型（`edge_light`、`centerline_body`、`papi_body`、`paper.json` 的 CMD 分派等）。
按铁律二仍两个 zip 一起发；**是否停止发布资源包 / 改单端发布**是待决策项（要动 D9 发布形态 + 基线表 + `DEPLOY.md`）。

## 3. 当前任务（优先级从高到低）

1. **助航灯光继续微调（当前主线）** —— 用户正在调 1–12 号外观，件表驱动；改完跑生成器 + 测试服 `reload` 原地看。
2. **T1 26.12.0 全量验收** —— 14 种灯逐个放 / 右键回收 / 相邻隔离 / 天花板保护，并**关掉资源包复看**（现在 14 种都不该受影响）。转换与件数已探针验过（`docs/evidence/`），端灯/PAPI/警戒灯回收还纸已验，其余灯的回收与隔离仍待实机。
3. **T2 发布** —— `python tools/build.py` → `git tag v26.12.0` → Release 文案（推送等用户点头）。
4. **公路信号灯（13 号）** —— 用户明确说"先放放"，冻结不动。
5. **PAPI 模组契约** —— 已完成（模组 26.4.0 联调通过），除非再改几何才需要重新交接。

## 4. 工具（全部在 `tools/`）

> **铁律**：改几何只改生成器的件表，然后 `--write` 重写 `convert_now.mcfunction`；**不要手改数据包里的数值**。

| 脚本 | 用途 |
| :--- | :--- |
| `gen_airport_lamps.py` | 1–10 号机场灯（立式 3 + 扁平 7）件表 + `--write` |
| `gen_end_lamp.py` | 跑道端灯：逐元素读 `end_lens_r*.json` + `--write`（可重复执行） |
| `gen_papi.py` | PAPI：灯体 7 件（读 `papi_body.json`）+ 灯头 4 件 + `--write` |
| `gen_guard.py` | 跑道警戒灯（14 号）：警示条 + 双灯头，四朝向绕方块中轴旋转 + `--write` |
| `gen_extra_lamps.py` | 15–18 号四盏（翼排 / 障碍 / 直升机坪绿白）：自管 `convert_now` 底部一段区域 + `--write` |
| `proto_signal_block.py` | 信号灯：枢轴式公式 + `--write`；`--at X Y Z --facing N --out 文件` 原地预览 |
| `check_transforms.py` | 解析数据包文本，独立重算信号灯四朝向包围盒 |
| `build.py` | 校验 JSON（含 BOM）/ `pack_format` / 函数引用 → 出 dist 两个 zip → 打印资源包 SHA-1 |

常用：

```powershell
python tools\build.py                 # 全部校验 + 出包
python tools\gen_papi.py --check      # 只自检件表
python tools\gen_guard.py --check     # 只自检件表
python tools\gen_airport_lamps.py --check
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

服务器目前是**独立进程**（不是某个会话的后台任务），所以换会话/归档不影响它；关掉或重启电脑后用下面命令拉起：

```powershell
Start-Process -FilePath "C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe" `
  -ArgumentList '-Xmx2G','-jar','fabric-server-launch.jar','nogui' `
  -WorkingDirectory 'E:\Minecraft\PCL\airport-test-server' -WindowStyle Hidden
```

停止：`python rcon.py "stop"`（会正常存档退出）。

展示台：出生点平台 `y=100`，`tag=airport_showcase`（10 种机场灯 + 4 朝向端灯 + 1 台 PAPI；14 号警戒灯自己改名放），补给箱 `(-2,100,3)` 里有 10 张灯纸 + 框。

## 6. 已知坑（都踩过，别再踩）

1. **PAPI 灯头 transformation 有两处写入**：`convert_now.mcfunction`（召唤）+ `papi_head_update.mcfunction`（每 5 tick 的 `data merge`）。改几何必须两处同改，否则灯头被覆盖回 `scale 1.6667`，4 个大立方体拼成一整块板。
2. `execute positioned 3 -55 18` 的整数坐标会做**块中心校正**（落到 3.5/18.5）；预览脚本必须再 `align xyz` 才落回方块角。
3. `pack.mcmeta` 等 UTF-8 文件**不要**用 PowerShell `Get-Content/Set-Content`（会写 BOM 且按 GBK 解码损坏中文），用 Python 或 edit 工具。
4. 发版前四处一致：`VERSION` / 两个 `pack.mcmeta` 描述 / dist 文件名 / `docs/DEPLOY.md` 示例；资源包 SHA-1 变了要同步 DEPLOY。
5. 回收半径：普通灯 **0.2 格**、信号灯 **0.1 格**，都在方块角上删；信号灯结构件**不能**带 `airport_lamp` 标签，否则回收同格普通灯时会误删。
6. 灯罩全亮靠实体 NBT `brightness:{block:15,sky:15}`（只影响渲染、不照明）；灯体/底座不设 brightness，跟随环境光。
7. **测试服空服 60 秒会暂停 tick**（`server.properties` 的 `pause-when-empty-seconds=60`）：没人在线时用 RCON 放展示框不会自动转换。要么让玩家进服，要么手动 `function airport:tick` 触发一次。（26.8.1 排 PAPI 灯头问题时差点被它骗过去。）
8. **生成器 summon 谓词只能看展示框上的标签；要留给回收用的标签必须写进「召唤出来的实体」的 Tags**：
   - 谓词（`if entity @s[...]`）读的是展示框，`airport_papi_i0..i3` 这类索引标签写在谓词里 → 一个灯头都不召唤（26.8.0 的 PAPI 灯头回归）；
   - 反过来，回收要认的 `airport_light_*` 只写谓词、不写灯罩实体 `Tags` → 灯收走了但**纸不还**（26.9.1 的端灯/PAPI 问题）。
   - `python tools/build.py` 现在校验第二类：`take_lamp_corner` 认的标签必须在 `convert_now` 的 summon `Tags` 里出现，缺了直接构建失败。
9. 五个生成器（`gen_airport_lamps` / `gen_end_lamp` / `gen_papi` / `gen_guard` / `gen_extra_lamps`）现在**任意顺序反复 `--write` 都是 no-op**，改外观可以放心多跑几遍；不要再手改 `convert_now.mcfunction` 里的数值，也不要手删它里面的注释。15–17 号由 `gen_extra_lamps.py` 独占 `# ---- 扩展灯 …` 到 `# ---- 扩展灯结束 ----` 之间那段，其余四个生成器的锚点都在它之前。
10. **`data merge entity` 只接受单个实体**：写 `data merge entity @e[...] {...}` 会在**解析期**让整个函数加载失败（表现为 `Unknown function airport:xxx`），必须写成 `as @e[...] run data merge entity @s {...}`。`build.py` 已加 lint（目标不是 `@s` 直接构建失败）。

## 7. 工作偏好

- 中文回复、结论先行、直接动手；
- 视觉参数会反复迭代：改完要列出「当前数值 + 还能调哪些旋钮」；
- 每轮改完：跑校验 → 同步测试服 → 更新文档（PLAN/REQUIREMENTS/DISPLAY-RENDERING）→ 本地提交（不推送）。
