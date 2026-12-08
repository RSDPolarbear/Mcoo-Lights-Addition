#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""道口信号灯（24 号）：墙面横向双红大板，左右检测矿车 → 交替闪 + 警铃。

用法：
    python tools/gen_crossing.py            # 预览件表与包围盒
    python tools/gen_crossing.py --check    # 只自检
    python tools/gen_crossing.py --write    # 写回 convert_now.mcfunction

设计
----
* 墙面框（Facing 2/3/4/5），横向大板：下界合金块外壳 1.0 × 0.375 × 0.1875
  + 左右两枚红灯罩 0.25 × 0.25 × 0.115（大间隔 0.375，像真道口的双红灯板）。
* 四边距 0.0625（1px），与机动车信号灯 / 行人灯 / 区段信号机同一套常数（proto_signal_block）：
  外壳厚度 0.1875、贴墙 0.02、灯罩嵌入外壳 0.01，所以 C0 与 LENS_CZ 直接复用。
* 功能：灯面朝机动车（路面），矿车沿灯板长边（左右）驶来。
  `crossing_state` 每 5 tick 在左右 ±48 格、前后 ±4、上下 ±2 的盒子里找 `#airport:trains`；
  有车 → 双红交替闪 + 每隔 1 秒响一次警铃；没车 → 两灯压暗（brightness 2）。
* 不用探测铁轨，纯距离检测（用户 2026-12-09 指定）。
* 回收走普通灯路径（0.2 格）；自带 1.0 × 1.0 整格交互箱，
  write() 给 convert_now 的全局 0.5 高小箱加 `unless tag=airport_kind_crossing`。

