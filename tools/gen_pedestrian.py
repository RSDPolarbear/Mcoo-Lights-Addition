#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人行横道信号灯（19 号）：墙面竖向双灯（上红下绿）+ 全高交互箱，生成/自检/落盘。

用法：
    python tools/gen_pedestrian.py            # 预览件表与包围盒
    python tools/gen_pedestrian.py --check    # 只自检
    python tools/gen_pedestrian.py --write    # 写回 convert_now.mcfunction

设计
----
* 墙面框（Facing 2/3/4/5），竖向双灯：上红、下绿，外壳 0.375 × 0.6875 × 0.1875。
* 灯罩 0.25 × 0.25 × 0.115；四边距与灯罩间隙都是 0.0625（1px），和机动车信号灯一致。
* 与同朝向机动车信号灯**同相**：同一面墙上，机动车绿/黄时行人绿，机动车红时行人红；
  行人横穿的是垂直方向的道路，那条路此时是红的，所以人车不冲突。
* 行人灯用普通灯回收路径：housing = airport_body + airport_src_*，灯罩 = airport_lens +
  airport_light_pedestrian；全高 interaction 走 take_lamp_floor/ take_lamp_corner。
* 因为灯高 0.9375、普通 0.5 高交互箱够不着上半部分，本灯自带 1.0 × 1.0 全高交互箱；
  write() 会把 convert_now 里普通灯的全局小箱改成跳过 airport_kind_pedestrian。

