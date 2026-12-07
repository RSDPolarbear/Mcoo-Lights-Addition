#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跑道警戒灯（14 号）：黄黑条纹底座 + 两个黄灯头交替闪，全原版方块。

用法：
    python tools/gen_guard.py            # 预览件表与四朝向包围盒
    python tools/gen_guard.py --check    # 只自检
    python tools/gen_guard.py --write    # 写回 convert_now.mcfunction

几何推导（铁律四）
------------------
1. 先在**基准朝向 r0**（长边沿 X）定件表：所有件都是轴对齐长方体，
   记件心 C、尺寸 S（单位格，键位是方块内坐标 0..1）。
2. 其余三朝向 = 把件绕**方块竖直中轴** (x,z) = (0.5, 0.5) 旋转 90° 的整数倍。
   轴对齐长方体转 90° 仍是轴对齐长方体，所以只需要：
       C' = center + R(a)·(C − center)，  S' = (S_z, S_y, S_x)（转 90/270 时交换）
       R(a) = [[cos a, sin a], [−sin a, cos a]]（对 (x, z) 平面）
3. 朝向角与端灯一致（convert_end_red 的 yaw 分档）：
       r0 = 0°（南）、r90 = −90°、r180 = 180°、r270 = +90°
   这样同一个 yaw 分档下，端灯的绿面和警戒灯的红头朝向语义一致。
4. translation = C' − S'/2（实体召唤在方块角）。四朝向都不需要 left_rotation。

件表（r0）
----------
底座：黑/黄/黑 三条警示条，各 0.25 × 0.0625 × 0.375（长边沿 X，总长 0.75，高 0.0625）
灯头：两个都是黄灯，0.1875 × 0.0625 × 0.1875，坐在两条黑条顶上（y 0.0625..0.125）
      召唤时分别打 airport_guard_a / airport_guard_b，`guard_blink` 靠这两个标签错相闪
