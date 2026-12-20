# 2026-12-21 EMP 清理雪球（数据包 26.33.0，D67）

## 1. 需求与拍板

用户：“用命名的雪球清理大面积铺设的灯光，雪球碎掉的时候清理掉一定范围内的所有本模组的灯光。”

| 项 | 决定 |
| :--- | :--- |
| 雪球名字 | **`EMP`**（铁砧改名，精确匹配） |
| 半径 | **32 格**（以落点为中心的三维球面） |
| 清理结果 | **直接删除，不返还纸/展示框** |
| 权限 | **仅管理员**：玩家带 `airport_cleaner` 标签（`/tag <玩家> add airport_cleaner`） |

纯数据包实现，客户端无需改动。

## 2. 实现

| 文件 | 作用 |
| :--- | :--- |
| `tick.mcfunction` | 每 tick 调 `airport:emp_tick` |
| `emp_tick.mcfunction` | 识别 `Item.custom_name = EMP` 的雪球；检查主人标签；给雪球挂 marker；marker 附近无雪球时触发清场 |
| `emp_is_admin.mcfunction` | `@s` 雪球：`execute on origin if entity @s[tag=airport_cleaner] run return 1`，否则 `return 0`（供 `if function`） |
| `emp_arm.mcfunction` | 在雪球位置 summon `marker` 并 `ride ... mount @s`，让 marker 成为雪球乘客 |
| `emp_clean.mcfunction` | 在落点 32 格内按标签清理并删除 marker |

### 2.1 关键机制

- 雪球飞行时 marker 作为乘客跟随；雪球撞碎后被丢弃，marker 留在最后位置。下一 tick
  `emp_tick` 检测 `marker` 附近 0.8 格没有雪球，就执行 `emp_clean`。
- 删除标签：`airport_lamp`（全部灯体/交互箱）、`airport_signal_v1`（旧版信号灯）、
  `airport_search_aim` / `airport_search_pitch`（老光束灯点击箱）、
  `airport_search_bus` / `airport_search_bus_light`（两条共享总线）。
  其它实体（盔甲架等）不受影响。
- 名字匹配同时支持 NBT 字符串 `"EMP"` 与组件 `{text:"EMP"}` 两种存法（实测 anvil/召唤均为一种，兼容另一种）。
- **26.2 的重要坑**：雪球是 `Projectile`（`TraceableEntity`），`execute on owner` 对雪球无效
  （`on owner` 只认驯服动物）；主人关系必须用 **`execute on origin`** 才返回投掷者。

## 3. 实机验证

测试服 25566（数据包 **26.33.0**）+ 客户端 26.12.22；RCON 以玩家 UUID 作为 `Owner` 召唤 `EMP` 雪球
（`on origin` 能解析到该玩家），并在控制台追踪 marker / 灯光实体。

### 3.1 管理员 + 半径

- 测试点 500,110,340 的 EMP 雪球落到约 y=103 处碎掉；
- 落点 32 格内 7 盏光束灯（470/472/474/476/500/504/508）全部消失；
- 504 的 `airport_search_bus` / `airport_search_bus_light` 全部删除；
- 落点 40 格外的 540 光束灯（5 展示 + 1 交互箱）保留；
- 落点附近的控制用盔甲架（非本模组实体）保留；
- 清理后 `airport_clean_marker` 为 0。

### 3.2 权限

- 去掉玩家 `airport_cleaner` 标签后，在 540 灯旁扔 EMP 雪球：灯保留、无 marker；
- 再加回标签，正常清场。

### 3.3 名字

- 用 `EMPX` 雪球（管理员）在 540 灯旁扔出：灯保留、无 marker。

### 3.4 旧标签

- 在 540 位置放一个带 `airport_signal_v1` 的盔甲架假实体 + 一个带 `emp_control2` 的普通控制盔甲架；
  EMP 清场后前者被删除、后者保留、540 光束灯被删除、marker 清空。

## 4. 构建

```text
数据包 26.33.0：133 文件，107872 字节，SHA-1 242445b6418c74b3d8190e6aeebeee4c14efee90
客户端 26.12.22：不变（96812 字节，SHA-1 240ca58e5c00657f7425a2984f4a41e296002323）
```

`python tools/build.py` 五道校验通过；`/reload` 无 `Failed to load function`。

## 5. 限制与后续

- 只删除实体，不返还纸/展示框；如需回收返还，需要另做逐灯回收逻辑（未做）。
- 雪球必须由带 `airport_cleaner` 标签的玩家投出；发射器发射/无主雪球不触发。
- 雪球飞行中目标区块卸载/雪球被异常移除时，marker 可能留在落点；下次该区块加载会按“附近无雪球”清场。
- 测试服本轮已清掉原有 470–540 的测试光束灯；玩家 `RSDPolarbear` 保留 `airport_cleaner` 标签。
