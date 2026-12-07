#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""信号灯四朝向自检：解析 convert_now 的 summon 参数，按渲染链公式重算包围盒。

用法：
    python tools/check_transforms.py

校验项：
  1. 四个朝向 × 普通/发光 共 8 条 item_display 都在，且 CMD=20；
  2. translation / left_rotation 与 docs/DISPLAY-RENDERING.md §4 的表一致；
  3. 按 世界 = 实体 + T + R·(Ry180·(v−0.5)) 计算包围盒：
     - 灯面法线朝向正确；
     - 背面距墙面 0.01~0.05 格；
     - 尺寸 = 模型包围盒。
"""

import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
MODEL = os.path.join(ROOT, "resourcepack", "assets", "airport", "models", "item", "item_vehicle_red.json")

# docs/DISPLAY-RENDERING.md §4 的期望值
EXPECTED = {
    2: ((1.0, 1.0, 1.386), (0.0, 1.0, 0.0, 0.0)),
    3: ((0.0, 1.0, -0.386), (0.0, 0.0, 0.0, 1.0)),
    4: ((1.386, 1.0, 0.0), (0.0, -0.7071067811865476, 0.0, 0.7071067811865476)),
    5: ((-0.386, 1.0, 1.0), (0.0, 0.7071067811865476, 0.0, 0.7071067811865476)),
}
WALL_NORMAL = {2: (0, 0, 1), 3: (0, 0, -1), 4: (1, 0, 0), 5: (-1, 0, 0)}  # 墙面法线（指向墙内）
FACING_NAME = {2: "北", 3: "南", 4: "西", 5: "东"}


def quat_matrix(x, y, z, w):
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


def mv(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def add(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def parse_summons():
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    found = {}
    for lineno, line in enumerate(lines, 1):
        if "airport_signal_v1" not in line or "item_display" not in line:
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        translation = tuple(float(x.rstrip("f")) for x in re.search(r"translation:\[([^\]]+)\]", line).group(1).split(","))
        rotation = tuple(float(x.rstrip("f")) for x in re.search(r"left_rotation:\[([^\]]+)\]", line).group(1).split(","))
        cmd = int(re.search(r"floats:\[(\d+)", line).group(1))
        source = "glow" if "airport_src_glow" in line else "plain"
        found[(facing, source)] = (translation, rotation, cmd, lineno)
    return found


def model_bbox():
    with open(MODEL, encoding="utf-8") as f:
        data = json.load(f)
    lo = [min(e["from"][i] for e in data["elements"]) / 16 for i in range(3)]
    hi = [max(e["to"][i] for e in data["elements"]) / 16 for i in range(3)]
    return lo, hi


def main():
    errors = []
    summons = parse_summons()
    if len(summons) != 8:
        errors.append(f"期望 8 条信号灯 summon，实际 {len(summons)} 条")

    lo, hi = model_bbox()
    print(f"模型包围盒: x[{lo[0]:.3f},{hi[0]:.3f}] y[{lo[1]:.3f},{hi[1]:.3f}] z[{lo[2]:.3f},{hi[2]:.3f}]")
    for facing in (2, 3, 4, 5):
        for source in ("glow", "plain"):
            key = (facing, source)
            if key not in summons:
                errors.append(f"缺少 Facing {facing} / {source}")
                continue
            (t, r, cmd, lineno) = summons[key]
            exp_t, exp_r = EXPECTED[facing]
            if t != exp_t:
                errors.append(f"Facing {facing} {source}: translation {t} != {exp_t}")
            if len(r) != 4 or any(abs(a - b) > 1e-6 for a, b in zip(r, exp_r)):
                errors.append(f"Facing {facing} {source}: left_rotation {r} != {exp_r}")
            if cmd != 20:
                errors.append(f"Facing {facing} {source}: CMD {cmd} != 20")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)

    print("8 条 summon 参数与契约一致（CMD=20）")
    for facing in (2, 3, 4, 5):
        t, r, _, _ = summons[(facing, "glow")]
        y180 = quat_matrix(0, 1, 0, 0)
        rl = quat_matrix(*r)
        pts = []
        for cx in (lo[0], hi[0]):
            for cy in (lo[1], hi[1]):
                for cz in (lo[2], hi[2]):
                    p = (cx - 0.5, cy - 0.5, cz - 0.5)
                    pts.append(add(t, mv(rl, mv(y180, p))))
        lo_w = [min(p[i] for p in pts) for i in range(3)]
        hi_w = [max(p[i] for p in pts) for i in range(3)]
        normal = mv(rl, mv(y180, (0, 0, -1)))
        facing_dir = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}[
            {2: "north", 3: "south", 4: "west", 5: "east"}[facing]
        ]
        dot = sum(normal[i] * facing_dir[i] for i in range(3))
        # 背面到墙面的距离（墙在朝向的反侧，见 docs/DISPLAY-RENDERING.md §3）
        if facing == 2:      # 朝北：墙在 z=1
            gap = 1.0 - hi_w[2]
        elif facing == 3:    # 朝南：墙在 z=0
            gap = lo_w[2]
        elif facing == 4:    # 朝西：墙在 x=1
            gap = 1.0 - hi_w[0]
        else:                # 朝东：墙在 x=0
            gap = lo_w[0]
        print(
            f"Facing {facing} ({FACING_NAME[facing]}): "
            f"x[{lo_w[0]:.3f},{hi_w[0]:.3f}] y[{lo_w[1]:.3f},{hi_w[1]:.3f}] z[{lo_w[2]:.3f},{hi_w[2]:.3f}] "
            f"灯面·朝向={dot:.3f} 距墙={gap:.4f}"
        )
        if dot < 0.999:
            errors.append(f"Facing {facing}: 灯面没有朝外 (dot={dot:.3f})")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        size = [hi_w[i] - lo_w[i] for i in range(3)]
        expect_size = [hi[i] - lo[i] for i in range(3)]
        if any(abs(a - b) > 1e-6 for a, b in zip(sorted(size), sorted(expect_size))):
            errors.append(f"Facing {facing}: 尺寸 {size} 与模型 {expect_size} 不一致")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("四朝向包围盒/朝向/贴墙距离全部通过")


if __name__ == "__main__":
    main()
