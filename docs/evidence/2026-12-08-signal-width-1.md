# 2026-12-08 机动车信号灯：改名 + 收宽到 1.0 格（26.13.0）

> 类型：**几何调整 + 改名 + 实机验收**。
> 版本：26.13.0（基线 26.12.0）；目标 MC 26.2；测试服 `E:\Minecraft\PCL\airport-test-server`（port 25566，RCON）。
> 复现：`python tools/proto_signal_block.py --check` / `--write` / `python tools/check_transforms.py` / `python tools/build.py`。

## 1. 需求与改动

用户要求：**13 号 `公路-机动车灯红` 改名 `机动车信号灯`，整灯调整为 1 格宽（原来 1.1 格，伸出本格）**。

| 项 | 旧（26.12.0） | 新（26.13.0） |
| :--- | :--- | :--- |
| 纸名 | `公路-机动车灯红` | **`机动车信号灯`** |
| 外壳 | `black_concrete` 1.1 × 0.45 × 0.1875 | **1.0 × 0.45 × 0.1875** |
| 整灯包围盒 | 1.1 × 0.45 × 0.2925（x −0.05..1.05） | **1.0 × 0.45 × 0.2925（x 0..1）** |
| 交互箱 | 1.2 × 0.5 | **1.0 × 0.5** |
| 四朝向 / `k` / 回收 | 公式与 `k = 0.38625` | **不变**（仍 0.1 格回收） |
| 实体数 | 4 `block_display` + 1 `interaction` | 不变 |

几何只改件表：`tools/proto_signal_block.py` 新增 `HOUSING_W = 1.0`、`HOUSING_H = 0.45`，`--write` 重写 `convert_now.mcfunction` 信号段；未手改数据包数值。

## 2. 离线校验

`python tools/proto_signal_block.py --check`：

```text
Facing 2 (北): x[0.0000,1.0000] y[0.2750,0.7250] z[0.6875,0.9800] 距墙=0.0200 尺寸=1.000×0.450×0.292 灯面·朝向=1.000
Facing 3 (南): x[0.0000,1.0000] y[0.2750,0.7250] z[0.0200,0.3125] 距墙=0.0200 尺寸=1.000×0.450×0.292 灯面·朝向=1.000
Facing 4 (西): x[0.6875,0.9800] y[0.2750,0.7250] z[0.0000,1.0000] 距墙=0.0200 尺寸=0.293×0.450×1.000 灯面·朝向=1.000
Facing 5 (东): x[0.0200,0.3125] y[0.2750,0.7250] z[0.0000,1.0000] 距墙=0.0200 尺寸=0.293×0.450×1.000 灯面·朝向=1.000
四朝向：距墙 / 高度 / 长边 / 朝向全部通过
```

`python tools/check_transforms.py`（解析数据包文本独立重算）：

```text
16 条 summon 与公式一致（外壳 1 + 灭灯罩 2 + 亮灯罩 1）× 4 朝向；亮灯罩 brightness 全亮
Facing 2 (北): span=1.000×0.450×0.292 距墙=0.0200 灯面·朝向=1.000
Facing 3 (南): span=1.000×0.450×0.292 距墙=0.0200 灯面·朝向=1.000
Facing 4 (西): span=0.293×0.450×1.000 距墙=0.0200 灯面·朝向=1.000
Facing 5 (东): span=0.293×0.450×1.000 距墙=0.0200 灯面·朝向=1.000
四朝向包围盒：贴墙 / 高度 / 长边 / 朝向全部通过
```

`python tools/build.py`：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标五道校验通过，产出 26.13.0 两个 zip（datapack 20693 字节 / resourcepack 43359 字节，资源包 SHA-1 `92fcce5f10e45fec06dbda21b7cef3fd9809c72f`）。

## 3. 实机验收（测试服）

临时脚本：`E:\Minecraft\PCL\airport-test-server\acceptance_signal_width.py`（不属于仓库）。
测试场：x=410..435、z=320、y=100（forceload 内，地板 y=99）。

```text
== 四面 + 件数 ==
Facing 2 (n): 展示 4/4  交互 1/1  朝向标签 4/4  PASS
Facing 3 (s): 展示 4/4  交互 1/1  朝向标签 4/4  PASS
Facing 4 (w): 展示 4/4  交互 1/1  朝向标签 4/4  PASS
Facing 5 (e): 展示 4/4  交互 1/1  朝向标签 4/4  PASS

== 宽度 NBT（外壳 scale 应为 [1.0,0.45,0.1875]）==
Block Display has the following entity data: {left_rotation: [0.0f, 0.0f, 0.0f, 1.0f],
 translation: [0.0f, 0.275f, 0.02f], right_rotation: [0.0f, 0.0f, 0.0f, 1.0f],
 scale: [1.0f, 0.45f, 0.1875f]}
PASS

== 旧名 / 天花板不转换 ==
旧名：框 1/1 灯 0/0；天花板：框 1/1 灯 0/0  PASS

== 回收（Facing 3 南向）==
灯 0/0  交互 0/0  纸 +1/1  框 +1/1  PASS

== 相邻隔离（434 / 435，收 434）==
434 灯 0/0；435 灯 4/4  PASS

总计: 全部 PASS
```

补充：
- 交互箱实际位置 NBT：`[410.5d, 100.25d, 320.5d]`，宽 1.0、高 0.5。
- 旧纸名 `公路-机动车灯红` 放在墙面框里 → 框和纸保持原样，不转换（铁律六）。
- 天花板 `Facing:0` 放新名字 → 不转换，框和纸保持原样。
- 已经摆在世界里的旧 1.1 版本信号灯不会自动变形；回收时 `take_signal` 按新纸名返还 `机动车信号灯`。

## 4. 顺手修：数据包 JSON BOM 校验缺口

- **现象**：`python tools/build.py --check` 全绿，但 `datapack/data/minecraft/tags/function/load.json` 实际带 UTF-8 BOM（文件开头 `EF BB BF`）。
- **根因**：`tools/build.py` 的 `check_json()` 只 `os.walk(RESOURCEPACK)`，没有扫 `DATAPACK`；数据包里的 `pack.mcmeta`、advancement、function tag 的 JSON/BOM 都没进校验（与铁律九“校验 JSON 含 BOM 检查”不符）。
- **修复**：去掉 `load.json` 的 BOM；`check_json()` 改为同时扫 `DATAPACK` 与 `RESOURCEPACK`，重新构建。
- **验证**：`python tools/build.py` 五道校验通过；`/reload` 后 `latest.log` 无 `Failed to load`；原 13 号位置新灯仍 4 件。

> 注：BOM 是之前用 PowerShell `Set-Content -Encoding UTF8` 写文件留下的；`docs/NEW-SESSION.md` §6 第 4 条“不要用 PowerShell 读写 UTF-8 文件”再次被验证。

## 5. 结论

- 26.13.0 的 13 号信号灯：**名字、1.0 格宽、四朝向、回收、边界保护全部通过**。
- 仍待用户人眼确认：**1.0 宽下三只灯罩的边距**（当前灯罩中心 0.15 / 0.50 / 0.85，外沿距外壳边 0.025；可调间距/边距/灯罩尺寸）。
