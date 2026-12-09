# 2026-12-10 探照灯 7 档俯仰 + 面板六行 + 射程/张角按灯配置（26.26.0）

> 本轮全部是 26.26.0 的迭代（未发版）：俯仰扩到 7 档、面板加射程/张角、按灯存客户端配置、修回收链路。

## 1. 俯仰 7 档（±45°）

- `tools/gen_searchlight.py`：`PITCHES` 5 → 7（−45/−30/−15/0/+15/+30/+45），姿态 16×7 = **112 套**。
- 状态标签从序号改为**按角度命名**（加档位不用重排）：`airport_ptilt_m45/m30/m15/0/p15/p30/p45`。
- `search_migrate_pitch`：旧 5 档 `airport_tilt_0..4` 与更旧 3 档 `airport_pitch_0/1/2` 都迁到角度标签，无标签补 +15°。
- ±45° 时后盖靠近灯头，俯仰箱按「离灯头 ≥0.26」轻推；`python tools/gen_searchlight.py --check` 通过（112 套都在 0..1 格内）。

实机验证（`data get entity @s transformation.left_rotation`）：

| 动作 | 标签 | 四元数 | 角度 |
| :--- | :--- | :--- | :--- |
| 滑条拖到最左 | `airport_ptilt_m45` | `[-0.3826903, 0, 0, 0.92387664]` | −45° |
| 触发 16（+45） | `airport_ptilt_p45` | `[0.3826903, 0, 0, 0.92387664]` | +45° |

## 2. 面板六行（320×160）

新增两行：射程（10..100 格，无极）、张角（15/30/45/60°，外锥全角）。截图 `2026-12-10-searchlight-beam-config-panel.png`（面板显示 `射程：99 格 / 张角：45°`）。

## 3. 射程/张角按灯存（客户端）

- `SearchlightCone`：全局 `beamLength/coneAngleDeg` → `Map<Long, BeamConfig>`（key = `BlockPos.asLong()`）；`BeamState` 带灯的位置；渲染/剔除按本灯配置算远端半径。
- 远端半径 = `tan(张角/2) × (射程 + 0.5)`，三层系数 **1.00 / 0.88 / 0.74**（外层不动、中内层加大，减轻分层感），alpha 0.10 / 0.11 / 0.12。
- 持久化：`config/mcoo_lights_beam.txt`（游戏目录 = 版本文件夹），每行 `x y z 射程 张角`，启动时 `loadConfigs()` 读回。

实机：

```
$ Get-Content ...\26.2-Fabric 0.19.3\config\mcoo_lights_beam.txt
579 -43 272 99.0 45.0
```

把 `(579,-43,272)` 调到 99 格 → 写入文件 → 重启客户端 → 面板仍显示 99 格（截图 `2026-12-10-searchlight-beam-config-panel.png`）。

**已知问题（交接主任务）**：回收灯后条目不删、会堆积；坐标复用会继承旧值。清理方案见 `docs/NEW-SESSION.md` §2 任务 1。

## 4. 回收链路修复（本会话踩的两个坑）

1. **客户端潜行判定**：只写 `isShiftKeyDown()` 会漏判（切换潜行/输入状态），蹲着点灯却弹面板、回收不掉。改为 `isShiftKeyDown() || isCrouching() || pose==CROUCHING`。日志证据：`[01:19:55] 右键探照灯箱 shift=true crouching=true pose=CROUCHING -> 放行（数据包回收）`。
2. **`search_pickup.mcfunction` 被误删命令**：早前用 PowerShell `-like '*[DBG]*'`（`[DBG]` 是字符类，匹配 D/B/G）过滤调试行，把命令全删了，函数只剩注释 → 服务端 `sneaking=true` 但什么都不发生。已恢复（3 条精确删箱 + `search_pickup_at` 锚点调用），并确认 `reload` 无 `Failed to load`。

## 5. 本轮产物

- 数据包：91 文件，SHA-1 `9a15487c3e0c030154b50ed2839bd7865f76941f`（`docs/DEPLOY.md` 已同步）。
- 客户端 jar：`mcoo-lights-client-26.26.0+mc26.2.jar`（已装到实例 `mods\`）。
- 提交：`cb9bcd2`（回收链路）、`95a5d6e`（7 档）、`d0d7e61`（射程/张角滑条）、`6dcc25f`（默认 50/45）、`1031167`（分层）、`a499cfd`（按灯配置）。
