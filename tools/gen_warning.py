#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""黄闪警示灯（20 号）：墙面单灯头（黄），1 Hz 常闪，生成/自检/落盘。

用法：
    python tools/gen_warning.py            # 预览件表与包围盒
    python tools/gen_warning.py --check    # 只自检
    python tools/gen_warning.py --write    # 写回 convert_now.mcfunction

设计
----
* 墙面框（Facing 2/3/4/5），单灯头：黑外壳 0.375 × 0.375 × 0.1875 + 黄色灯罩 0.25 × 0.25 × 0.115。
* 四边距 0.0625（1px），与机动车信号灯 / 行人灯同一套常数（proto_signal_block）：
  外壳厚度 0.1875、贴墙 0.02、灯罩嵌入外壳 0.01，所以 C_lamp 与 LENS_CZ 直接复用。
* 闪烁：warning_blink.mcfunction，4 拍 × 5 tick = 1s；2 拍亮（0.5s）/ 2 拍灭（0.5s），亮 15 / 灭 2。
* 回收走普通灯路径（0.2 格）；自带 1.0 × 1.0 交互箱，
  write() 给 convert_now 的全局 0.5 高小箱加 `unless tag=airport_kind_warning`。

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

START = "# ---- 黄闪警示灯（20 号）——tools/gen_warning.py 生成，勿手改 ----"
END = "# ---- 黄闪警示灯结束 ----"
VEHICLE_MARK = "# ---- 机动车信号灯"

FRACING = proto.FRACING
DIRV = proto.DIRV
QUAT = proto.QUAT

# 件：name, 方块, 南向件心, 尺寸, 颜色（None=外壳）, 固定标签, 分组键
HOUSING_W = 0.375
HOUSING_H = 0.375
LENS = 0.25
HOUSING = ("housing", "minecraft:black_concrete", (0.5, 0.5, proto.C0[2]),
           (HOUSING_W, HOUSING_H, proto.H), None,
           ("airport_body", "airport_warn_housing"), "housing")
YELLOW = ("lens", "minecraft:yellow_concrete", (0.5, 0.5, proto.LENS_CZ),
          (LENS, LENS, 0.115), "yellow",
          ("airport_lens", "airport_light_warning", "airport_warn_lens"), "lens")
PIECES = [HOUSING, YELLOW]


def initial_brightness(piece):
    """相位 0 = 亮：黄闪灯单灯头只有 15 / 2 两态。"""
    return 15 if piece[4] is not None else None


def command(facing, piece, predicate, src=None):
    name, look, cp, size, color, piece_tags, part_key = piece
    t, rot, _ = proto.placement(facing, piece)
    tag_list = ["airport_lamp"] + list(piece_tags)
    extra = ""
    if color is None:
        if src not in ("glow", "plain"):
            sys.exit("外壳必须指定 src")
        tag_list.append(f"airport_src_{src}")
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
    """0.5 × 0.5 贴合箱：中心挪到灯体深度中心（BODY_CZ），不再整格箱凸到灯前空气里（防误触）。"""
    cx, cy, cz = proto.interaction_center(facing, (0.5, 0.5, proto.BODY_CZ))
    return (f"execute if entity @s[{predicate}] align xyz run summon minecraft:interaction "
            f"~{proto.fnum(cx)} ~{proto.fnum(cy)} ~{proto.fnum(cz)} {{width:0.5f,height:0.5f,response:1b,"
            f'Tags:["airport_lamp","airport_warn_interact"]}}')


def region_lines():
    out = [START]
    for facing in (2, 3, 4, 5):
        out.append(f"# 朝{FRACING[facing]}（Facing {facing}）：单灯头，四边距 0.0625，初始亮")
        pred = f"tag=airport_kind_warning,nbt={{Facing:{facing}b}}"
        for src in ("glow", "plain"):
            out.append(command(facing, HOUSING, f"{pred},tag=airport_src_{src}", src))
        out.append(command(facing, YELLOW, pred))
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
    """南向规范布局：四边距（灯罩到外壳四边）。"""
    _, _, hcp, hsize, _, _, _ = HOUSING
    hx0, hx1 = hcp[0] - hsize[0] / 2, hcp[0] + hsize[0] / 2
    hy0, hy1 = hcp[1] - hsize[1] / 2, hcp[1] + hsize[1] / 2
    _, _, cp, size, _, _, _ = YELLOW
    return (cp[0] - size[0] / 2 - hx0, hx1 - (cp[0] + size[0] / 2),
            cp[1] - size[1] / 2 - hy0, hy1 - (cp[1] + size[1] / 2))


def check():
    errors = []
    if len(PIECES) != 2:
        errors.append(f"期望 2 件（外壳 + 黄灯罩），实际 {len(PIECES)}")
    margins = margin_report()
    if max(margins) - min(margins) > 1e-9:
        errors.append(f"四边距不等宽：{margins}")
    print("四边边距（左/右/下/上）= " + " / ".join(f"{m:.4f}" for m in margins) + "（等宽）")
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
        # 正面 = 两个 0.375（水平/竖直两条边，随朝向换轴），法向 = 0.2925
        face = sorted(span)
        if abs(face[0] - 0.2925) > 1e-4 or abs(face[1] - HOUSING_W) > 1e-4 or abs(face[2] - HOUSING_H) > 1e-4:
            errors.append(f"Facing {facing}: 包围盒 {span[0]:.4f}×{span[1]:.4f}×{span[2]:.4f} "
                          f"!= {HOUSING_W}×{HOUSING_H}×0.2925")
        if dot < 0.999:
            errors.append(f"Facing {facing}: 灯面没有朝外 (dot={dot:.3f})")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：2 件 × 4 朝向，{HOUSING_W}×{HOUSING_H}×0.2925，四边距 0.0625")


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
        sys.exit("黄闪警示灯区域锚点只找到一半，未写入")
    try:
        idx = next(i for i, l in enumerate(lines) if l.startswith(VEHICLE_MARK))
    except StopIteration:
        sys.exit("找不到 '# ---- 机动车信号灯' 锚点，未写入")
    while idx > 0 and lines[idx - 1].strip() == "":
        lines.pop(idx - 1)
        idx -= 1
    lines = normalize(lines[:idx] + [""] + region_lines() + [""] + lines[idx:])

    # 普通灯的全局 0.5 高小箱跳过黄闪灯（黄闪灯自带 1.0×1.0 整格箱）
    changed = False
    for i, l in enumerate(lines):
        if (l.startswith("execute unless entity @s[tag=airport_kind_signal]")
                and "interaction ~0.5 ~ ~0.5" in l):
            if "airport_kind_warning" not in l:
                lines[i] = l.replace(
                    " align xyz run summon minecraft:interaction",
                    " unless entity @s[tag=airport_kind_warning] "
                    "align xyz run summon minecraft:interaction", 1)
                changed = True
            break
    else:
        sys.exit("找不到全局交互箱行，未写入")
    if not changed and not any("airport_kind_warning" in l and "interaction ~0.5 ~ ~0.5" in l
                               for l in lines):
        sys.exit("全局交互箱未包含黄闪灯排除条件，未写入")

    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：黄闪灯区域 {len(region_lines())} 行；"
          f"全局交互箱已跳过黄闪灯")


def main():
    print("# 黄闪警示灯（20 号）")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in region_lines()[:5]:
            print(line[:160] + " ...")


if __name__ == "__main__":
    main()
