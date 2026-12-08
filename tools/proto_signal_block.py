#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""混合灯具（docs/HYBRID-LAMP.md）：结构层原版方块 + 发光层原版方块（默认）—— 生成 / 自检 / 落盘。

用法：
    python tools/proto_signal_block.py              # 预览：四朝向 summon 命令 + 包围盒自检
    python tools/proto_signal_block.py --check      # 只自检（CI / 提交前）
    python tools/proto_signal_block.py --write      # 把信号灯段写进 convert_now.mcfunction
    python tools/proto_signal_block.py --variant cmd    # 对照：灯罩改用 CMD 30 玻璃模型

三层（HYBRID-LAMP.md §2）：
    ① 结构层  block_display + 原版方块   —— 不占档位、不需要资源包
    ② 发光层  item_display + CMD 30      —— 不占档位、需要资源包、只发光不照明
    ③ 交互层  interaction（沿用 26.3.0，来源框类型记在交互箱上）

推导（DISPLAY-RENDERING.md §2.1 / §2.2，HYBRID-LAMP.md §3.1.1）：
    block_display: 世界 = 实体位置 + T + R · S · v                 v ∈ [0,1]（方块模型坐标）
    item_display : 世界 = 实体位置 + T + R · ( Ry180 · (v − 0.5) )  v 为模型坐标（格）

多件拼装必须绕**灯心**旋转（不是各自绕自己中心）：
    C_lamp(d) = (0.5,0.5,0.5) − d · k,   k = 0.5 − g − h/2
    结构件 T = C_lamp(d) + R · ( C_p − C_lamp(南) − S/2 )
    发光件 T = C_lamp(d) + R · ( C_p − C_lamp(南) ) − R · (0.5,−0.5,0.5)
C_p 为南向规范布局里的件心；R 把南向布局转到朝向 d（南=单位，北=180°，东=+90°，西=−90°）。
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
HOUSING_H = 0.45       # 外壳高
K = 0.5 - GAP - H / 2  # 灯心沿朝向轴的偏移 = 0.38625（单模型版实测 0.386）

FRACING = {2: "北", 3: "南", 4: "西", 5: "东"}
FACING_TAG = {2: "airport_sig_n", 3: "airport_sig_s", 4: "airport_sig_w", 5: "airport_sig_e"}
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
OFF_SZ = (0.25, 0.25, 0.115)       # 灭灯罩：原版方块薄板
OFF_CZ = LENS_BACK + OFF_SZ[2] / 2
LIT_SZ = (0.25, 0.25, 0.125)       # 亮灯罩：lens_red 模型实际尺寸（4×4×2 px）
LIT_CZ = LENS_BACK + LIT_SZ[2] / 2

# 亮灯罩：默认用原版方块（零资源包）；--variant cmd 可换回 CMD 30 玻璃罩做对照
BLOCK_LENS = ("lens_lit_r", "block", "minecraft:red_concrete", (0.85, 0.5, OFF_CZ), OFF_SZ,
              "brightness:{block:15,sky:15},", "airport_sig_lens")
CMD_LENS = ("lens_lit_r", "item", "lens_red", (0.85, 0.5, LIT_CZ), LIT_SZ,
            "brightness:{block:15,sky:15},", "airport_sig_lens")

# name, layer, 外观, 南向件心, 尺寸, 额外 NBT, 部件标签
PIECES = [
    ("housing", "block", "minecraft:black_concrete", (0.5, 0.5, C0[2]), (HOUSING_W, HOUSING_H, H),
     "", "airport_sig_housing"),
    ("lens_off_l", "block", "minecraft:gray_concrete", (0.15, 0.5, OFF_CZ), OFF_SZ,
     "", "airport_sig_lens_off"),
    ("lens_off_m", "block", "minecraft:gray_concrete", (0.50, 0.5, OFF_CZ), OFF_SZ,
     "", "airport_sig_lens_off"),
    BLOCK_LENS,
]
CMD = {"lens_red": 30, "lens_yellow": 31, "lens_green": 32}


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


