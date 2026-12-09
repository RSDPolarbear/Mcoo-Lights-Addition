#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""机动车信号灯 / 黄闪警示灯 / 区间信号机自检：解析 convert_now，按渲染链公式重算包围盒。

用法：
    python tools/check_transforms.py

校验项：
  1. 机动车信号灯 16 条 summon 齐全：4 朝向 × (外壳 1 + 红/黄/绿三色灯罩 3)；
     初始亮度按两轴相位：Z 轴（Facing 2/3）绿 15、X 轴（Facing 4/5）红 15，其余 2；
     三只灯罩都带公共标签 airport_sig_lens，四件都带对应轴向标签；
  2. 黄闪警示灯 12 条 summon 齐全：4 朝向 × (外壳 2 框型 + 黄灯罩 1)；黄灯罩初始 15、
     带 airport_light_warning；外壳不设 brightness；
  3. 区间信号机 16 条 summon 齐全：4 朝向 × (外壳 2 框型 + 红/绿灯罩各 1)；初始红 15、绿 2，
     灯罩带 airport_light_block_signal；外壳带对应 airport_block_dir_* 方向标签；
  4. 进站信号机 20 条 summon 齐全：4 朝向 × (外壳 2 框型 + 红/黄/绿灯罩各 1)；初始红 15、
     黄/绿 2，灯罩带 airport_light_entry；外壳带对应 airport_entry_dir_* 方向标签；
  4. 每条 translation / left_rotation / scale 与生成器公式结果一致（容差 1e-4）；
  5. 按 DISPLAY-RENDERING.md §2.1 用**解析出来的数值**重算包围盒：
     灯面朝外、背面距墙 0.005~0.06、正面尺寸与约定期望一致。

说明：期望值只从公式取（proto_signal_block / gen_warning / gen_block_signal 是唯一常数源），
包围盒从**数据包文本**重算，两者互相独立。
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import proto_signal_block as proto  # noqa: E402
import gen_warning as warn  # noqa: E402
import gen_block_signal as block  # noqa: E402
import gen_entry_signal as entry  # noqa: E402
import gen_crossing as cross  # noqa: E402
import gen_pedestrian as pedestrian  # noqa: E402

ROOT = proto.ROOT
CONVERT_NOW = proto.CONVERT_NOW
PART_TAGS = ("airport_sig_housing", "airport_sig_red", "airport_sig_yellow", "airport_sig_green")
PART_COLOR = {"airport_sig_red": "red", "airport_sig_yellow": "yellow", "airport_sig_green": "green"}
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
    """返回 {(facing, part_tag): [ (T, R, S, lineno) ... ]}"""
    found = {}
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.startswith("execute if entity @s[tag=airport_signal_v1,nbt={Facing:"):
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        if "summon minecraft:block_display" not in line:
            continue
        t = nums(re.search(r"translation:\[([^\]]+)\]", line).group(1))
        r = nums(re.search(r"left_rotation:\[([^\]]+)\]", line).group(1))
        s = nums(re.search(r"scale:\[([^\]]+)\]", line).group(1))
        part = next((p for p in PART_TAGS if f'"{p}"' in line), None)
        found.setdefault((facing, part), []).append((t, r, s, lineno))
    return found


def expected():
    """{(facing, part_tag): [ (T, R, S) ... ]}  来自公式"""
    out = {}
    for facing in (2, 3, 4, 5):
        for piece in proto.pieces():
            name, look, cp, size, color, tags, part = piece
            t, rot, _ = proto.placement(facing, piece)
            out.setdefault((facing, part), []).append(
                (tuple(round(x, 4) for x in t), rot, tuple(round(x, 4) for x in size))
            )
    return out


def close(a, b, tol=TOL):
    return len(a) == len(b) and all(abs(x - y) <= tol for x, y in zip(a, b))


def bbox_from_parsed(facing, items):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for t, r, s, lineno in items:
        m = qmat(r)
        corners = [(cx, cy, cz) for cx in (0, s[0]) for cy in (0, s[1]) for cz in (0, s[2])]
        for p in [add(t, mv(m, c)) for c in corners]:
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    return lo, hi


