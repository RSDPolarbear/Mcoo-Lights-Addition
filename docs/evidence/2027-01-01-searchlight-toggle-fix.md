# 2027-01-01 — 修复光束灯关灯后无法重新开灯（数据包 26.46.1）

## 1. 现象与根因

- 现象：光束灯处于关灯状态（`airport_search_off`）时，右键或客户端面板点「电源」都无法重新开灯；
  开灯→关灯正常。客户端 27.1.5 的实时刷新会在宽限期后按灯罩实际状态回显，因此面板会短暂显示开、
  随后又自动回落为关；这不是客户端引入的问题。
- 根因：数据包 26.46.0 的 `search_toggle_at.mcfunction` 为两条独立 `execute`：
  - 第一条在 `airport_search_off` 存在时调用 `search_power_on_at`，该函数会移除 off 标签；
  - 随后第二条 `execute unless entity @s[tag=airport_search_off]` 立即重新匹配并调用
    `search_power_off_at`，把刚打开的灯又关回去。
- 已用不经客户端的纯 RCON 对照确认；详见上一轮证据
  `docs/evidence/2027-01-01-panel-live-refresh.md` §5。

## 2. 修复

- `datapack/data/airport/function/search_toggle_at.mcfunction`：用临时 tag 锁存切换前的状态：
  ```mcfunction
  tag @s remove airport_search_toggle_was_off
  execute if entity @s[tag=airport_search_off] run tag @s add airport_search_toggle_was_off
  execute if entity @s[tag=airport_search_toggle_was_off] run function airport:search_power_on_at
  execute unless entity @s[tag=airport_search_toggle_was_off] run function airport:search_power_off_at
  tag @s remove airport_search_toggle_was_off
  ```
  - 执行第一条电源函数后 `airport_search_off` 即使被移除，第二条分支读的是临时 tag，不会再次匹配。
  - 临时 tag 在函数末尾清理；红石锁定使电源函数提前 `return 0` 时，外层仍继续清理，不留下状态。
  - 红石灯亮拒绝手动开关、`search_toggle` / `search_toggle_at` 调用链和所有 `airport.ui` 动作号均不变。
- `VERSION` → **26.46.1**（只修 bug，`B+1`）；`datapack/pack.mcmeta` 描述同步为 26.46.1。
- 客户端代码与 `client/VERSION`（27.1.5）不变；`gen_searchlight.py` 不生成该手动函数，无需改生成器。

## 3. 构建与产物

- 命令：`python tools/build.py`
- 结果：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标五道校验通过。
- 产物：`dist/Mcoo-Lights-addition-26.46.1-datapack.zip`
  - 158 文件，270346 字节
  - SHA-1 `d0aaea6059cc700a437de520ff160b8048d2df9d`
  - SHA-256 `74cf24d7e7fe3c3a143002a37d70f8df38d4ed1c52ef0ea98e26b567f690fa9d`
- 测试服 `sync_pack.py` 同步：158 文件一致；客户端保持 27.1.5（SHA-1 `3569ec4d…`）。

## 4. 实机验证

环境：测试服 `E:\Minecraft\PCL\airport-test-server` + 隔离 profile `_test_lights`（客户端 27.1.5），
测试场 `1500 200 300`（大 / 小 / 激光灯三盏，数据包 26.46.1）。

### 4.1 函数级开关循环

- 大灯光束灯罩（`airport_search_head`，数据包函数直接作用于 `@s`）：

  | 步骤 | 灯罩 `brightness` | 关键标签 |
  | :--- | :--- | :--- |
  | 初始 | `{sky:15, block:15}` | 无 `airport_search_off`、无临时 tag |
  | 第 1 次 `search_toggle_at` | `{sky:2, block:2}` | 有 `airport_search_off` |
  | 第 2 次 `search_toggle_at`（修复目标） | `{sky:15, block:15}` | off 标签已移除、无临时 tag |
  | 第 3 次 `search_toggle_at` | `{sky:2, block:2}` | 有 off 标签 |

- 通过交互箱调用 `airport:search_toggle` 同样完成 开→关→开；`search_toggle_at` 的临时 tag
  `airport_search_toggle_was_off` 在每次调用后均不存在。
- 小光束灯与激光灯也分别完成 开→关→开（亮度 15→2→15）；没有型号特判，三个型号共用同一修复。

### 4.2 红石锁定回归

- 红石灯亮、灯当前开：调用 `search_toggle_at` 后亮度保持 `{sky:15, block:15}`，临时 tag 不存在。
- `tick freeze` 下把灯手动置于关并点亮下方红石灯：调用 `search_toggle_at` 后仍保持
  `{sky:2, block:2}` 且保留 `airport_search_off`，证明 `search_power_on_at` 的 `return 0` 路径
  没有破坏分支锁存；函数结束临时 tag 已被清理。
- 恢复平滑石头并 `tick unfreeze` 后再调用 `search_toggle_at`，灯恢复 `{sky:15, block:15}`。

### 4.3 客户端面板端到端（用户报告路径）

- 隔离客户端 27.1.5，右键大光束灯打开面板，初始电源开、俯仰 `0°`、
  `45° / 100 格 / 100%`。点面板「电源」关灯后，开关变为关、背景光束消失；服务端日志
  `Triggered [airport.ui] (set value to 1)`，灯罩亮度 `{sky:2, block:2}` 且带
  `airport_search_off`：

  ![面板关灯](2027-01-01-searchlight-toggle-fix-off.png)

- 再次点面板「电源」开灯：等待超过客户端实时刷新宽限期（约 2.3 秒）后，面板开关保持开、背景光束恢复；
  服务端灯罩亮度 `{sky:15, block:15}`、无 `airport_search_off`，日志再次出现
  `Triggered [airport.ui] (set value to 1)`：

  ![面板关灯后重新开灯](2027-01-01-searchlight-toggle-fix-on.png)

- 客户端实时刷新在宽限期后读回的是灯罩真实开灯状态，没有再把开关回落为关；问题已解决。

## 5. 清理与结论

- 测试场 `1500` 区域 35 个 `block_display` + 3 个 `interaction`、平台与 forceload 已清理；`BeamTest`
  回到出生点附近；隔离测试客户端与测试服已停止；主 PCL 实例未修改。
- 数据包 **26.46.1** 为本地构建，尚未打 tag / 发布 / 推送；数据包最新已发布仍 **v26.46.0**，
  客户端 27.1.5 仍为本地构建、最新已发布仍 **v27.1.4**。
- 后续用户授权发布后，数据包 26.46.1 与可选客户端 27.1.5 已作为 `v26.46.1` 发布，见
  `docs/evidence/2027-01-01-release-26.46.1.md`。
- **结论：修复通过。** 关灯状态可经右键 / 面板重新开灯；开→关→开循环和红石锁定回归均通过。