def pieces(variant="block"):
    out = list(PIECES)
    if variant == "cmd":
        out[3] = CMD_LENS
    return out


def c_lamp(facing):
    d = DIRV[facing]
    return (0.5 - K * d[0], 0.5 - K * d[1], 0.5 - K * d[2])


def placement(facing, piece):
    """返回 (T, R, 世界中心)。"""
    name, layer, look, cp, size, extra, part_tag = piece
    r = qmat(QUAT[facing])
    cl = c_lamp(facing)
    world_c = add(cl, mv(r, sub(cp, C0)))
    if layer == "block":
        t = sub(world_c, mv(r, tuple(s / 2 for s in size)))
    else:
        t = sub(world_c, mv(r, (0.5, -0.5, 0.5)))
    return t, QUAT[facing], world_c


# ---------- 格式化 ----------
def f1(x):
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def fq(x):
    """四元数用 8 位有效数字，避免 0.7071 这类截断误差。"""
    return f"{x:.8g}" + "f"


def vf(v):
    return "[" + ",".join(f1(x) for x in v) + "]"


def vq(v):
    return "[" + ",".join(fq(x) for x in v) + "]"


# ---------- 命令生成 ----------
def command(facing, piece, predicate, dx=0, dz=0, facing_tag=True):
    name, layer, look, cp, size, extra, part_tag = piece
    t, rot, _ = placement(facing, piece)
    tags = f'["airport_signal_v1","{part_tag}"'
    if facing_tag:
        tags += f',"{FACING_TAG[facing]}"'
    tags += "]"
    if layer == "block":
        body = (f'{{block_state:{{Name:"{look}"}},Tags:{tags},'
                f"transformation:{{translation:{vf(t)},left_rotation:{vq(rot)},right_rotation:[0f,0f,0f,1f],"
                f"scale:{vf(size)}}},")
        entity = "block_display"
    else:
        v = CMD[look]
        body = (f'{{item:{{id:"minecraft:paper",count:1,components:{{"minecraft:custom_model_data":{{floats:[{v}.0f]}}}}}},'
                f"Tags:{tags},"
                f"transformation:{{translation:{vf(t)},left_rotation:{vq(rot)},right_rotation:[0f,0f,0f,1f],"
                f"scale:[1f,1f,1f]}},")
        entity = "item_display"
    head = "align xyz run summon" if not predicate else f"execute {predicate} align xyz run summon"
    ox = "~" if dx == 0 else f"~{dx}"
    oz = "~" if dz == 0 else f"~{dz}"
    return f"{head} minecraft:{entity} {ox} ~ {oz} {body}{extra}view_range:4.0f}}"