def main():
    errors = []
    parsed = parse()
    exp = expected()
    lines = open(CONVERT_NOW, encoding="utf-8").read().splitlines()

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
        got_sorted = sorted(got, key=lambda x: (x[0], x[2]))
        exp_sorted = sorted(exp_items, key=lambda x: (x[0], x[2]))
        for (gt, gr, gs, gln), (et, er, es) in zip(got_sorted, exp_sorted):
            where = f"Facing {facing} / {part} (line {gln})"
            if not close(gt, et):
                errors.append(f"{where}: translation {gt} != {et}")
            if not close(gr, er, 1e-6):
                errors.append(f"{where}: left_rotation {gr} != {er}")
            if not close(gs, es):
                errors.append(f"{where}: scale {gs} != {es}")
            text = lines[gln - 1]
            if f'"{proto.AXIS_TAG[facing]}"' not in text:
                errors.append(f"{where}: 缺少轴向标签 {proto.AXIS_TAG[facing]}")
            if part == "airport_sig_housing":
                if "brightness:" in text:
                    errors.append(f"{where}: 外壳不应设置 brightness")
            else:
                want = proto.initial_brightness(facing, PART_COLOR[part])
                if f"brightness:{{block:{want},sky:{want}}}" not in text:
                    errors.append(f"{where}: 初始 brightness 应为 {want}")
                if '"airport_sig_lens"' not in text:
                    errors.append(f"{where}: 缺少公共标签 airport_sig_lens")
                if text.count("brightness:") != 1:
                    errors.append(f"{where}: brightness 字段数量异常")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("16 条 summon 与公式一致（外壳 1 + 红/黄/绿 3）× 4 朝向；初始亮度 Z 轴绿 / X 轴红")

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
    check_warning()
    check_block()
    check_entry()
    check_crossing()
    check_interaction_boxes()


WARN_PARTS = {"airport_warn_housing": "housing", "airport_warn_lens": "lens"}


def parse_warning():
    """返回 {(facing, part): [(T, R, S, lineno) ...]}，只认黄闪灯区域的 summon。"""
    found = {}
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.startswith("execute if entity @s[tag=airport_kind_warning,nbt={Facing:"):
            continue
        if "summon minecraft:block_display" not in line:
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        t = nums(re.search(r"translation:\[([^\]]+)\]", line).group(1))
        r = nums(re.search(r"left_rotation:\[([^\]]+)\]", line).group(1))
        s = nums(re.search(r"scale:\[([^\]]+)\]", line).group(1))
        part = next((v for k, v in WARN_PARTS.items() if f'"{k}"' in line), None)
        found.setdefault((facing, part), []).append((t, r, s, lineno))
    return found