复用
----
几何常数与四朝向枢轴变换直接复用 tools/proto_signal_block.py（K / C0 / LENS_CZ /
placement），保证与机动车信号灯同一套渲染链公式，不复制魔数。
"""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import proto_signal_block as proto  # noqa: E402

START = "# ---- 人行横道信号灯（19 号）——tools/gen_pedestrian.py 生成，勿手改 ----"
END = "# ---- 人行横道信号灯结束 ----"
VEHICLE_MARK = "# ---- 机动车信号灯"

FRACING = proto.FRACING
DIRV = proto.DIRV
QUAT = proto.QUAT
# Facing 2/3 与 Z 轴机动车同向（朝南北），4/5 与 X 轴机动车同向（朝东西）
AXIS_TAG = {2: "airport_ped_axis_z", 3: "airport_ped_axis_z",
            4: "airport_ped_axis_x", 5: "airport_ped_axis_x"}

# 件：name, 方块, 南向件心, 尺寸, 颜色（None=外壳）, 固定标签, 分组键
HOUSING_W = 0.375
HOUSING_H = 0.6875
LENS = 0.25
HOUSING = ("housing", "minecraft:black_concrete", (0.5, 0.5, proto.C0[2]),
           (HOUSING_W, HOUSING_H, proto.H), None, ("airport_body",), "housing")
RED = ("red", "minecraft:red_concrete", (0.5, 0.65625, proto.LENS_CZ),
       (LENS, LENS, 0.115), "red",
       ("airport_lens", "airport_light_pedestrian", "airport_ped_lens", "airport_ped_red"), "red")
GREEN = ("green", "minecraft:lime_concrete", (0.5, 0.34375, proto.LENS_CZ),
         (LENS, LENS, 0.115), "green",
         ("airport_lens", "airport_light_pedestrian", "airport_ped_lens", "airport_ped_green"), "green")
PIECES = [HOUSING, RED, GREEN]


def initial_brightness(facing, color):
    """相位 0：Z 向行人绿，X 向行人红（与同朝向机动车灯同相）。"""
    if facing in (2, 3):
        return 15 if color == "green" else 2
    return 15 if color == "red" else 2


def command(facing, piece, predicate, src=None):
    name, look, cp, size, color, piece_tags, part_key = piece
    t, rot, _ = proto.placement(facing, piece)
    tag_list = ["airport_lamp"] + list(piece_tags) + [AXIS_TAG[facing]]
    extra = ""
    if color is None:
        if src not in ("glow", "plain"):
            sys.exit("外壳必须指定 src")
        tag_list.append(f"airport_src_{src}")
    else:
        bright = initial_brightness(facing, color)
        extra = f"brightness:{{block:{bright},sky:{bright}}},"
    tags = "[" + ",".join(f'"{x}"' for x in tag_list) + "]"
    body = (f'{{block_state:{{Name:"{look}"}},Tags:{tags},'
            f"transformation:{{translation:{proto.vf(t)},left_rotation:{proto.vq(rot)},"
            f"right_rotation:[0f,0f,0f,1f],scale:{proto.vf(size)}}},{extra}view_range:4.0f}}")
    head = "align xyz run summon" if not predicate else f"execute if entity @s[{predicate}] align xyz run summon"
    return f"{head} minecraft:block_display ~ ~ ~ {body}"


def interaction(facing, predicate):
    """0.5 × 0.75 贴合箱：中心挪到灯体深度中心（BODY_CZ），不再整格箱凸到灯前空气里（防误触）。"""
    cx, cy, cz = proto.interaction_center(facing, (0.5, 0.5, proto.BODY_CZ))
    return (f"execute if entity @s[{predicate}] align xyz run summon minecraft:interaction "
            f"~{proto.fnum(cx)} ~{proto.fnum(cy)} ~{proto.fnum(cz)} {{width:0.5f,height:0.75f,response:1b,"
            f'Tags:["airport_lamp","airport_ped_interact"]}}')


def region_lines():
    out = [START]
    for facing in (2, 3, 4, 5):
        out.append(f"# 朝{FRACING[facing]}（Facing {facing}）：上红 / 下绿，四边距 0.0625")
        pred = f"tag=airport_kind_pedestrian,nbt={{Facing:{facing}b}}"
        for src in ("glow", "plain"):
            out.append(command(facing, HOUSING, f"{pred},tag=airport_src_{src}", src))
        out.append(command(facing, RED, pred))
        out.append(command(facing, GREEN, pred))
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
    """南向规范布局：四边距 + 中间灯罩间隙。"""
    _, _, hcp, hsize, _, _, _ = HOUSING
    hx0, hx1 = hcp[0] - hsize[0] / 2, hcp[0] + hsize[0] / 2
    hy0, hy1 = hcp[1] - hsize[1] / 2, hcp[1] + hsize[1] / 2
    boxes = []
    for piece in (RED, GREEN):
        _, _, cp, size, _, _, _ = piece
        boxes.append((cp[0] - size[0] / 2, cp[0] + size[0] / 2,
                      cp[1] - size[1] / 2, cp[1] + size[1] / 2))
    boxes.sort(key=lambda b: b[2])  # 按 y 从下到上：green, red
    margins = (boxes[0][0] - hx0, hx1 - boxes[0][1],
               boxes[0][2] - hy0, hy1 - boxes[-1][3])
    gap = boxes[1][2] - boxes[0][3]
    return margins, gap


def check():
    errors = []
    if len(PIECES) != 3:
        errors.append(f"期望 3 件（外壳 + 红 + 绿），实际 {len(PIECES)}")
    margins, gap = margin_report()
    if max(margins) - min(margins) > 1e-9:
        errors.append(f"四边距不等宽：{margins}")
    if abs(gap - margins[0]) > 1e-9:
        errors.append(f"灯罩间隙 {gap:.4f} != 边距 {margins[0]:.4f}")
    print("四边边距（左/右/下/上）= " + " / ".join(f"{m:.4f}" for m in margins)
          + f"；灯罩间隙 = {gap:.4f}（等宽）")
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
        dot = sum(normal[i] * DIRV[facing][i] for i in range(3))
        print(f"Facing {facing} ({FRACING[facing]}): "
              f"x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}] "
              f"距墙={wall:.4f} 尺寸={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= wall <= 0.06):
            errors.append(f"Facing {facing}: 背面距墙 {wall:.4f} 不在 0.005~0.06")
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"Facing {facing}: 超出本格")
        if abs(span[1] - HOUSING_H) > 1e-4:
            errors.append(f"Facing {facing}: 高度 {span[1]:.4f} != {HOUSING_H}")
        if abs(min(span) - 0.2925) > 1e-4:
            errors.append(f"Facing {facing}: 最小边 {min(span):.4f} != 0.2925（厚度）")
        if dot < 0.999:
            errors.append(f"Facing {facing}: 灯面没有朝外 (dot={dot:.3f})")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：3 件 × 4 朝向，{HOUSING_W}×{HOUSING_H}×0.2925，四边距 0.0625")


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
        sys.exit("人行横道信号灯区域锚点只找到一半，未写入")
    try:
        idx = next(i for i, l in enumerate(lines) if l.startswith(VEHICLE_MARK))
    except StopIteration:
        sys.exit("找不到 '# ---- 机动车信号灯' 锚点，未写入")
    while idx > 0 and lines[idx - 1].strip() == "":
        lines.pop(idx - 1)
        idx -= 1
    lines = normalize(lines[:idx] + [""] + region_lines() + [""] + lines[idx:])

    # 普通灯的全局小箱跳过行人灯（行人灯自带 1.0×1.0 全高箱）
    changed = False
    for i, l in enumerate(lines):
        if l.startswith("execute unless entity @s[tag=airport_kind_signal]") and "interaction ~0.5 ~ ~0.5" in l:
            if "airport_kind_pedestrian" not in l:
                lines[i] = l.replace("execute unless entity @s[tag=airport_kind_signal]",
                                     "execute unless entity @s[tag=airport_kind_signal] "
                                     "unless entity @s[tag=airport_kind_pedestrian]", 1)
                changed = True
            break
    else:
        sys.exit("找不到全局交互箱行，未写入")
    if not changed and not any("airport_kind_pedestrian" in l and "interaction ~0.5 ~ ~0.5" in l
                               for l in lines):
        sys.exit("全局交互箱未包含行人灯排除条件，未写入")

    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：行人灯区域 {len(region_lines())} 行；"
          f"全局交互箱已跳过行人灯")


def main():
    print("# 人行横道信号灯（19 号）")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in region_lines()[:5]:
            print(line[:160] + " ...")


if __name__ == "__main__":
    main()