def function_block():
    """写入 convert_now.mcfunction 的信号灯段。"""
    out = [
        "# ---- 机动车信号灯（全原版方块混合方案，26.13.0）----",
        "# 4 个 block_display：黑外壳 1.0×0.45×0.1875 + 2 块灰混凝土灭灯罩 + 红混凝土亮灯罩（全原版方块，零资源包）",
        "# 亮灯罩 red_concrete + brightness 全亮：只发光不照明（展示实体不参与光照）",
        "# 灯心 C_lamp(d) = (0.5,0.5,0.5) − d·k，k = 0.5 − 0.02 − 0.1875/2 = 0.38625；推导见 docs/HYBRID-LAMP.md §3.1.1",
        "# 以下 16 条数值由 tools/proto_signal_block.py 生成（同一公式），禁止手调；自检见 tools/check_transforms.py",
    ]
    for facing in (2, 3, 4, 5):
        out.append(f"# 朝{FRACING[facing]}（Facing {facing}）")
        pred = f"if entity @s[tag=airport_signal_v1,nbt={{Facing:{facing}b}}]"
        for piece in pieces("block"):
            out.append(command(facing, piece, pred))
    out += [
        "",
        "# 交互箱：1.0 宽 × 0.5 高，放格子中心；来源框类型记在交互箱上（一盏灯只有一个交互箱），回收时返还对应框",
        'execute if entity @s[tag=airport_signal_v1,tag=airport_src_glow] align xyz run summon minecraft:interaction ~0.5 ~0.25 ~0.5 '
        '{width:1.0f,height:0.5f,response:1b,Tags:["airport_lamp","airport_signal_interact","airport_src_glow"]}',
        'execute if entity @s[tag=airport_signal_v1,tag=airport_src_plain] align xyz run summon minecraft:interaction ~0.5 ~0.25 ~0.5 '
        '{width:1.0f,height:0.5f,response:1b,Tags:["airport_lamp","airport_signal_interact","airport_src_plain"]}',
        "",
    ]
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
def bbox(facing, variant):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in pieces(variant):
        name, layer, look, cp, size, extra, part_tag = piece
        if layer == "block":
            t, rot, _ = placement(facing, piece)
            r = qmat(rot)
            corners = [(cx, cy, cz) for cx in (0, size[0]) for cy in (0, size[1]) for cz in (0, size[2])]
            pts = [add(t, mv(r, c)) for c in corners]
        else:
            _, rot, wc = placement(facing, piece)
            pts = [add(wc, (sx * size[0] / 2, sy * size[1] / 2, sz * size[2] / 2))
                   for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
        for p in pts:
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
    return lo, hi


def expected(variant):
    """朝向 -> (lo, hi)，供 check_transforms.py 复用。"""
    return {facing: bbox(facing, variant) for facing in (2, 3, 4, 5)}


def check(variant, quiet=False):
    errors = []
    for facing in (2, 3, 4, 5):
        lo, hi = bbox(facing, variant)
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
    print("四朝向：距墙 / 高度 / 长边 / 朝向全部通过")


OFFSET = {2: (3, -1), 3: (3, 1), 4: (2, 0), 5: (4, 0)}


def at_block(facing, x, y, z, variant="block"):
    """绝对坐标：先清掉该角的旧件，再按当前参数生成一盏（调外观时快速迭代用）。

    注意：`execute positioned 3 -55 18` 的整数坐标会做「块中心校正」（落到 3.5/18.5），
    所以必须再 `align xyz` 回到方块角，kill 与 summon 共用同一个对齐后的位置。
    """
    base = f"execute positioned {x} {y} {z} align xyz"
    out = [f"# 原型灯 @ ({x},{y},{z}) Facing {facing}（{FRACING[facing]}） variant={variant}",
           f"{base} run kill @e[type=minecraft:block_display,tag=airport_signal_v1,distance=..0.1]",
           f"{base} run kill @e[type=minecraft:item_display,tag=airport_signal_v1,distance=..0.1]"]
    for piece in pieces(variant):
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
    variant = "cmd" if "--variant" in argv and "cmd" in argv else "block"
    quiet = "--quiet" in argv
    out_path = argv[argv.index("--out") + 1] if "--out" in argv else None
    if "--at" in argv:
        i = argv.index("--at")
        x, y, z = (int(v) for v in argv[i + 1:i + 4])
        facing = int(argv[argv.index("--facing") + 1]) if "--facing" in argv else 3
        check(variant, quiet or bool(out_path))
        if not quiet and not out_path:
            print(f"# variant = {variant}   k = {K:.5f}")
        emit(at_block(facing, x, y, z, variant), out_path)
        return

    print(f"# variant = {variant}   k = {K:.5f}")
    check(variant)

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
        for piece in pieces(variant):
            print(command(facing, piece, "", dx, dz, facing_tag=False))
    print("\n# 清理：kill @e[type=minecraft:block_display,tag=airport_signal_v1]")
    print("#       kill @e[type=minecraft:item_display,tag=airport_signal_v1]")


if __name__ == "__main__":
    main()
