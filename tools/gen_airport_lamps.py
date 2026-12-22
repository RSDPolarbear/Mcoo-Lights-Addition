#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""机场灯（立式 3 种 + 扁平 7 种）改全原版方块：件表定义 + 生成 convert_now 的灯体/灯罩段。

用法：
    python tools/gen_airport_lamps.py            # 预览件表与包围盒自检
    python tools/gen_airport_lamps.py --check    # 只自检
    python tools/gen_airport_lamps.py --write    # 写回 convert_now.mcfunction

为什么不用旋转：这 10 种灯的模型都是**绕 Y 轴对称**的（圆的/方的底座 + 中心灯罩），
所以只需要 translation = C − S/2，不需要 left_rotation。
跑道端灯（长条 + 四朝向 + 红绿面）不在本生成器范围内，仍走资源包模型。

出处：件表比例来自 resourcepack/assets/airport/models/block 下现有模型的实际像素
（edge_light / centerline_body / *_lens），换算：px / 16 = 格。
"""

import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")

BODY_COMMENT_OLD = "# 灯体（用不自发光的载体方块，底座不会发光）"
BODY_COMMENT_NEW = ("# 灯体：全原版方块（灰混凝土底座/柱），不占档位、不需要资源包；\n"
                    "# translation = 件心 C − S/2（这 10 种灯都绕 Y 轴对称，无需旋转）")
LENS_COMMENT_OLD = "# 灯罩：按颜色/种类选模型，强制全亮（light 方块 level 只当模型索引）"
LENS_COMMENT_NEW = ("# 灯罩：原版彩色混凝土 + 实体 brightness 全亮（只发光、不照明）；\n"
                    "# 尺寸按现有模型的灯罩实际像素换算（retil 2×2px=0.125²，centerline 4×4px=0.25²）")

# ---- 件表：(方块, 尺寸 S, 件心 C) ----
BODY = {
    "edge": [  # 立式：底座 4×1×4px + 细柱 2×5×2px，总高 0.375
        ("minecraft:gray_concrete", (0.25, 0.0625, 0.25), (0.5, 0.03125, 0.5)),
        ("minecraft:gray_concrete", (0.125, 0.3125, 0.125), (0.5, 0.21875, 0.5)),
    ],
    "center": [  # 扁平：底板 8×1×8px
        ("minecraft:gray_concrete", (0.375, 0.03125, 0.375), (0.5, 0.015625, 0.5)),
    ],
}

# 灯罩：tag -> (方块, 尺寸, 件心)，件心 y 从底板顶面往上长
# 26.34.0：9/10 号大灯罩由 0.5px 加厚到 1px（底面不动，顶面抬高 0.5px）
LENS = {
    # 立式灯罩：4×2×4px，坐在柱子顶（y 0.375..0.5）
    "airport_light_white_edge":   ("minecraft:white_concrete", (0.25, 0.125, 0.25), (0.5, 0.4375, 0.5)),
    "airport_light_yellow_edge":  ("minecraft:yellow_concrete", (0.25, 0.125, 0.25), (0.5, 0.4375, 0.5)),
    "airport_light_blue_edge":    ("minecraft:light_blue_concrete", (0.25, 0.125, 0.25), (0.5, 0.4375, 0.5)),
    # 扁平 retil 灯罩：2×0.6×2px → 0.125²×0.03125（凸出底板 0.5px，比 26.5.0 的 1px 薄一半）
    "airport_light_white_center": ("minecraft:white_concrete", (0.125, 0.03125, 0.125), (0.5, 0.046875, 0.5)),
    "airport_light_white_tdz":    ("minecraft:white_concrete", (0.125, 0.03125, 0.125), (0.5, 0.046875, 0.5)),
    "airport_light_red_center":   ("minecraft:red_concrete", (0.125, 0.03125, 0.125), (0.5, 0.046875, 0.5)),
    "airport_light_green_center": ("minecraft:lime_concrete", (0.125, 0.03125, 0.125), (0.5, 0.046875, 0.5)),
    "airport_light_yellow_retil": ("minecraft:yellow_concrete", (0.125, 0.03125, 0.125), (0.5, 0.046875, 0.5)),
    # 扁平大灯罩：4×4px 平面，9/10 号厚度 1px → 0.25²×0.0625（底面仍贴底板顶）
    "airport_light_red_side":     ("minecraft:red_concrete", (0.25, 0.0625, 0.25), (0.5, 0.0625, 0.5)),
    "airport_light_white_approach": ("minecraft:white_concrete", (0.25, 0.0625, 0.25), (0.5, 0.0625, 0.5)),
}

COMMON_BODY_TAGS = ["airport_lamp", "airport_body"]
COMMON_LENS_TAGS = ["airport_lamp", "airport_lens"]


def f(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def vf(v):
    return "[" + ",".join(f(x) for x in v) + "]"


def translation(size, center):
    return tuple(center[i] - size[i] / 2 for i in range(3))


def summon(predicate, block, size, center, tags, brightness):
    t = translation(size, center)
    b = "brightness:{block:15,sky:15}," if brightness else ""
    tagstr = '["' + '","'.join(tags) + '"]'
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:[0f,0f,0f,1f],'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:4.0f}}')


def body_lines():
    out = []
    for kind, pieces in BODY.items():
        for src in ("glow", "plain"):
            for i, (block, size, center) in enumerate(pieces, 1):
                pred = f"tag=airport_kind_{kind},tag=airport_src_{src}"
                out.append(summon(pred, block, size, center,
                                  COMMON_BODY_TAGS + [f"airport_src_{src}"], False))
    return out


def lens_lines():
    out = []
    for tag, (block, size, center) in LENS.items():
        out.append(summon(f"tag={tag}", block, size, center, COMMON_LENS_TAGS + [tag], True))
    return out


# ---- 自检 ----
def bbox_of(pieces):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for _, size, center in pieces:
        for i in range(3):
            lo[i] = min(lo[i], center[i] - size[i] / 2)
            hi[i] = max(hi[i], center[i] + size[i] / 2)
    return lo, hi


def check():
    errors = []
    # 灯体 + 灯罩 必须在 0..1 格内（不伸出本格，回收半径 0.2 才安全）
    for kind, pieces in BODY.items():
        lo, hi = bbox_of(pieces)
        print(f"body {kind:6s}: x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}]")
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"body {kind}: 超出本格")
        if abs(lo[1]) > 1e-9:
            errors.append(f"body {kind}: 底座没有贴地 (y0={lo[1]:.4f})")
    for tag, (block, size, center) in LENS.items():
        lo = tuple(center[i] - size[i] / 2 for i in range(3))
        hi = tuple(center[i] + size[i] / 2 for i in range(3))
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"lens {tag}: 超出本格")
        print(f"lens {tag[15:]:16s}: {block.split(':')[1]:20s} y[{lo[1]:.4f},{hi[1]:.4f}] 尺寸 {size[0]:.3f}×{size[1]:.3f}×{size[2]:.3f}")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：{len(BODY)} 类灯体、{len(LENS)} 种灯罩，全部贴地且在 0..1 格内")


# ---- 写回（只替换本生成器负责的两段，端灯 / PAPI 段原样保留）----
def write():
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    try:
        b_start = next(i for i, l in enumerate(lines) if l.startswith("# 灯体"))
        # 端灯灯体段从它的注释头开始；本生成器到那里就收手，后面整段原样保留
        body_end = next(i for i, l in enumerate(lines) if i > b_start and l.startswith("# 跑道端灯"))
        l_start = next(i for i, l in enumerate(lines) if i > body_end and l.startswith("# 灯罩"))
        lens_end = next(i for i, l in enumerate(lines) if i > l_start and l.startswith("# 跑道端灯"))
        l_end = next(i for i, l in enumerate(lines) if i > lens_end and l.startswith("# 点击箱"))
    except StopIteration:
        sys.exit("找不到区域锚点（# 灯体 / # 跑道端灯 / # 灯罩 / # 点击箱），未写入")
    if not (b_start < body_end < l_start < lens_end < l_end):
        sys.exit("锚点顺序异常，未写入")

    out = (lines[:b_start]
           + BODY_COMMENT_NEW.splitlines() + body_lines()
           + lines[body_end:l_start]
           + LENS_COMMENT_NEW.splitlines() + lens_lines()
           + lines[lens_end:])
    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：灯体 {len(body_lines())} 条、"
          f"灯罩 {len(lens_lines())} 条（端灯 / PAPI 段未改动）")


def main():
    print("# 机场灯全方块化：件表")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        print("\n--- 新灯体 ---")
        for line in body_lines():
            print(line[:150] + " ...")
        print("\n--- 新灯罩 ---")
        for line in lens_lines():
            print(line[:150] + " ...")


if __name__ == "__main__":
    main()
