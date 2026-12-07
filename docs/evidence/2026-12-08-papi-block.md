# 2026-12-08 PAPI 改原版方块（26.8.0）

> 类型：**实机观感迭代 + 跨项目契约变更（数据包侧已完成，模组侧已交接）**。
> 版本：26.8.0；目标 MC 26.2。
> 复现：`python tools/gen_papi.py --check` / `python tools/build.py`。

## 目的

PAPI 是最后一个依赖资源包的灯型。26.8.0 把它也换成原版方块，至此 **13/13 种灯零资源包**、`light` 16 档全部空闲。

## 件表（`tools/gen_papi.py`，从 `papi_body.json` 换算）

| 件 | 方块 | 尺寸（放大后，格） | 数量 |
| :--- | :--- | :--- | ---: |
| 底座 | `gray_concrete` | 2.0 × 0.125 × 0.479 | 1 |
| 立柱 | `gray_concrete` | 0.667 × 0.875 × 0.344 | 1 |
| 横梁 | `gray_concrete` | 5.0 × 0.156 × 0.391 | 1 |
| 灯箱面板 | `gray_concrete` | 0.833 × 1.031 × 0.354 | 4 |
| 灯头 | `white_concrete` / `red_concrete` | 0.6 × 0.6 × 0.075 | 4 |

- 灯体：`T = T_body(rot) + R·(C_scaled − S/2)`，`T_body` 四朝向沿用旧数据包。
- 灯头：`T = R·((0, 1.5, −0.06) − S/2)`；中心仍在实体 **y + 1.5**，模组常量 `PAPI_CENTER_OFFSET` 不用改。
- 整台 **11 个实体**（7 + 4），原来 5 个。

## 实机迭代记录

| 轮次 | 反馈 | 改动 |
| :--- | :--- | :--- |
| 1 | 「直接一整个大灯头吗」 | 4 根立柱被合并成一整块背板 → 拆回 4 根独立面板 |
| 2 | 「灯头还是一整块，后面能看到四条」 | 根因：`papi_head_update` 每 5 tick 用 `data merge` 重设 `transformation`，写死 `scale:[1.6667,1,1.6667]`，把 0.6 覆盖成大立方体 → 4 行全部改成新 scale/rotation/translation |
| 3 | 「正确」 | 4 个灯头、4 块面板、5 格横梁全部对上 |

> 这是本轮最大的坑：**灯头 transformation 有两处写入**（`convert_now` 召唤 + `papi_head_update` 每 5 tick merge），只改一处会出现"4 个大板拼成一片"。

## 模组契约变更（已交接，不在本仓库实施）

- 旧：`light[level=8]` / `cave_air` + `scale [1.6667, 1, 1.6667]`
- 新：`white_concrete` / `red_concrete` + `scale [0.6, 0.6, 0.075]`
- 交接文档：`docs/PAPI-HANDOFF-26.8.0.md`（含逐段代码与验证清单）
- 影响：模组切换后**不再识别 ≤26.7.0 的旧灯头**，灯包与模组需配套升级

## 服务端核对

```text
execute as @e[tag=airport_papi_head] run data get entity @s transformation
  -> scale:[0.6f,0.6f,0.075f], translation:[-0.3f,1.2f,-0.0975f]  ×4   (rot_0)
灯体 7 件 + 灯头 4 件 = 11 个实体
```

## 构建

```text
Mcoo-Lights-addition v26.8.0
  校验通过：JSON / pack.mcmeta / 函数引用
  Mcoo-Lights-addition-26.8.0-datapack.zip  (31 文件, 15792 字节)
  Mcoo-Lights-addition-26.8.0-resourcepack.zip  (49 文件, 43358 字节)
  resourcepack SHA-1: e2b9f02f754e49353e16215f754cede83362c0bb
```

## 模组侧联调（2026-12-08 完成）

`Mcoo Flight Simulator` 按 `docs/PAPI-HANDOFF-26.8.0.md` 完成适配：

| 项 | 值 |
| :--- | :--- |
| 模组版本 | `26.4.0`（`client/gradle.properties`） |
| 识别 scale | `PAPI_SCALE_X/Y/Z = 0.6 / 0.6 / 0.075`，epsilon 0.01 |
| 颜色状态 | `Blocks.WHITE_CONCRETE` / `Blocks.RED_CONCRETE`（API：`Blocks.CONCRETE.white()/red()`） |
| 构建产物 | `mcoo-flight-simulator-26.4.0+mc26.2.jar` |
| 实测 | **用户进服测试成功**（4 灯头随视角变红白） |

模组侧文档 `client/docs/PAPI-RENDER-HANDOFF.md` 已同步。

## 结论

数据包侧与模组侧均已适配并实机联调通过。剩余：26.8.0 全量验收（1–13 号灯 + 回收/隔离）与发布。