整灯：0.75 × 0.125 × 0.375，5 件 + 1 交互箱；全部在 0..1 格内（回收半径 0.2 安全）
"""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")

BODY_COMMENT = [
    "# 跑道警戒灯（14 号）：黑/黄/黑警示条底座 + 红/黄灯头，全原版方块；",
    "# 跑道警戒灯四朝向 = 件绕方块中轴 (0.5,0.5) 转 90° 整数倍，T = C' − S'/2（tools/gen_guard.py 生成）",
]
LENS_COMMENT = [
    "# 跑道警戒灯灯头：红 + 黄各 1，坐在两条黑条顶上；brightness 全亮，靠 airport_light_guard 回收",
]
GUARD_COMMENTS = set(BODY_COMMENT + LENS_COMMENT)

CENTER = (0.5, 0.5)
MARK = ("airport_kind_guard", "airport_light_guard")  # 用于定位/清理本生成器负责的行

# 基准朝向件表：[(方块, 尺寸, 件心, 角色, 灯头编号)]；角色 = "body" / "head"
# 26.10.0：两个灯头都改黄灯，交替闪（airport_guard_a / _b 标签驱动 guard_blink）
# 压扁第二版：总高 0.125 → 0.0625（底座 0.03125 + 灯头 0.03125，与 4–10 号扁平灯同高）
PIECES_R0 = [
    ("minecraft:black_concrete", (0.25, 0.03125, 0.375), (0.25, 0.015625, 0.5), "body", ""),
    ("minecraft:yellow_concrete", (0.25, 0.03125, 0.375), (0.5, 0.015625, 0.5), "body", ""),
    ("minecraft:black_concrete", (0.25, 0.03125, 0.375), (0.75, 0.015625, 0.5), "body", ""),
    ("minecraft:yellow_concrete", (0.1875, 0.03125, 0.1875), (0.3125, 0.046875, 0.5), "head", "a"),
    ("minecraft:yellow_concrete", (0.1875, 0.03125, 0.1875), (0.6875, 0.046875, 0.5), "head", "b"),
]

ROT_ANGLE = {0: 0.0, 90: -90.0, 180: 180.0, 270: 90.0}  # 与 convert_end_red 的 yaw 分档一致
HEAD_TAGS = ["airport_lamp", "airport_lens", "airport_light_guard"]
BODY_TAGS = ["airport_lamp", "airport_body"]


def f(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def vf(v):
    return "[" + ",".join(f(x) for x in v) + "]"


def rotate_point(x, z, deg):
    """绕方块竖直中轴 (0.5, 0.5) 旋转；R(a) = [[cos,sin],[−sin,cos]]（作用在 (x,z) 上）。"""
    import math
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dz = x - CENTER[0], z - CENTER[1]
    return (CENTER[0] + dx * ca + dz * sa, CENTER[1] - dx * sa + dz * ca)


def rotated(rot):
    """返回该朝向的件表：[(方块, 尺寸, 件心, 角色, 灯头编号)]"""
    out = []
    swap = rot in (90, 270)
    for block, size, center, role, key in PIECES_R0:
        x, z = rotate_point(center[0], center[2], ROT_ANGLE[rot])
        size_rot = (size[2], size[1], size[0]) if swap else size
        out.append((block, size_rot, (x, center[1], z), role, key))
    return out


def summon(predicate, block, size, center, tags, brightness):
    t = tuple(center[i] - size[i] / 2 for i in range(3))
    b = "brightness:{block:15,sky:15}," if brightness else ""
    tagstr = '["' + '","'.join(tags) + '"]'
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:[0f,0f,0f,1f],'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:4.0f}}')


def body_lines():
    out = []
    for rot in (0, 90, 180, 270):
        for src in ("glow", "plain"):
            for block, size, center, role, _key in rotated(rot):
                if role != "body":
                    continue
                out.append(summon(f"tag=airport_kind_guard,tag=airport_rot_{rot},tag=airport_src_{src}",
                                  block, size, center,
                                  BODY_TAGS + [f"airport_src_{src}", f"airport_rot_{rot}"], False))
    return out


def lens_lines():
    out = []
    for rot in (0, 90, 180, 270):
        for block, size, center, role, key in rotated(rot):
            if role != "head":
                continue
            # airport_guard_a / _b：guard_blink 靠它让两个灯头错相闪；airport_light_guard 用于回收还纸
            out.append(summon(f"tag=airport_kind_guard,tag=airport_rot_{rot}",
                              block, size, center,
                              HEAD_TAGS + [f"airport_guard_{key}", f"airport_rot_{rot}"], True))
    return out


def bbox(pieces):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for _, size, center, _, _key in pieces:
        for i in range(3):
            lo[i] = min(lo[i], center[i] - size[i] / 2)
            hi[i] = max(hi[i], center[i] + size[i] / 2)
    return lo, hi


def check():
    errors = []
    for rot in (0, 90, 180, 270):
        lo, hi = bbox(rotated(rot))
        print(f"rot_{rot:3d}: x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}]")
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"rot_{rot}: 超出本格（回收半径 0.2 会误删邻居）")
        if abs(lo[1]) > 1e-9:
            errors.append(f"rot_{rot}: 底座没贴地 (y0={lo[1]:.4f})")
        for block, size, center, role, _key in rotated(rot):
            if min(size) <= 0:
                errors.append(f"rot_{rot}: {block} 尺寸非法")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：4 朝向 × (底座 {sum(1 for p in PIECES_R0 if p[3] == 'body')} 件 + 灯头 "
          f"{sum(1 for p in PIECES_R0 if p[3] == 'head')} 件)，全部贴地且在 0..1 格内")


def is_guard(line):
    return line.startswith("# 跑道警戒灯") or line in GUARD_COMMENTS or any(m in line for m in MARK)


def normalize(lines):
    out = []
    for l in lines:
        if l.strip() == "" and out and out[-1].strip() == "":
            continue
        out.append(l)
    return out


def insert_after(lines, marker, block):
    idx = max(i for i, l in enumerate(lines) if marker in l)
    return normalize(lines[:idx + 1] + [""] + block + [""] + lines[idx + 1:])


def write():
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    kept = normalize([l for l in lines if not is_guard(l)])
    try:
        kept = insert_after(kept, "airport_kind_end", BODY_COMMENT + body_lines())
        kept = insert_after(kept, "airport_light_red_end", LENS_COMMENT + lens_lines())
    except ValueError:
        sys.exit("找不到端灯锚点（airport_kind_end / airport_light_red_end），未写入")
    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(kept) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：灯体 {len(body_lines())} 条、"
          f"灯头 {len(lens_lines())} 条")


def main():
    print("# 跑道警戒灯（14 号）")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in body_lines()[:3] + lens_lines()[:2]:
            print(line[:150] + " ...")


if __name__ == "__main__":
    main()
