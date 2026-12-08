#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""信号灯（混合方案）自检：解析 convert_now.mcfunction，按渲染链公式重算四朝向包围盒。

用法：
    python tools/check_transforms.py

校验项：
  1. 16 条 summon 齐全：4 朝向 × (外壳 1 + 灭灯罩 2 + 亮灯罩 1)，亮灯罩是原版方块 + brightness 全亮；
  2. 每条 translation / left_rotation / scale 与 tools/proto_signal_block.py 的公式结果一致（容差 1e-4，即文本精度）；
  3. 按 DISPLAY-RENDERING.md §2.1 / §2.2 用**解析出来的数值**重算包围盒：
     灯面朝外、背面距墙 0.005~0.06、高度 0.45、长边 1.0。

说明：期望值只从公式取（proto_signal_block 是唯一常数源），包围盒从**数据包文本**重算，两者互相独立。
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proto_signal_block as proto  # noqa: E402

ROOT = proto.ROOT
CONVERT_NOW = proto.CONVERT_NOW
PART_TAGS = ("airport_sig_housing", "airport_sig_lens_off", "airport_sig_lens")
TOL = 1e-4  # 数据包里只写 4 位小数


def qmat(q):
    return proto.qmat(q)


def mv(m, v):
    return proto.mv(m, v)


def add(a, b):
    return proto.add(a, b)


def nums(text):
    return tuple(float(x.strip().rstrip("f")) for x in text.split(","))


def parse():
    """返回 {(facing, part_tag): [ (layer, T, R, S, cmd) ... ]}"""
    found = {}
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.startswith("execute if entity @s[tag=airport_signal_v1,nbt={Facing:"):
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        m = re.search(r"summon minecraft:(block_display|item_display)", line)
        layer = "block" if m.group(1) == "block_display" else "item"
        t = nums(re.search(r"translation:\[([^\]]+)\]", line).group(1))
        r = nums(re.search(r"left_rotation:\[([^\]]+)\]", line).group(1))
        s = nums(re.search(r"scale:\[([^\]]+)\]", line).group(1))
        cmd = re.search(r"floats:\[(\d+)", line)
        part = next((p for p in PART_TAGS if p in line), None)
        found.setdefault((facing, part), []).append((layer, t, r, s, int(cmd.group(1)) if cmd else None, lineno))
    return found


def expected():
    """{(facing, part_tag): [ (layer, T, R, S, cmd) ... ]}  来自公式（默认 block 变体）"""
    out = {}
    for facing in (2, 3, 4, 5):
        for piece in proto.pieces("block"):
            name, layer, look, cp, size, extra, part = piece
            t, rot, _ = proto.placement(facing, piece)
            cmd = proto.CMD[look] if layer == "item" else None
            scale = (1.0, 1.0, 1.0) if layer == "item" else tuple(round(x, 4) for x in size)
            out.setdefault((facing, part), []).append(
                (layer, tuple(round(x, 4) for x in t), rot, scale, cmd)
            )
    return out


def close(a, b, tol=TOL):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


def bbox_from_parsed(facing, items):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for layer, t, r, s, cmd, lineno in items:
        m = qmat(r)
        if layer == "block":
            corners = [(cx, cy, cz) for cx in (0, s[0]) for cy in (0, s[1]) for cz in (0, s[2])]
            pts = [add(t, mv(m, c)) for c in corners]
        else:
            wc = add(t, mv(m, (0.5, -0.5, 0.5)))
            size = tuple(s[i] * proto.LIT_SZ[i] for i in range(3))  # 物品模型尺寸 × 实体 scale
            pts = [add(wc, (sx * size[0] / 2, sy * size[1] / 2, sz * size[2] / 2))
                   for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        for p in pts:
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    return lo, hi


def main():
    errors = []
    parsed = parse()
    exp = expected()

    total = sum(len(v) for v in parsed.values())
    if total != 16:
        errors.append(f"期望 16 条信号灯 summon，实际 {total} 条")

    for key, exp_items in exp.items():
        facing, part = key
        got = parsed.get(key)
        if not got:
            errors.append(f"缺少 Facing {facing} / {part}")
            continue
        if len(got) != len(exp_items):
            errors.append(f"Facing {facing} / {part}: 数量 {len(got)} != {len(exp_items)}")
            continue
        got_sorted = sorted(got, key=lambda x: (x[0], x[1]))
        exp_sorted = sorted(exp_items, key=lambda x: (x[0], x[1]))
        for (gl, gt, gr, gs, gc, gln), (el, et, er, es, ec) in zip(got_sorted, exp_sorted):
            where = f"Facing {facing} / {part} (line {gln})"
            if gl != el:
                errors.append(f"{where}: 实体类型 {gl} != {el}")
            if not close(gt, et):
                errors.append(f"{where}: translation {gt} != {et}")
            if not close(gr, er, 1e-6):
                errors.append(f"{where}: left_rotation {gr} != {er}")
            if not close(gs, es):
                errors.append(f"{where}: scale {gs} != {es}")
            if el == "item":
                if gc != ec:
                    errors.append(f"{where}: CMD {gc} != {ec}")
            if part == "airport_sig_lens":
                with open(CONVERT_NOW, encoding="utf-8") as f:
                    text = f.read().splitlines()[gln - 1]
                if "brightness:{block:15,sky:15}" not in text:
                    errors.append(f"{where}: 亮灯罩缺少 brightness 全亮")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("16 条 summon 与公式一致（外壳 1 + 灭灯罩 2 + 亮灯罩 1）× 4 朝向；亮灯罩 brightness 全亮")

    for facing in (2, 3, 4, 5):
        items = [it for (f, _), lst in parsed.items() if f == facing for it in lst]
        lo, hi = bbox_from_parsed(facing, items)
        if facing == 2:
            gap = 1.0 - hi[2]
        elif facing == 3:
            gap = lo[2]
        elif facing == 4:
            gap = 1.0 - hi[0]
        else:
            gap = lo[0]
        span = [hi[i] - lo[i] for i in range(3)]
        normal = mv(qmat(proto.QUAT[facing]), (0, 0, 1))
        d = proto.DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        print(f"Facing {facing} ({proto.FRACING[facing]}): span={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} "
              f"距墙={gap:.4f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        if abs(span[1] - proto.HOUSING_H) > TOL:
            errors.append(f"Facing {facing}: 高度 {span[1]:.4f} != {proto.HOUSING_H}")
        if abs(max(span) - proto.HOUSING_W) > TOL:
            errors.append(f"Facing {facing}: 长边 {max(span):.4f} != {proto.HOUSING_W}")
        if dot < 0.999:
            errors.append(f"Facing {facing}: 灯面没有朝外")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("四朝向包围盒：贴墙 / 高度 / 长边 / 朝向全部通过")


if __name__ == "__main__":
    main()
