#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""机动车信号灯（三色循环）：结构件 + 红/黄/绿三色灯罩，生成 / 自检 / 落盘。

用法：
    python tools/proto_signal_block.py              # 预览：四朝向 summon 命令 + 包围盒自检
    python tools/proto_signal_block.py --check      # 只自检（CI / 提交前）
    python tools/proto_signal_block.py --write      # 把信号灯段写进 convert_now.mcfunction
    python tools/proto_signal_block.py --at x y z --facing 3   # 原地预览一盏

几何（DISPLAY-RENDERING.md §2.1，HYBRID-LAMP.md §3.1.1）：
    block_display: 世界 = 实体位置 + T + R · S · v                 v ∈ [0,1]（方块模型坐标）
    C_lamp(d) = (0.5,0.5,0.5) − d · k,   k = 0.5 − g − h/2
    T = C_lamp(d) + R · ( C_p − C_lamp(南) − S/2 )
    C_p 为南向规范布局里的件心；R 把南向布局转到朝向 d（南=单位，北=180°，东=+90°，西=−90°）。

三色灯罩（面向灯面，左→右：红 / 黄 / 绿）：
    红 = red_concrete、黄 = yellow_concrete、绿 = lime_concrete；各 0.25 × 0.25 × 0.115。
    初始亮度：绿 15（亮），红/黄 2（暗）；之后由 vehicle_signal_cycle.mcfunction 每 5 tick 切换：
    绿常亮 10s → 黄闪 3s（0.5s 亮/0.5s 灭，共 3 闪）→ 红常亮 5s，18s 一循环。
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
START_MARK = "# ---- 机动车信号灯"
END_MARK = "# 清空框里的物品"

GAP = 0.02             # 灯背面距墙面（格）
H = 0.1875             # 外壳厚度 = 3/16 格
HOUSING_W = 1.0        # 外壳长边：整灯正好 1 格宽，不再伸出本格
HOUSING_H = 0.375      # 外壳高 = 6/16 格（灯罩 4px + 上下各 1px 边距）
K = 0.5 - GAP - H / 2  # 灯心沿朝向轴的偏移 = 0.38625（单模型版实测 0.386）

FRACING = {2: "北", 3: "南", 4: "西", 5: "东"}
FACING_TAG = {2: "airport_sig_n", 3: "airport_sig_s", 4: "airport_sig_w", 5: "airport_sig_e"}
# 两轴交替：Facing 2/3 管南北向（Z 轴），Facing 4/5 管东西向（X 轴）
AXIS_TAG = {2: "airport_sig_axis_z", 3: "airport_sig_axis_z",
            4: "airport_sig_axis_x", 5: "airport_sig_axis_x"}
DIRV = {2: (0, 0, -1), 3: (0, 0, 1), 4: (-1, 0, 0), 5: (1, 0, 0)}
QUAT = {
    2: (0.0, 1.0, 0.0, 0.0),
    3: (0.0, 0.0, 0.0, 1.0),
    4: (0.0, -0.70710678, 0.0, 0.70710678),
    5: (0.0, 0.70710678, 0.0, 0.70710678),
}
C0 = (0.5, 0.5, 0.5 - K)  # 南向灯心 = (0.5, 0.5, 0.11375)

HOUSING_Z = C0[2] + H / 2          # 外壳正面 z
LENS_BACK = HOUSING_Z - 0.01       # 灯罩背面嵌入外壳 0.01，避免共面
LENS_SZ = (0.25, 0.25, 0.115)      # 三色灯罩：原版方块薄板
LENS_CZ = LENS_BACK + LENS_SZ[2] / 2

# 灯体深度范围 [贴墙 GAP, 灯罩正面] 的中心：交互箱中心用（26.24.1 起不再放格子中心）
BODY_CZ = (GAP + LENS_BACK + LENS_SZ[2]) / 2   # (0.02 + 0.3125) / 2 = 0.16625

# name, 方块, 南向件心, 尺寸, 颜色（None=外壳）, 部件标签, 唯一分组标签
PIECES = [
    ("housing", "minecraft:black_concrete", (0.5, 0.5, C0[2]), (HOUSING_W, HOUSING_H, H),
     None, ("airport_sig_housing",), "airport_sig_housing"),
    ("lens_red", "minecraft:red_concrete", (0.1875, 0.5, LENS_CZ), LENS_SZ,
     "red", ("airport_sig_lens", "airport_sig_red"), "airport_sig_red"),
    ("lens_yellow", "minecraft:yellow_concrete", (0.50, 0.5, LENS_CZ), LENS_SZ,
     "yellow", ("airport_sig_lens", "airport_sig_yellow"), "airport_sig_yellow"),
    ("lens_green", "minecraft:lime_concrete", (0.8125, 0.5, LENS_CZ), LENS_SZ,
     "green", ("airport_sig_lens", "airport_sig_green"), "airport_sig_green"),
]


