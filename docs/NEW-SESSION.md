# docs/NEW-SESSION.md — 新会话交接（一页版）

> **用法**：新会话**只读本文件 §0–§3**，再运行 `python tools/brief.py`；**不要通读** PLAN / REQUIREMENTS / evidence，按 §3 的表选读。
> **维护**：每次会话收尾原地覆写；历史过程看 `PLAN.md` §5 与 `docs/evidence/`。
> **最后更新**：2026-12-08（**26.19.0 黄闪警示灯落地**）

---

## 0. 30 秒简报

- **项目**：MC Java **26.2** 纯原版灯光包（数据包 + 可选资源包）；纸用铁砧改名 → 放进展示框 → 变成**展示实体灯**；右键回收纸 + 原框。不注册任何 registry。
- **规模**：**20 种灯**，全部原版方块、**数据包零资源包引用**；namespace 固定 `airport`；`pack_format` 107 / 88。
- **当前版本**：**26.19.0**（`VERSION` 唯一事实源）。
- **13 号机动车信号灯**：1.0 × 0.375，三色横排，**20s 两轴交替**（Z 绿 7s+黄闪 3s / X 红 10s，反之）。
- **19 号人行横道灯**：0.375 × 0.6875，上红下绿，**与同朝向机动车灯同相**（车绿人绿、车红行人红），共用 20s 时钟。
- **20 号黄闪警示灯**：0.375 × 0.375，黑外壳 + 单黄灯头，**1 秒一闪**（0.5s 亮 / 0.5s 灭），全场同相；墙面四朝向。
- **公路灯光一期收口**：13 机动车 / 19 行人 / 20 黄闪，共 **3 种**；用户 2026-12-08 确认"暂时先这三个"，不再追加（D28）。
- **仓库**：`main` 干净，本地领先 `origin/main`（未推送）；dist 已出，资源包 SHA-1 见 `docs/DEPLOY.md`。
- **测试服**：25566 运行中，数据包已同步；黄闪灯预览 `(440/444/448/452, 100, 340)` 四朝向，行人灯 `(374,100,300)`，机动车灯 `(372,100,300)`。
- **下一步**：T1 剩余 19 种人眼 + 关资源包复看（离线已过）；T2 打 tag `v26.19.0` 发布（推送需用户明说）；下一类灯等用户给方向。

## 1. 现在在哪

| 项 | 值 |
| :--- | :--- |
| 版本 / 分支 | `26.19.0` / `main`（未推送） |
| 工作区 | 干净 |
| 产物 | `dist/Mcoo-Lights-addition-26.19.0-{datapack,resourcepack}.zip` |
| 灯具 | 1–20 号；实体数：立式 4 / 扁平 3 / 端灯 5 / PAPI 12 / 机动车灯 5 / 警戒 6 / 翼排 4 / 障碍 4 / 坪灯 3 / 行人灯 4 / **黄闪灯 3** |
| 已完成 | T1 自动化全绿（18 种基础灯）、机动车灯定稿、行人灯落地并修正/缩小、黄闪灯落地 |
| 未做 | T1 人眼观感、关资源包复看、T2 打 tag/Release、夜间/雨天自动亮灯（deferred）、PAPI 模组侧（已完成，除非改几何） |

## 2. 下一步（优先级）

1. **T1 人眼**：沿验收场 `x=300…402, z=300, y=100` 看 18 盏；行人灯在 `374,300`；黄闪灯在 `(440–452, 100, 340)` 四个朝向；关资源包复看（离线零引用已过，就差人眼）。
2. **T2 发布**：`git tag v26.19.0` + Release（推送必须用户明确说“推”）。
3. **下一类灯**：公路灯一期（3 种）已收口，等用户给新方向/新规格；沿用「件表 → `gen_*.py` → `--write` → `check_transforms.py` / `build.py` → 测试服 → 文档 + `F+1`」。

## 3. 按任务选读（不要通读）