复用
----
几何常数与四朝向枢轴变换直接复用 tools/proto_signal_block.py（K / C0 / H / LENS_CZ /
placement），保证与机动车信号灯同一套渲染链公式，不复制魔数。
"""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import proto_signal_block as proto  # noqa: E402

START = "# ---- 道口信号灯（24 号）——tools/gen_crossing.py 生成，勿手改 ----"
END = "# ---- 道口信号灯结束 ----"
VEHICLE_MARK = "# ---- 机动车信号灯"

FRACING = proto.FRACING
QUAT = proto.QUAT

# 件：name, 方块, 南向件心, 尺寸, 颜色（None=外壳）, 固定标签, 分组键
HOUSING_W = 1.0
HOUSING_H = 0.375
LENS = 0.25
LENS_X = 0.1875          # 左灯心；右灯心 = 1 - 0.1875 = 0.8125（对称，间隔 0.375）
LENS_GAP = 1.0 - 2 * LENS_X - LENS

HOUSING = ("housing", "minecraft:netherite_block", (0.5, 0.5, proto.C0[2]),
           (HOUSING_W, HOUSING_H, proto.H), None,
           ("airport_body", "airport_cross_house"), "housing")
LENS_A = ("lens_a", "minecraft:red_concrete", (LENS_X, 0.5, proto.LENS_CZ),
          (LENS, LENS, 0.115), "red",
          ("airport_lens", "airport_light_crossing", "airport_cross_lens", "airport_cross_a"), "lens_a")
LENS_B = ("lens_b", "minecraft:red_concrete", (1.0 - LENS_X, 0.5, proto.LENS_CZ),
          (LENS, LENS, 0.115), "red",
          ("airport_lens", "airport_light_crossing", "airport_cross_lens", "airport_cross_b"), "lens_b")
PIECES = [HOUSING, LENS_A, LENS_B]

# 检测盒沿"灯板长边"：Facing 2/3 灯板长边是 X（南北向的墙），Facing 4/5 是 Z
AXIS_TAG = {2: "airport_cross_axis_x", 3: "airport_cross_axis_x",
            4: "airport_cross_axis_z", 5: "airport_cross_axis_z"}


def initial_brightness(piece):
    """待机：两枚红灯都压暗（2）；有车时由 crossing_blink 交替点亮。"""
    return 2 if piece[4] is not None else None


def command(facing, piece, predicate, src=None):
    name, look, cp, size, color, piece_tags, part_key = piece
    t, rot, _ = proto.placement(facing, piece)
    tag_list = ["airport_lamp"] + list(piece_tags)
    extra = ""
    if color is None:
        if src not in ("glow", "plain"):
            sys.exit("外壳必须指定 src")
        tag_list.append(f"airport_src_{src}")
        tag_list.append(AXIS_TAG[facing])
    else:
        bright = initial_brightness(piece)
        extra = f"brightness:{{block:{bright},sky:{bright}}},"
    tags = "[" + ",".join(f'"{x}"' for x in tag_list) + "]"
    body = (f'{{block_state:{{Name:"{look}"}},Tags:{tags},'
            f"transformation:{{translation:{proto.vf(t)},left_rotation:{proto.vq(rot)},"
            f"right_rotation:[0f,0f,0f,1f],scale:{proto.vf(size)}}},{extra}view_range:4.0f}}")
    head = "align xyz run summon" if not predicate else f"execute if entity @s[{predicate}] align xyz run summon"
    return f"{head} minecraft:block_display ~ ~ ~ {body}"


def interaction(facing, predicate):
    """1.0 × 0.5 贴合箱：宽板必须 1.0 宽（深度也只能 1.0），中心挪到灯体深度中心（BODY_CZ）防误触。"""
    cx, cy, cz = proto.interaction_center(facing, (0.5, 0.5, proto.BODY_CZ))
    return (f"execute if entity @s[{predicate}] align xyz run summon minecraft:interaction "
            f"~{proto.fnum(cx)} ~{proto.fnum(cy)} ~{proto.fnum(cz)} {{width:1.0f,height:0.5f,response:1b,"
            f'Tags:["airport_lamp","airport_cross_interact"]}}')


def region_lines():
    out = [START]
    for facing in (2, 3, 4, 5):
        out.append(f"# 朝{FRACING[facing]}（Facing {facing}）：横向双红大板，四边距 0.0625、灯距 0.375；"
                   f"待机两灯暗，左右 ±48 格有车 → 交替闪")
        pred = f"tag=airport_kind_crossing,nbt={{Facing:{facing}b}}"
        for src in ("glow", "plain"):
            out.append(command(facing, HOUSING, f"{pred},tag=airport_src_{src}", src))
        out.append(command(facing, LENS_A, pred))
        out.append(command(facing, LENS_B, pred))
        out.append(interaction(facing, pred))
    out.append(END)
    return out


def bbox(facing):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in PIECES:
        t, rot, _ = proto.placement(facing, piece)
        r = proto.qmat(rot)
        size = piece[3]
        corners = [(cx, cy, cz) for cx in (0, size[0]) for cy in (0, size[1]) for cz in (0, size[2])]
        for p in [proto.add(t, proto.mv(r, c)) for c in corners]:
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    return lo, hi


def margin_report():
    """南向规范布局：四边距（灯罩到外壳四边）与左右灯距。"""
    _, _, hcp, hsize, _, _, _ = HOUSING
    hx0, hx1 = hcp[0] - hsize[0] / 2, hcp[0] + hsize[0] / 2
    hy0, hy1 = hcp[1] - hsize[1] / 2, hcp[1] + hsize[1] / 2
    boxes = []
    for piece in (LENS_A, LENS_B):
        _, _, cp, size, _, _, _ = piece
        boxes.append((cp[0] - size[0] / 2, cp[0] + size[0] / 2,
                      cp[1] - size[1] / 2, cp[1] + size[1] / 2))
    boxes.sort(key=lambda b: b[0])
    margins = (boxes[0][0] - hx0, hx1 - boxes[-1][1],
               min(b[2] for b in boxes) - hy0, hy1 - max(b[3] for b in boxes))
    return margins, boxes[1][0] - boxes[0][1]


def check():
    errors = []
    if len(PIECES) != 3:
        errors.append(f"期望 3 件（外壳 + 左右红灯罩），实际 {len(PIECES)}")
    margins, gap = margin_report()
    if max(margins) - min(margins) > 1e-9:
        errors.append(f"四边距不等宽：{margins}")
    if abs(gap - LENS_GAP) > 1e-9:
        errors.append(f"左右灯距 {gap:.4f} != {LENS_GAP:.4f}")
    print("四边边距（左/右/下/上）= " + " / ".join(f"{m:.4f}" for m in margins)
          + f"（等宽）；左右灯距 = {gap:.4f}")
    for facing in (2, 3, 4, 5):
        lo, hi = bbox(facing)
        if facing == 2:
            wall = 1.0 - hi[2]
        elif facing == 3:
            wall = lo[2]
        elif facing == 4:
            wall = 1.0 - hi[0]
        else:
            wall = lo[0]
        span = [hi[i] - lo[i] for i in range(3)]
        normal = proto.mv(proto.qmat(QUAT[facing]), (0, 0, 1))
        d = proto.DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        print(f"Facing {facing} ({FRACING[facing]}): "
              f"x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}] "
              f"距墙={wall:.4f} 尺寸={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= wall <= 0.06):
            errors.append(f"Facing {facing}: 背面距墙 {wall:.4f} 不在 0.005~0.06")
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"Facing {facing}: 超出本格")
        face = sorted(span)
        if (abs(face[0] - 0.2925) > 1e-4 or abs(face[1] - HOUSING_H) > 1e-4
                or abs(face[2] - HOUSING_W) > 1e-4):
            errors.append(f"Facing {facing}: 包围盒 {span[0]:.4f}×{span[1]:.4f}×{span[2]:.4f} "
                          f"!= {HOUSING_W}×{HOUSING_H}×0.2925")
        if dot < 0.999:
            errors.append(f"Facing {facing}: 灯面没有朝外 (dot={dot:.3f})")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：3 件 × 4 朝向，{HOUSING_W}×{HOUSING_H}×0.2925，四边距 0.0625、灯距 {LENS_GAP}")


def normalize(lines):
    out = []
    for l in lines:
        if l.strip() == "" and out and out[-1].strip() == "":
            continue
        out.append(l)
    return out


def write():
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    if START in lines and END in lines:
        s, e = lines.index(START), lines.index(END)
        lines = lines[:s] + lines[e + 1:]
    elif START in lines or END in lines:
        sys.exit("道口信号灯区域锚点只找到一半，未写入")
    try:
        idx = next(i for i, l in enumerate(lines) if l.startswith(VEHICLE_MARK))
    except StopIteration:
        sys.exit("找不到 '# ---- 机动车信号灯' 锚点，未写入")
    while idx > 0 and lines[idx - 1].strip() == "":
        lines.pop(idx - 1)
        idx -= 1
    lines = normalize(lines[:idx] + [""] + region_lines() + [""] + lines[idx:])

    # 普通灯的全局 0.5 高小箱跳过道口灯（道口灯自带 1.0×1.0 整格箱）
    changed = False
    for i, l in enumerate(lines):
        if (l.startswith("execute unless entity @s[tag=airport_kind_signal]")
                and "interaction ~0.5 ~ ~0.5" in l):
            if "airport_kind_crossing" not in l:
                lines[i] = l.replace(
                    " align xyz run summon minecraft:interaction",
                    " unless entity @s[tag=airport_kind_crossing] "
                    "align xyz run summon minecraft:interaction", 1)
                changed = True
            break
    else:
        sys.exit("找不到全局交互箱行，未写入")
    if not changed and not any("airport_kind_crossing" in l and "interaction ~0.5 ~ ~0.5" in l
                               for l in lines):
        sys.exit("全局交互箱未包含道口灯排除条件，未写入")

    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：道口灯区域 {len(region_lines())} 行；"
          f"全局交互箱已跳过道口灯")


def main():
    print("# 道口信号灯（24 号）")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in region_lines()[:5]:
            print(line[:160] + " ...")


if __name__ == "__main__":
    main()
