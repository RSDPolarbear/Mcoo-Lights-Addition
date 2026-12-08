# 2026-12-08 铁路信号材质区分（26.22.0）

## 需求

用户：铁路信号正在成体系（21 区间 + 22 进站），为了和公路交通信号灯区分，换一下外壳材质。

## 变更（D31）

| 灯 | 外壳材质 | 说明 |
| :--- | :--- | :--- |
| 21 区间信号机 | `black_concrete` → **`netherite_block`** | 深黑金属 |
| 22 进站信号机 | `black_concrete` → **`netherite_block`** | 深黑金属 |
| 13 机动车灯 / 19 行人灯 / 20 黄闪灯 | `black_concrete`（不变） | 公路交通信号保持黑色 |

- 只改 `convert_now` 里两个区域的外壳 `block_state`；灯罩、几何、四边距、检测盒、状态机、回收标签全部不变。
- 以后区分逻辑：
  - **下界合金块外壳** = 铁路/地铁信号（21/22）；
  - **黑色混凝土外壳** = 公路交通信号（13/19/20）。
- 已摆放的旧灯不会自动变材质：区块里存的是旧 NBT，**回收重放**一次才会换成下界合金块（纸名不变）。

## 离线验证

```text
python tools\gen_block_signal.py --check   → 件表自检通过（4 件 × 4 朝向）
python tools\gen_entry_signal.py --check  → 件表自检通过（4 件 × 4 朝向）
python tools\check_transforms.py          → 机动车 16 / 黄闪 12 / 区间 16 / 进站 20 条 summon 与公式一致
python tools\build.py                     → 五道校验通过
```

`convert_now` 里两个区域的外壳：

```text
block_state:{Name:"minecraft:netherite_block"}  …… airport_block_house ……
block_state:{Name:"minecraft:netherite_block"}  …… airport_entry_house ……
```

## 实机验证（测试服 25566）

- 重新放 4 盏区间信号机 + 4 盏进站信号机（旧的先 kill，避免新旧混在一起）：
  - 外壳 NBT `block_state.Name` = `minecraft:netherite_block`；
  - 件数、四边距、亮度状态与 26.21.0 一致；
  - 矿车检测/三显示逻辑不变（红/黄/绿采样与 26.21.0 相同）；
  - 回收仍返还对应纸 + 框。
- 公路灯未动：13/19/20 外壳仍为 `minecraft:black_concrete`。

## 人眼确认

2026-12-08 用户确认**下界合金块**外壳“很合适”，材质区分（D31）定稿：铁路 21/22 用 `netherite_block`，公路 13/19/20 保持 `black_concrete`。

## 构建产物

```text
Mcoo-Lights-addition-26.22.0-datapack.zip    (51 文件, 31226 字节)
Mcoo-Lights-addition-26.22.0-resourcepack.zip (49 文件, 43360 字节)
resourcepack SHA-1: e01aade576e2a575212031d5c9f9bebfbe6fbdd9
```