def check_warning():
    """黄闪警示灯：8 条 summon 与公式一致，包围盒 0.375 × 0.375 × 0.2925。"""
    errors = []
    parsed = parse_warning()
    lines = open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    total = sum(len(v) for v in parsed.values())
    if total != 12:
        errors.append(f"期望 12 条黄闪灯 summon（外壳 2 框型 + 灯罩 1）× 4 朝向，实际 {total} 条")

    wanted = {(f, p[0]): p for f in (2, 3, 4, 5) for p in warn.PIECES}
    for (facing, name), piece in wanted.items():
        got = parsed.get((facing, piece[6]))
        variants = 2 if piece[4] is None else 1
        if not got:
            errors.append(f"黄闪灯 缺少 Facing {facing} / {name}")
            continue
        if len(got) != variants:
            errors.append(f"黄闪灯 Facing {facing} / {name}: 数量 {len(got)} != {variants}")
            continue
        et, er, _ = proto.placement(facing, piece)
        for gt, gr, gs, gln in got:
            where = f"黄闪灯 Facing {facing} / {name} (line {gln})"
            if not close(gt, tuple(round(x, 4) for x in et)):
                errors.append(f"{where}: translation {gt} != {et}")
            if not close(gr, er, 1e-6):
                errors.append(f"{where}: left_rotation {gr} != {er}")
            if not close(gs, tuple(round(x, 4) for x in piece[3])):
                errors.append(f"{where}: scale {gs} != {piece[3]}")
            text = lines[gln - 1]
            if piece[4] is None:
                if "brightness:" in text:
                    errors.append(f"{where}: 外壳不应设置 brightness")
            else:
                if "brightness:{block:15,sky:15}" not in text:
                    errors.append(f"{where}: 初始 brightness 应为 15")
                if '"airport_light_warning"' not in text:
                    errors.append(f"{where}: 缺少回收标签 airport_light_warning")
                if '"airport_warn_lens"' not in text:
                    errors.append(f"{where}: 缺少闪烁标签 airport_warn_lens")
        if piece[4] is None:
            srcs = {("glow" if '"airport_src_glow"' in lines[gln - 1] else "plain")
                    for *_, gln in got}
            if srcs != {"glow", "plain"}:
                errors.append(f"黄闪灯 Facing {facing} / 外壳: 框型标签 {srcs} != glow+plain")

    for facing in (2, 3, 4, 5):
        items = [it for (f, _), lst in parsed.items() if f == facing for it in lst]
        if not items:
            continue
        lo, hi = bbox_from_parsed(facing, items)
        span = [hi[i] - lo[i] for i in range(3)]
        if facing == 2:
            gap = 1.0 - hi[2]
        elif facing == 3:
            gap = lo[2]
        elif facing == 4:
            gap = 1.0 - hi[0]
        else:
            gap = lo[0]
        span_sorted = sorted(span)
        normal = mv(qmat(proto.QUAT[facing]), (0, 0, 1))
        d = proto.DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        print(f"黄闪灯 Facing {facing} ({proto.FRACING[facing]}): "
              f"span={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 距墙={gap:.4f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"黄闪灯 Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        if abs(span_sorted[0] - 0.2925) > TOL or abs(span_sorted[1] - 0.375) > TOL \
                or abs(span_sorted[2] - 0.375) > TOL:
            errors.append(f"黄闪灯 Facing {facing}: 包围盒 {span} != 0.375×0.375×0.2925")
        if dot < 0.999:
            errors.append(f"黄闪灯 Facing {facing}: 灯面没有朝外")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("黄闪灯 12 条 summon 与公式一致（外壳 glow/plain + 黄灯罩）× 4 朝向；包围盒 0.375×0.375×0.2925")


BLOCK_PARTS = {"airport_block_house": "housing",
               "airport_block_red": "red",
               "airport_block_green": "green"}
BLOCK_DIR = {2: "airport_block_dir_n", 3: "airport_block_dir_s",
             4: "airport_block_dir_w", 5: "airport_block_dir_e"}


def parse_block():
    """返回 {(facing, part): [(T, R, S, lineno) ...]}，只认区间信号机区域的 summon。"""
    found = {}
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.startswith("execute if entity @s[tag=airport_kind_block,nbt={Facing:"):
            continue
        if "summon minecraft:block_display" not in line:
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        t = nums(re.search(r"translation:\[([^\]]+)\]", line).group(1))
        r = nums(re.search(r"left_rotation:\[([^\]]+)\]", line).group(1))
        s = nums(re.search(r"scale:\[([^\]]+)\]", line).group(1))
        part = next((v for k, v in BLOCK_PARTS.items() if f'"{k}"' in line), None)
        found.setdefault((facing, part), []).append((t, r, s, lineno))
    return found


def check_block():
    """区间信号机：16 条 summon 与公式一致，包围盒 0.375 × 0.6875 × 0.2925。"""
    errors = []
    parsed = parse_block()
    lines = open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    total = sum(len(v) for v in parsed.values())
    if total != 16:
        errors.append(f"期望 16 条区间信号机 summon（外壳 2 框型 + 红/绿各 1）× 4 朝向，实际 {total} 条")

    wanted = {(f, p[0]): p for f in (2, 3, 4, 5) for p in block.PIECES}
    for (facing, name), piece in wanted.items():
        got = parsed.get((facing, piece[6]))
        variants = 2 if piece[4] is None else 1
        if not got:
            errors.append(f"区间信号机 缺少 Facing {facing} / {name}")
            continue
        if len(got) != variants:
            errors.append(f"区间信号机 Facing {facing} / {name}: 数量 {len(got)} != {variants}")
            continue
        et, er, _ = proto.placement(facing, piece)
        for gt, gr, gs, gln in got:
            where = f"区间信号机 Facing {facing} / {name} (line {gln})"
            if not close(gt, tuple(round(x, 4) for x in et)):
                errors.append(f"{where}: translation {gt} != {et}")
            if not close(gr, er, 1e-6):
                errors.append(f"{where}: left_rotation {gr} != {er}")
            if not close(gs, tuple(round(x, 4) for x in piece[3])):
                errors.append(f"{where}: scale {gs} != {piece[3]}")
            text = lines[gln - 1]
            if piece[4] is None:
                if "brightness:" in text:
                    errors.append(f"{where}: 外壳不应设置 brightness")
                if f'"{BLOCK_DIR[facing]}"' not in text:
                    errors.append(f"{where}: 缺少方向标签 {BLOCK_DIR[facing]}")
            else:
                want = 15 if piece[4] == "red" else 2
                if f"brightness:{{block:{want},sky:{want}}}" not in text:
                    errors.append(f"{where}: 初始 brightness 应为 {want}")
                if '"airport_light_block_signal"' not in text:
                    errors.append(f"{where}: 缺少回收标签 airport_light_block_signal")
                if f'"airport_block_{piece[4]}"' not in text:
                    errors.append(f"{where}: 缺少状态标签 airport_block_{piece[4]}")
        if piece[4] is None:
            srcs = {("glow" if '"airport_src_glow"' in lines[gln - 1] else "plain")
                    for *_, gln in got}
            if srcs != {"glow", "plain"}:
                errors.append(f"区间信号机 Facing {facing} / 外壳: 框型标签 {srcs} != glow+plain")

    for facing in (2, 3, 4, 5):
        items = [it for (f, _), lst in parsed.items() if f == facing for it in lst]
        if not items:
            continue
        lo, hi = bbox_from_parsed(facing, items)
        span = [hi[i] - lo[i] for i in range(3)]
        if facing == 2:
            gap = 1.0 - hi[2]
        elif facing == 3:
            gap = lo[2]
        elif facing == 4:
            gap = 1.0 - hi[0]
        else:
            gap = lo[0]
        span_sorted = sorted(span)
        normal = mv(qmat(proto.QUAT[facing]), (0, 0, 1))
        d = proto.DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        print(f"区间信号机 Facing {facing} ({proto.FRACING[facing]}): "
              f"span={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 距墙={gap:.4f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"区间信号机 Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        if abs(span_sorted[0] - 0.2925) > TOL or abs(span_sorted[1] - 0.375) > TOL \
                or abs(span_sorted[2] - 0.6875) > TOL:
            errors.append(f"区间信号机 Facing {facing}: 包围盒 {span} != 0.375×0.6875×0.2925")
        if dot < 0.999:
            errors.append(f"区间信号机 Facing {facing}: 灯面没有朝外")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("区间信号机 16 条 summon 与公式一致（外壳 glow/plain + 红/绿灯罩）× 4 朝向；包围盒 0.375×0.6875×0.2925")


ENTRY_PARTS = {"airport_entry_house": "housing",
               "airport_entry_red": "red",
               "airport_entry_yellow": "yellow",
               "airport_entry_green": "green"}
ENTRY_DIR = {2: "airport_entry_dir_n", 3: "airport_entry_dir_s",
             4: "airport_entry_dir_w", 5: "airport_entry_dir_e"}


def parse_entry():
    found = {}
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.startswith("execute if entity @s[tag=airport_kind_entry,nbt={Facing:"):
            continue
        if "summon minecraft:block_display" not in line:
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        t = nums(re.search(r"translation:\[([^\]]+)\]", line).group(1))
        r = nums(re.search(r"left_rotation:\[([^\]]+)\]", line).group(1))
        s = nums(re.search(r"scale:\[([^\]]+)\]", line).group(1))
        part = next((v for k, v in ENTRY_PARTS.items() if f'"{k}"' in line), None)
        found.setdefault((facing, part), []).append((t, r, s, lineno))
    return found


def check_entry():
    """进站信号机：20 条 summon 与公式一致，包围盒 0.375 × 1.0 × 0.2925。"""
    errors = []
    parsed = parse_entry()
    lines = open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    total = sum(len(v) for v in parsed.values())
    if total != 20:
        errors.append(f"期望 20 条进站信号机 summon（外壳 2 框型 + 红/黄/绿 3）× 4 朝向，实际 {total} 条")

    wanted = {(f, p[0]): p for f in (2, 3, 4, 5) for p in entry.PIECES}
    for (facing, name), piece in wanted.items():
        got = parsed.get((facing, piece[6]))
        variants = 2 if piece[4] is None else 1
        if not got:
            errors.append(f"进站信号机 缺少 Facing {facing} / {name}")
            continue
        if len(got) != variants:
            errors.append(f"进站信号机 Facing {facing} / {name}: 数量 {len(got)} != {variants}")
            continue
        et, er, _ = proto.placement(facing, piece)
        for gt, gr, gs, gln in got:
            where = f"进站信号机 Facing {facing} / {name} (line {gln})"
            if not close(gt, tuple(round(x, 4) for x in et)):
                errors.append(f"{where}: translation {gt} != {et}")
            if not close(gr, er, 1e-6):
                errors.append(f"{where}: left_rotation {gr} != {er}")
            if not close(gs, tuple(round(x, 4) for x in piece[3])):
                errors.append(f"{where}: scale {gs} != {piece[3]}")
            text = lines[gln - 1]
            if piece[4] is None:
                if "brightness:" in text:
                    errors.append(f"{where}: 外壳不应设置 brightness")
                if f'"{ENTRY_DIR[facing]}"' not in text:
                    errors.append(f"{where}: 缺少方向标签 {ENTRY_DIR[facing]}")
            else:
                want = 15 if piece[4] == "red" else 2
                if f"brightness:{{block:{want},sky:{want}}}" not in text:
                    errors.append(f"{where}: 初始 brightness 应为 {want}")
                if '"airport_light_entry"' not in text:
                    errors.append(f"{where}: 缺少回收标签 airport_light_entry")
                if f'"airport_entry_{piece[4]}"' not in text:
                    errors.append(f"{where}: 缺少状态标签 airport_entry_{piece[4]}")
        if piece[4] is None:
            srcs = {("glow" if '"airport_src_glow"' in lines[gln - 1] else "plain")
                    for *_, gln in got}
            if srcs != {"glow", "plain"}:
                errors.append(f"进站信号机 Facing {facing} / 外壳: 框型标签 {srcs} != glow+plain")

    for facing in (2, 3, 4, 5):
        items = [it for (f, _), lst in parsed.items() if f == facing for it in lst]
        if not items:
            continue
        lo, hi = bbox_from_parsed(facing, items)
        span = [hi[i] - lo[i] for i in range(3)]
        if facing == 2:
            gap = 1.0 - hi[2]
        elif facing == 3:
            gap = lo[2]
        elif facing == 4:
            gap = 1.0 - hi[0]
        else:
            gap = lo[0]
        span_sorted = sorted(span)
        normal = mv(qmat(proto.QUAT[facing]), (0, 0, 1))
        d = proto.DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        print(f"进站信号机 Facing {facing} ({proto.FRACING[facing]}): "
              f"span={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 距墙={gap:.4f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"进站信号机 Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        if abs(span_sorted[0] - 0.2925) > TOL or abs(span_sorted[1] - 0.375) > TOL \
                or abs(span_sorted[2] - 1.0) > TOL:
            errors.append(f"进站信号机 Facing {facing}: 包围盒 {span} != 0.375×1.0×0.2925")
        if dot < 0.999:
            errors.append(f"进站信号机 Facing {facing}: 灯面没有朝外")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("进站信号机 20 条 summon 与公式一致（外壳 glow/plain + 红/黄/绿）× 4 朝向；包围盒 0.375×1.0×0.2925")


CROSS_PARTS = {"airport_cross_house": "housing",
               "airport_cross_a": "lens_a",
               "airport_cross_b": "lens_b"}
CROSS_DIR = {2: "airport_cross_axis_x", 3: "airport_cross_axis_x",
             4: "airport_cross_axis_z", 5: "airport_cross_axis_z"}


def parse_crossing():
    """返回 {(facing, part): [(T, R, S, lineno) ...]}，只认道口灯区域的 summon。"""
    found = {}
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    for lineno, line in enumerate(lines, 1):
        if not line.startswith("execute if entity @s[tag=airport_kind_crossing,nbt={Facing:"):
            continue
        if "summon minecraft:block_display" not in line:
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        t = nums(re.search(r"translation:\[([^\]]+)\]", line).group(1))
        r = nums(re.search(r"left_rotation:\[([^\]]+)\]", line).group(1))
        s = nums(re.search(r"scale:\[([^\]]+)\]", line).group(1))
        part = next((v for k, v in CROSS_PARTS.items() if f'"{k}"' in line), None)
        found.setdefault((facing, part), []).append((t, r, s, lineno))
    return found


def check_crossing():
    """道口信号灯：16 条 summon 与公式一致，包围盒 1.0 × 0.375 × 0.2925，左右灯距 0.375。"""
    errors = []
    parsed = parse_crossing()
    lines = open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    total = sum(len(v) for v in parsed.values())
    if total != 16:
        errors.append(f"期望 16 条道口灯 summon（4 朝向 ×（外壳 2 框型 + 左/右红灯罩各 1）），实际 {total} 条")

    wanted = {(f, p[0]): p for f in (2, 3, 4, 5) for p in cross.PIECES}
    for (facing, name), piece in wanted.items():
        got = parsed.get((facing, piece[6]))
        variants = 2 if piece[4] is None else 1
        if not got:
            errors.append(f"道口灯 缺少 Facing {facing} / {name}")
            continue
        if len(got) != variants:
            errors.append(f"道口灯 Facing {facing} / {name}: 数量 {len(got)} != {variants}")
            continue
        et, er, _ = proto.placement(facing, piece)
        for gt, gr, gs, gln in got:
            where = f"道口灯 Facing {facing} / {name} (line {gln})"
            if not close(gt, tuple(round(x, 4) for x in et)):
                errors.append(f"{where}: translation {gt} != {et}")
            if not close(gr, er, 1e-6):
                errors.append(f"{where}: left_rotation {gr} != {er}")
            if not close(gs, tuple(round(x, 4) for x in piece[3])):
                errors.append(f"{where}: scale {gs} != {piece[3]}")
            text = lines[gln - 1]
            if piece[4] is None:
                if "brightness:" in text:
                    errors.append(f"{where}: 外壳不应设置 brightness")
                if f'"{CROSS_DIR[facing]}"' not in text:
                    errors.append(f"{where}: 外壳缺少方向标签 {CROSS_DIR[facing]}")
            else:
                if "brightness:{block:2,sky:2}" not in text:
                    errors.append(f"{where}: 待机初始 brightness 应为 2")
                if '"airport_light_crossing"' not in text:
                    errors.append(f"{where}: 缺少回收标签 airport_light_crossing")
                if '"airport_cross_lens"' not in text:
                    errors.append(f"{where}: 缺少闪烁标签 airport_cross_lens")
        if piece[4] is None:
            srcs = {("glow" if '"airport_src_glow"' in lines[gln - 1] else "plain")
                    for *_, gln in got}
            if srcs != {"glow", "plain"}:
                errors.append(f"道口灯 Facing {facing} / 外壳: 框型标签 {srcs} != glow+plain")
            if f'"{CROSS_DIR[facing]}"' not in lines[got[0][3] - 1]:
                errors.append(f"道口灯 Facing {facing} / 外壳: 方向标签 {CROSS_DIR[facing]} 缺失")

    for facing in (2, 3, 4, 5):
        items = [it for (f, _), lst in parsed.items() if f == facing for it in lst]
        if not items:
            continue
        lo, hi = bbox_from_parsed(facing, items)
        span = [hi[i] - lo[i] for i in range(3)]
        if facing == 2:
            gap = 1.0 - hi[2]
        elif facing == 3:
            gap = lo[2]
        elif facing == 4:
            gap = 1.0 - hi[0]
        else:
            gap = lo[0]
        span_sorted = sorted(span)
        normal = mv(qmat(proto.QUAT[facing]), (0, 0, 1))
        d = proto.DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        print(f"道口灯 Facing {facing} ({proto.FRACING[facing]}): "
              f"span={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 距墙={gap:.4f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"道口灯 Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        if abs(span_sorted[0] - 0.2925) > TOL or abs(span_sorted[1] - 0.375) > TOL \
                or abs(span_sorted[2] - 1.0) > TOL:
            errors.append(f"道口灯 Facing {facing}: 包围盒 {span} != 1.0×0.375×0.2925")
        if dot < 0.999:
            errors.append(f"道口灯 Facing {facing}: 灯面没有朝外")

    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("道口灯 16 条 summon 与公式一致（外壳 glow/plain + 左/右红灯罩）× 4 朝向；"
          "包围盒 1.0×0.375×0.2925；4 个 1.0×1.0 交互箱")


# (width, height, 箱底 y, 生成器模块, 是否只要求纵向包住)；
# Minecraft 实体 bbox 以位置为**底面中心**，所以 interaction 的 y = 箱底。
# 13/24 是 1.0 宽的横板、而 width 同时作用于 x/z，用户要求"长边减半"→ 0.5 宽，
# 横向不再包住整块灯板（两端灯罩外侧要靠中心区域点击），只校验纵向包住。
WALL_INTERACT = {
    "airport_signal_interact": (0.5, 0.395, 0.3025, proto, (1,)),       # 13 机动车
    "airport_ped_interact": (0.395, 0.7075, 0.14625, pedestrian, (0, 1, 2)),  # 19 行人
    "airport_warn_interact": (0.395, 0.395, 0.3025, warn, (0, 1, 2)),       # 20 黄闪
    "airport_block_interact": (0.395, 0.7075, 0.14625, block, (0, 1, 2)),   # 21 A型
    "airport_entry_interact": (0.395, 0.875, 0.0625, entry, (0, 2)),           # 22 B型（不撑满一格高，只保灯罩区）
    "airport_cross_interact": (0.5, 0.395, 0.3025, cross, (1,)),        # 24 道口
}


def check_interaction_boxes():
    """墙面灯点击箱：每朝向 1 个、尺寸对、中心在灯体深度中心（BODY_CZ）、且完整包住灯体。

    "包住灯体"保证点得到的范围；"中心贴墙"保证箱子不凸到灯前空气里（防误触）。
    """
    errors = []
    lines = open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    seen = {}
    for lineno, line in enumerate(lines, 1):
        if "summon minecraft:interaction" not in line:
            continue
        tag = next((t for t in WALL_INTERACT if f'"{t}"' in line), None)
        if not tag:
            continue
        want_w, want_h, want_bottom, mod, cov_axes = WALL_INTERACT[tag]
        if "Facing:" not in line:
            errors.append(f"{tag} (line {lineno}): 缺 Facing，无法按朝向定位")
            continue
        facing = int(re.search(r"Facing:(\d)b", line).group(1))
        gw = float(re.search(r"width:([0-9.]+)f", line).group(1))
        gh = float(re.search(r"height:([0-9.]+)f", line).group(1))
        if abs(gw - want_w) > TOL or abs(gh - want_h) > TOL:
            errors.append(f"{tag} Facing {facing} (line {lineno}): 尺寸 {gw}×{gh} != {want_w}×{want_h}")
        m = re.search(r"interaction ~(-?[0-9.]+) ~(-?[0-9.]+) ~(-?[0-9.]+)", line)
        if not m:
            errors.append(f"{tag} (line {lineno}): 解析不到 interaction 相对坐标")
            continue
        pos = tuple(float(x) for x in m.groups())
        ex, ez = proto.interaction_center(facing)
        exp = (round(ex, 4), round(want_bottom, 4), round(ez, 4))
        if not close(pos, exp):
            errors.append(f"{tag} Facing {facing} (line {lineno}): 位置 {pos} != {exp}（y 应为箱底）")
        lo, hi = mod.bbox(facing)
        bmin = (pos[0] - gw / 2, pos[1], pos[2] - gw / 2)
        bmax = (pos[0] + gw / 2, pos[1] + gh, pos[2] + gw / 2)
        axes = cov_axes
        for i in axes:
            if bmin[i] > lo[i] + TOL or bmax[i] < hi[i] - TOL:
                errors.append(f"{tag} Facing {facing}: 点击箱盖不住灯体 axis{i} "
                              f"box[{bmin[i]:.3f},{bmax[i]:.3f}] bbox[{lo[i]:.3f},{hi[i]:.3f}]")
        seen.setdefault(tag, []).append(facing)
    for tag in WALL_INTERACT:
        got = sorted(set(seen.get(tag, [])))
        if got != [2, 3, 4, 5]:
            errors.append(f"{tag}: 朝向 {got} != [2, 3, 4, 5]")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("墙面灯点击箱：6 种 × 4 朝向，尺寸 / 位置（箱底 + 灯体深度中心）/ 完整包住灯体 全部通过")


if __name__ == "__main__":
    main()