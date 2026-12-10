# 2026-12-10 探照灯红石灯联动（数据包 26.28.0，D60）

## 1. 需求与语义

用户方案：探照灯只有地面/吊装两种安装方式，附着方块明确（地面灯=下方方块，吊装灯=上方方块）。
**固定把附着方块做成红石灯**，数据包读红石灯的 `lit` 状态同步：

- 红石灯**亮** → 探照灯强制开；此时玩家**不能手动关**；
- 红石灯**亮 → 灭** → 探照灯强制关一次；
- 之后红石灯保持灭 = **手动模式**，玩家可自由开关；
- 附着方块不是红石灯 → 完全保持原来的手动模式（老存档不受影响）。

这是“边沿复位”语义，不是“红石灯灭就持续强制关”，否则玩家在灭灯后手动开灯会被下一轮轮询立刻关掉。

## 2. 实现

| 文件 | 作用 |
| :--- | :--- |
| `search_redstone_update.mcfunction` | 每 5 tick 遍历 `@e[tag=airport_search_head]`，逐个调 `search_redstone_at` |
| `search_redstone_at.mcfunction` | 地面灯查 `~ ~-1 ~`、吊装灯查 `~ ~1 ~` 的 `redstone_lamp`；亮/灭分别调 on/off；不是红石灯调 none |
| `search_redstone_on.mcfunction` | 加 `airport_search_redstone` + `airport_search_redstone_init`、去 `airport_search_off`、brightness 15 |
| `search_redstone_off.mcfunction` | 首次看到红石灯 → 初始化关；之前亮过 → 亮→灭复位一次；已初始化且未亮过 → 手动模式不动 |
| `search_redstone_force_off.mcfunction` | 强制 `airport_search_off` + brightness 2 |
| `search_redstone_none.mcfunction` | 附着方块不是红石灯 → 清掉红石相关 tag，不改开关 |
| `search_toggle_at.mcfunction` | 开头加红石灯亮保护：地面/吊装对应方向是 `redstone_lamp[lit=true]` 时 `return 0`，手动右键/面板都走这里 |
| `tick.mcfunction` | 在原有 5 tick 节拍里加 `search_redstone_update` 调用（场上没有探照灯就跳过） |

状态 tag（都在灯罩 `block_display` 上）：

- `airport_search_off`：现有开关状态（开=无此 tag，关=有）；
- `airport_search_redstone`：“上一次看到红石灯亮”，用于亮→灭复位；
- `airport_search_redstone_init`：已经初始化过红石灯模式（区分“首次看到灭”与“亮→灭”）；
- `airport_search_first`：单次内部临时 tag，函数结束即删。

## 3. 实机验证

环境：测试服 25566，数据包 **26.28.0**（101 文件，90014 字节，SHA-1 `41d92cbb`）；客户端 26.12.17 + HiOre 26.52.60。
测试灯：吊装探照灯 `(579,-39,272)`（`airport_search_ceiling`、`dir_1`、`ptilt_m30`），
附着方块 `(579,-38,272)` 换成红石灯，用相邻 `(580,-38,272)` 的红石块供电。

### 3.1 吊装灯：亮→强制开、手动被拒

```text
setblock 579 -38 272 redstone_lamp[lit=false]
setblock 580 -38 272 redstone_block
# 5 tick 内轮询后：
Tags = [..., "airport_search_redstone", "airport_search_redstone_init"]
brightness = {sky:15, block:15}

# 手动触发（模拟右键/面板，执行者=灯罩）
execute as @e[type=block_display,tag=airport_search_head,limit=1] at @s run function airport:search_toggle_at
→ Function airport:search_toggle_at returned 0
Tags 不变（没有 airport_search_off），brightness 仍 15
```

### 3.2 吊装灯：红石灭→复位关；之后可手动开

```text
setblock 580 -38 272 air
# 轮询后：
Tags = [..., "airport_search_off", "airport_search_redstone_init"]
brightness = {sky:2, block:2}

# 手动开（红石灯仍灭）
execute as ... at @s run function airport:search_toggle_at
→ Tags 里 airport_search_off 消失，brightness 15
# 再轮询 5 tick，仍保持开（手动模式，不会反复被关）
```

### 3.3 地面分支（灯罩下方方块）

在已加载区块内放测试灯罩 `(579,100,272)` + 下方红石灯 `(579,99,272)`：

| 步骤 | 结果 |
| :--- | :--- |
| 红石灯 `lit=false`，新灯罩首次轮询 | 加 `airport_search_off` + `init`，brightness 2 |
| 手动开（红石灯仍灭） | 去 `off`，brightness 15；再轮询保持开 |
| 红石灯 `lit=true` | 加 `redstone`，去 `off`，brightness 15 |
| 亮时手动 toggle | 函数返回 0，状态不变 |
| 红石灯再灭 | 加 `off`，去 `redstone`，brightness 2 |

### 3.4 非红石灯附着方块

测试灯罩下方放 `stone`：`search_redstone_at` 不产生任何红石 tag，手动 toggle 正常加 `airport_search_off`；
老存档/普通方块上的探照灯完全不受影响。

### 3.5 客户端画面

红石灯亮（探照灯强制开）：

![红石灯亮：探照灯光柱可见](2026-12-10-searchlight-redstone-on.png)

红石灯灭（亮→灭复位，探照灯关，光柱消失）：

![红石灯灭：光柱消失](2026-12-10-searchlight-redstone-off.png)

## 4. 注意事项 / 已知行为

- **红石灯必须放在附着方块位置**：地面灯 = 灯方块下方，吊装灯 = 灯方块上方；放在相邻其他位置不会生效。
- 红石灯亮时，右键底座仍可能弹出客户端面板；面板里的“电源”触发会被服务端 `search_toggle_at` 拒绝，
  客户端面板可能先把开关画成关（用户已接受这个副作用，本次**没有改客户端**）。
- 新灯放在未点亮的红石灯上：首次轮询会把灯初始化成关（最多晚 5 tick），之后可手动开。
- 每 5 tick 只遍历 `airport_search_head`，没有探照灯时直接跳过；不会全服扫实体。
- 红石灯是可见/发光的方块，会从灯座/吊顶边缘漏光；用户已接受。
- 本次是**数据包**改动，客户端 `26.12.17` 不变。

## 5. 构建与结论

```text
python tools/build.py
  Mcoo-Lights-addition-26.28.0-datapack.zip  (101 文件, 90014 字节)
  datapack SHA-1: 41d92cbb319b749965cd5caee1728df0431d71b5
```

- 吊装/地面分支、亮/灭同步、手动开关保护、亮→灭复位、非红石灯回退均已实机验证；
- 测试后已恢复吊顶 `smooth_stone`、时间 noon、玩家 `(570.31,-48.29,276.77)`，测试实体已清理，测试服已关闭；
- 与客户端 `26.12.17` 兼容，无客户端改动。