| 任务 | 只读 |
| :--- | :--- |
| 任何任务 | 本文件 §0–§3 + `AGENTS.md`（已自动注入）+ `python tools/brief.py` |
| 改某盏灯几何 | `REQUIREMENTS.md` §3 对应小节 + `docs/DISPLAY-RENDERING.md` §4 对应案例 + 该灯生成器 |
| 改信号灯行为/闪烁 | `vehicle_signal_cycle` / `pedestrian_signal_cycle` / `warning_blink` / `signal_clock` / `tick` + DISPLAY-RENDERING §4、§4.8、§4.9 |
| 改回收 | `take_lamp_*.mcfunction` + REQUIREMENTS §3.4/§3.9/§3.10；`build.py` 会校验回收标签 |
| 新增灯型 | AGENTS 铁律三/四/八 + `gen_pedestrian.py` / `gen_warning.py` / `gen_extra_lamps.py` 模板 + REQUIREMENTS §3/§7 + DISPLAY-RENDERING §2 |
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
python tools\gen_warning.py --check   # 黄闪灯几何/四边距自检
python tools\gen_pedestrian.py --check   # 行人灯几何/四边距自检
python tools\proto_signal_block.py --check   # 机动车灯几何/四边距自检
python tools\check_transforms.py      # 机动车灯 16 条 + 黄闪灯 12 条 summon 独立重算
```

测试服（独立进程，保持运行）：

```powershell
cd E:\Minecraft\PCL\airport-test-server
python sync_pack.py          # 仓库 datapack/ → 服务器
python rcon.py "reload"      # 热重载
python rcon.py "list"        # 玩家/RCON 探活
```

| 项 | 值 |
| :--- | :--- |
| 目录 | `E:\Minecraft\PCL\airport-test-server` |
| Java | `C:\Users\Lenovo\AppData\Roaming\.minecraft\runtime\java-runtime-epsilon\bin\java.exe` |
| 端口 / RCON | 25566 / 25575，密码 `test` |
| 世界 | `world-clean`；数据包解包在 `world-clean\datapacks\Mcoo-Lights-addition` |
| 重启 | `Start-Process -FilePath <java> -ArgumentList '-Xmx2G','-jar','fabric-server-launch.jar','nogui' -WorkingDirectory <目录> -WindowStyle Hidden` |

可复用测试脚本（在测试服目录，不属于仓库）：`acceptance_warning.py`（黄闪灯四朝向/1 Hz 相位/回收/相邻/边界）、`acceptance_pedestrian.py`（行人灯双相位/同轴同色/回收）、`acceptance_signal_width.py`（机动车四朝向/回收/边界）、`acceptance_t1.py`（18 种灯件数）。

## 6. 关键坑（精简版，详细的看 git 历史和 evidence）

1. **几何只改生成器件表**，然后 `--write` 重写 `convert_now`；绝不手改数据包数值。
2. 所有灯具实体召唤在**方块角**；回收半径普通 **0.2**、机动车信号 **0.1**；行人灯 / 黄闪灯走普通 0.2。
3. 交互箱：普通 0.5×0.5；机动车信号 1.0×0.5 + `airport_signal_interact`；行人 / 黄闪 **1.0×1.0** + `airport_ped_interact` / `airport_warn_interact`；普通小箱已用 `unless tag=airport_kind_pedestrian` / `unless tag=airport_kind_warning` 跳过。
4. **`#vs` 只由 `signal_clock` 自增**；`vehicle_signal_cycle` / `pedestrian_signal_cycle` 都只读；tick 每 5 tick 先调 clock 再调两个循环。
5. **行人灯与同朝向机动车灯同相**（车绿人绿、车红行人红）；反相是 26.17.0 的错误，26.17.1 已修，别再改回去。
6. **纸名是外部契约**：旧名不再转换；改尺寸/材质后已摆放的旧灯要**回收重放**才更新。
7. `build.py` 五道校验：JSON/BOM、pack_format、函数引用、回收标签、data merge 目标；提交前必跑。
8. RCON 带引号命令写 `.txt` 用 `rcon.py --file`；**UTF-8 文件不要用 PowerShell Get/Set-Content**（会加 BOM/吃引号）。
9. `execute positioned <整数>` 会做块中心校正（`420`→`420.5`）；测试精确点要写小数。
10. `data merge entity` 只接受单个实体：必须 `as @e[...] run data merge entity @s`。
11. 空服 60 秒暂停 tick；无人在线时手动 `function airport:tick`。
12. 测相位：`tick freeze` → `scoreboard players set #vs airport.signal N` → `function airport:...(cycle)` → 读对应灯罩 `brightness`（0..79，1 格 = 0.25s）。黄闪灯同理用 `#wb airport.warn` 0..3 → `function airport:warning_blink`。
13. **测试服上 `tick step` 在冻结态不推进 tick 函数**（实测 gametime 不变、`#pt` 不动）；验相位用「`function airport:tick` 调 N 次」而不是 `tick step`。
14. 黄闪灯**全场同相**（共用 `#wb`）；要各灯错相得改成按实体记相位，目前不做。

## 7. 近期改动（26.13 → 26.19）

| 版本 | 内容 |
| :--- | :--- |
| 26.13.0 | 13 号改名机动车信号灯，整灯 1.1→1.0 宽 |
| 26.14.0 | 机动车灯三色循环（绿 10s/黄闪 3s/红 5s，18s） |
| 26.15.0 | 两轴交替 20s：Z 绿 7+黄 3 / X 红 10，反之 |
| 26.16.0 | 机动车灯四边等距：1.0×0.375，四边距/间隙 0.0625 |
| 26.17.0 | 新增 19 号行人灯（竖向双灯、3 件 + 1 全高交互） |
| 26.17.1 | 行人灯相位修正：与同朝向机动车灯同相（原反相错误） |
| 26.18.0 | 行人灯缩小：0.375×0.6875，灯罩 0.25（与机动车灯罩同大） |
| 26.19.0 | 新增 20 号黄闪警示灯：0.375×0.375 墙面单灯头，1 Hz 常闪 |

## 8. 新会话开场提示（可直接粘）

> 先只读 `docs/NEW-SESSION.md` 的 §0–§3，再运行 `python tools/brief.py`；不要通读 PLAN/REQUIREMENTS/evidence，按 §3 的表在需要时再读。当前需求：<把你这次要做的事写在这里>。

## 9. 工作偏好

- 中文回复、结论先行、直接动手；视觉参数会反复迭代，改完列「当前数值 + 可调旋钮」。
- 每轮：跑校验 → 同步测试服 + `reload` → 更新文档（PLAN/REQUIREMENTS/DISPLAY-RENDERING）→ 本地 commit（**不推送**）。
- 同一轮微调共用同一个版本号，定稿再重出 dist。