def initial_brightness(facing, color):
    """相位 0：Z 轴（2/3）绿亮，X 轴（4/5）红亮；其余灯罩暗。"""
    if facing in (2, 3):
        return 15 if color == "green" else 2
    return 15 if color == "red" else 2


# ---------- 向量 / 四元数 ----------
def qmat(q):
    x, y, z, w = q
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


def mv(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def add(a, b):
    return tuple(a[i] + b[i] for i in range(3))


def sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def pieces():
    return PIECES


def c_lamp(facing):
    d = DIRV[facing]
    return (0.5 - K * d[0], 0.5 - K * d[1], 0.5 - K * d[2])


def interaction_center(facing, cp=(0.5, 0.5, BODY_CZ)):
    """interaction 实体的**水平中心**（x/z）；y 不用这里——命中盒以实体位置为底面中心。

    点击箱是轴对齐方柱（width 同时作用于 x/z），水平中心必须跟着灯的朝向挪到贴墙那一侧，
    否则箱子会凸出到灯前的空气里（用户 2026-12-09 反馈容易误触）。
    """
    r = qmat(QUAT[facing])
    c = add(c_lamp(facing), mv(r, sub(cp, C0)))
    return c[0], c[2]


# 点击箱（26.24.2 起）：Minecraft 实体的 bbox 以位置为**底面中心**，
# 所以 interaction 的 y 要给"箱底"，不是"箱心"——之前按箱心写，整箱整体高了半个箱高（用户 2026-12-09 反馈"靠上"）。
# 13 号灯体 y 0.3125~0.6875 → 箱底 0.3025、箱高 0.395、宽 1.0（灯体正好 1.0 宽）
BOX_W = 1.0
BOX_H = 0.395
BOX_BOTTOM = 0.3025


def placement(facing, piece):
    """返回 (T, R, 世界中心)。四件全是 block_display。"""
    name, look, cp, size, color, tags, part_key = piece
    r = qmat(QUAT[facing])
    cl = c_lamp(facing)
    world_c = add(cl, mv(r, sub(cp, C0)))
    t = sub(world_c, mv(r, tuple(s / 2 for s in size)))
    return t, QUAT[facing], world_c


# ---------- 格式化 ----------
def f1(x):
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def fnum(x):
    """相对坐标用：不带 f 后缀（`~0.5f` 不是合法坐标）。"""
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def fq(x):
    """四元数用 8 位有效数字，避免 0.7071 这类截断误差。"""
    return f"{x:.8g}" + "f"


def vf(v):
    return "[" + ",".join(f1(x) for x in v) + "]"


def vq(v):
    return "[" + ",".join(fq(x) for x in v) + "]"


# ---------- 命令生成 ----------
def command(facing, piece, predicate, dx=0, dz=0, facing_tag=True):
    name, look, cp, size, color, piece_tags, part_key = piece
    t, rot, _ = placement(facing, piece)
    tag_list = ["airport_signal_v1"] + list(piece_tags) + [AXIS_TAG[facing]]
    if facing_tag:
        tag_list.append(FACING_TAG[facing])
    tags = "[" + ",".join(f'"{x}"' for x in tag_list) + "]"
    if color is None:
        extra = ""
    else:
        bright = initial_brightness(facing, color)
        extra = f"brightness:{{block:{bright},sky:{bright}}},"
    body = (f'{{block_state:{{Name:"{look}"}},Tags:{tags},'
            f"transformation:{{translation:{vf(t)},left_rotation:{vq(rot)},right_rotation:[0f,0f,0f,1f],"
            f"scale:{vf(size)}}},")
    head = "align xyz run summon" if not predicate else f"execute {predicate} align xyz run summon"
    ox = "~" if dx == 0 else f"~{dx}"
    oz = "~" if dz == 0 else f"~{dz}"
    return f"{head} minecraft:block_display {ox} ~ {oz} {body}{extra}view_range:4.0f}}"


def function_block():
    """写入 convert_now.mcfunction 的信号灯段。"""
    out = [
        "# ---- 机动车信号灯（全原版方块混合方案，26.16.0）----",
        "# 4 个 block_display：黑外壳 1.0×0.375×0.1875 + 红/黄/绿三色灯罩（各 0.25×0.25×0.115，全原版方块）",
        "# 四边等距：外壳 16×6px，灯罩 4×4px，左右/上下边距与灯罩间隙均为 1px = 0.0625 格",
        "# 两轴交替：Facing 2/3 为 Z 轴（南北向），Facing 4/5 为 X 轴（东西向）；相位相反",
        "# 20s 两相位：Z 绿7s+黄3s / X 红10s，然后 X 绿7s+黄3s / Z 红10s；由 vehicle_signal_cycle 每 5 tick 驱动",
        "# 初始：Z 轴绿灯亮、X 轴红灯亮（相位 0）；灯罩保留颜色，只切 brightness 15/2",
        "# 灯心 C_lamp(d) = (0.5,0.5,0.5) − d·k，k = 0.5 − 0.02 − 0.1875/2 = 0.38625；推导见 docs/HYBRID-LAMP.md §3.1.1",
        "# 以下 16 条数值由 tools/proto_signal_block.py 生成（同一公式），禁止手调；自检见 tools/check_transforms.py",
    ]
    for facing in (2, 3, 4, 5):
        out.append(f"# 朝{FRACING[facing]}（Facing {facing}）")
        pred = f"if entity @s[tag=airport_signal_v1,nbt={{Facing:{facing}b}}]"
        for piece in pieces():
            out.append(command(facing, piece, pred))
    out += [
        "",
        "# 交互箱：1.0 宽 × 0.5 高，中心贴灯体深度（BODY_CZ），不再放格子中心（防凸到灯前空气里误触）；",
        "# 来源框类型记在交互箱上（一盏灯只有一个交互箱），回收时返还对应框；位置随朝向翻",
    ]
    for facing in (2, 3, 4, 5):
        cx, cz = interaction_center(facing)
        for src in ("glow", "plain"):
            out.append(
                f'execute if entity @s[tag=airport_signal_v1,nbt={{Facing:{facing}b}},tag=airport_src_{src}] '
                f"align xyz run summon minecraft:interaction "
                f"~{fnum(cx)} ~{fnum(BOX_BOTTOM)} ~{fnum(cz)} {{width:{f1(BOX_W)},height:{f1(BOX_H)},response:1b,"
                f'Tags:["airport_lamp","airport_signal_interact","airport_src_{src}"]}}')
    out += [""]
    return out


def write_datapack():
    with open(CONVERT_NOW, encoding="utf-8") as f:
        lines = f.read().splitlines()
    i = next(k for k, line in enumerate(lines) if line.startswith(START_MARK))
    j = next(k for k, line in enumerate(lines) if line.startswith(END_MARK))
    out = lines[:i] + function_block() + lines[j:]
    with open(CONVERT_NOW, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：替换第 {i + 1}~{j} 行")


# ---------- 自检 ----------
def bbox(facing):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in pieces():
        name, look, cp, size, color, tags, part_key = piece
        t, rot, _ = placement(facing, piece)
        r = qmat(rot)
        corners = [(cx, cy, cz) for cx in (0, size[0]) for cy in (0, size[1]) for cz in (0, size[2])]
        for p in [add(t, mv(r, c)) for c in corners]:
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    return lo, hi


def expected():
    """朝向 -> (lo, hi)，供 check_transforms.py 复用。"""
    return {facing: bbox(facing) for facing in (2, 3, 4, 5)}


def margin_report():
    """南向规范布局的四边边距与灯罩间隙（件表坐标）。"""
    housing = next(p for p in PIECES if p[0] == "housing")
    lenses = [p for p in PIECES if p[0].startswith("lens_")]
    _, _, hcp, hsize, _, _, _ = housing
    hx0, hx1 = hcp[0] - hsize[0] / 2, hcp[0] + hsize[0] / 2
    hy0, hy1 = hcp[1] - hsize[1] / 2, hcp[1] + hsize[1] / 2
    boxes = []
    for piece in lenses:
        _, _, cp, size, _, _, _ = piece
        boxes.append((cp[0] - size[0] / 2, cp[0] + size[0] / 2,
                      cp[1] - size[1] / 2, cp[1] + size[1] / 2))
    boxes.sort(key=lambda b: b[0])
    margins = (boxes[0][0] - hx0, hx1 - boxes[-1][1],
               min(b[2] for b in boxes) - hy0, hy1 - max(b[3] for b in boxes))
    gaps = [boxes[i + 1][0] - boxes[i][1] for i in range(len(boxes) - 1)]
    return margins, gaps


def check(quiet=False):
    errors = []
    if len(PIECES) != 4:
        errors.append(f"期望 4 件（外壳 + 红/黄/绿），实际 {len(PIECES)}")
    margins, gaps = margin_report()
    if max(margins) - min(margins) > 1e-9:
        errors.append(f"四边边距不等宽：{margins}")
    if any(abs(g - margins[0]) > 1e-9 for g in gaps):
        errors.append(f"灯罩间隙 {gaps} 与边距 {margins[0]} 不等")
    if not quiet:
        print("四边边距（左/右/下/上）= " + " / ".join(f"{m:.4f}" for m in margins)
              + "；灯罩间隙 = " + " / ".join(f"{g:.4f}" for g in gaps) + "（等宽）")
    for facing in (2, 3, 4, 5):
        lo, hi = bbox(facing)
        if facing == 2:
            gap = 1.0 - hi[2]
        elif facing == 3:
            gap = lo[2]
        elif facing == 4:
            gap = 1.0 - hi[0]
        else:
            gap = lo[0]
        span = [hi[i] - lo[i] for i in range(3)]
        normal = mv(qmat(QUAT[facing]), (0, 0, 1))
        d = DIRV[facing]
        dot = sum(normal[i] * d[i] for i in range(3))
        if not quiet:
            print(f"Facing {facing} ({FRACING[facing]}): "
                  f"x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}] "
                  f"距墙={gap:.4f} 尺寸={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} 灯面·朝向={dot:.3f}")
        if not (0.005 <= gap <= 0.06):
            errors.append(f"Facing {facing}: 背面距墙 {gap:.4f} 不在 0.005~0.06")
        if abs(span[1] - HOUSING_H) > 1e-4:
            errors.append(f"Facing {facing}: 高度 {span[1]:.4f} != {HOUSING_H}")
        if abs(max(span) - HOUSING_W) > 1e-4:
            errors.append(f"Facing {facing}: 长边 {max(span):.4f} != {HOUSING_W}")
        if dot < 0.999:
            errors.append(f"Facing {facing}: 灯面没有朝外 (dot={dot:.3f})")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print("四朝向：距墙 / 高度 / 长边 / 朝向全部通过（4 件：外壳 + 红/黄/绿）；四边距等宽")


OFFSET = {2: (3, -1), 3: (3, 1), 4: (2, 0), 5: (4, 0)}


def at_block(facing, x, y, z):
    """绝对坐标：先清掉该角的旧件，再按当前参数生成一盏（调外观时快速迭代用）。

    注意：`execute positioned 3 -55 18` 的整数坐标会做「块中心校正」（落到 3.5/18.5），
    所以必须再 `align xyz` 回到方块角，kill 与 summon 共用同一个对齐后的位置。
    """
    base = f"execute positioned {x} {y} {z} align xyz"
    out = [f"# 原型灯 @ ({x},{y},{z}) Facing {facing}（{FRACING[facing]}）",
           f"{base} run kill @e[type=minecraft:block_display,tag=airport_signal_v1,distance=..0.1]"]
    for piece in pieces():
        out.append(command(facing, piece, None, 0, 0, facing_tag=True).replace(
            "align xyz run summon", f"{base} run summon"))
    return out


def emit(lines, out_path):
    text = "\n".join(lines) + "\n"
    if out_path:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print(f"written {len(lines)} lines -> {out_path}")
    else:
        print(text, end="")


def main():
    argv = sys.argv[1:]
    quiet = "--quiet" in argv
    out_path = argv[argv.index("--out") + 1] if "--out" in argv else None
    if "--at" in argv:
        i = argv.index("--at")
        x, y, z = (int(v) for v in argv[i + 1:i + 4])
        facing = int(argv[argv.index("--facing") + 1]) if "--facing" in argv else 3
        check(quiet or bool(out_path))
        if not quiet and not out_path:
            print(f"# k = {K:.5f}")
        emit(at_block(facing, x, y, z), out_path)
        return

    print(f"# k = {K:.5f}")
    check(quiet)

    if "--write" in sys.argv:
        write_datapack()
        return

    if "--check" in sys.argv:
        return

    print("\n# ===== 预览：柱 + 四朝向原型灯（相对你当前位置；站在平地上执行）=====")
    print("setblock ~3 ~ ~ minecraft:stone")
    for facing in (2, 3, 4, 5):
        dx, dz = OFFSET[facing]
        print(f"\n# --- Facing {facing}（{FRACING[facing]}）→ 格 ~{dx} ~ ~{dz} ---")
        for piece in pieces():
            print(command(facing, piece, "", dx, dz, facing_tag=False))
    print("\n# 清理：kill @e[type=minecraft:block_display,tag=airport_signal_v1]")


if __name__ == "__main__":
    main()
