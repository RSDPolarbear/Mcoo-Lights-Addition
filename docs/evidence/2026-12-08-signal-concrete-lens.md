# 2026-12-08 信号灯红灯罩改原版方块（26.5.0）

> 类型：**实机观感对照 + 离线几何校验**。
> 版本：26.5.0（对比基线 26.4.0）；目标 MC 26.2；测试服 `E:\Minecraft\PCL\airport-test-server`（port 25566，offline）。
> 复现：`python tools/proto_signal_block.py --check` / `python tools/check_transforms.py` / `python tools/build.py`。

## 现象与动机

26.4.0 的红灯罩是 `item_display` + CMD 30（`airport:item/lens_red` 玻璃贴图）。两个问题：

1. **没有资源包的玩家看到一块 1×1 格的白纸板**（CMD 分派缺失 → 退回 `minecraft:paper` 原版模型），比整盏灯还大，把灯面糊住；
2. 观感依赖资源包，与「结构件零资源包」的优势不一致。

## 对照测试（实机）

同一面朝北的墙，并排两盏：

| 坐标 | 版本 | 红灯罩 |
| :--- | :--- | :--- |
| `(2, -55, 18)` | 26.4.0 对照 | `item_display` + CMD 30 玻璃罩（中心高光、暗角） |
| `(3, -55, 18)` | 26.5.0 候选 | `block_display` + `minecraft:red_concrete` + `brightness:{block:15,sky:15}` |

服务端核对（RCON）：

```text
execute positioned 2 -55 18 align xyz run execute if entity @e[tag=airport_signal_v1,distance=..0.2]
  -> Test passed. Count: 4
execute positioned 3 -55 18 align xyz run execute if entity @e[tag=airport_signal_v1,distance=..0.2]
  -> Test passed. Count: 4
execute as @e[type=minecraft:block_display,tag=airport_sig_lens] run data get entity @s block_state
  -> {Name: "minecraft:red_concrete"}   (x2)
```

混凝土件的 NBT（26.5.0 版本）：

```text
{block_state: {Name: "minecraft:red_concrete"},
 brightness: {sky: 15, block: 15},
 transformation: {translation: [0.275f, 0.375f, 0.8025f], left_rotation: [0f, 1f, 0f, 0f],
                  right_rotation: [0f, 0f, 0f, 1f], scale: [0.25f, 0.25f, 0.115f]}}
```

**用户实机结论：选 `red_concrete` 版**（外观可接受，换来整灯零资源包）。

## 离线校验（26.5.0 最终值）

```text
16 条 summon 与公式一致（外壳 1 + 灭灯罩 2 + 亮灯罩 1）× 4 朝向；亮灯罩 brightness 全亮
Facing 2 (北): span=1.100×0.450×0.292 距墙=0.0200 灯面·朝向=1.000
Facing 3 (南): span=1.100×0.450×0.292 距墙=0.0200 灯面·朝向=1.000
Facing 4 (西): span=0.293×0.450×1.100 距墙=0.0200 灯面·朝向=1.000
Facing 5 (东): span=0.293×0.450×1.100 距墙=0.0200 灯面·朝向=1.000
四朝向包围盒：贴墙 / 高度 / 长边 / 朝向全部通过
```

构建：

```text
Mcoo-Lights-addition v26.5.0
  校验通过：JSON / pack.mcmeta / 函数引用
  Mcoo-Lights-addition-26.5.0-datapack.zip  (31 文件, 14246 字节)
  Mcoo-Lights-addition-26.5.0-resourcepack.zip  (49 文件, 43358 字节)
  resourcepack SHA-1: e8c0f9db1542d084a165beaa229853e7ba38e8ad
```

## 变更清单

| 文件 | 改动 |
| :--- | :--- |
| `tools/proto_signal_block.py` | 亮灯罩改为 `red_concrete` 方块件（默认 `block` 变体）；CMD 玻璃罩保留为 `--variant cmd`；新增 `--at/--out` 供原地预览 |
| `datapack/.../convert_now.mcfunction` | 16 条 summon 全部 `block_display`（脚本重新生成） |
| `REQUIREMENTS.md` | §3.1/§3.4 规格、§6 CMD 表（30/31/32 退回预留）、§8 验收、新增 D13 |
| `docs/DISPLAY-RENDERING.md` | §4 件表与包围盒（0.2925） |
| `docs/HYBRID-LAMP.md` | §2 发光层改方块、§4 实体预算、§6 对比、§7 落地记录、§8 已决策 |
| `VERSION` / `pack.mcmeta` / `README.md` / `docs/DEPLOY.md` | 26.5.0 + 新 SHA-1 |

## 遗留

- 26.4.0 已实机通过四朝向、回收、同格/相邻隔离、天花板保护（只覆盖到北/东两个朝向的抽样）。
- 26.5.0 只把**红灯罩那一件**从 `item_display` 换成 `block_display`，回收仍按 `airport_signal_v1` 在方块角 0.1 格删 4 件；仍需一次轻量复验：放一盏 → 右键回收（4 件全消失、返还纸+框）→ 四朝向扫一眼。见 `PLAN.md` T1。
