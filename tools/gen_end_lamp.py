#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""跑道端灯（11 号）全原版方块化：按资源包模型的**逐元素**生成方块件。

用法：
    python tools/gen_end_lamp.py            # 预览件表
    python tools/gen_end_lamp.py --check    # 只自检
    python tools/gen_end_lamp.py --write    # 写回 convert_now.mcfunction

为什么逐元素生成：
    端灯的四朝向不是简单旋转——r0/r2 的绿面方向互为镜像、r1/r3 是 90° 版；
    灯罩由 3 块薄片组成（两端 2 块绿 + 中间 1 块红）。直接读 `end_lens_r*.json`
    的 elements，把每块薄片换成一个同尺寸的混凝土方块，比例和朝向都不会错。

    灯体仍是 1 个长条方块（X 向 for r0/r180，Z 向 for r90/r270），
    整灯 = 1 体 + 3 罩 = 4 个展示实体（资源包模型版是 2 个）。

颜色映射：`green→lime_concrete`、`red→red_concrete`（可改）。灯罩统一 `brightness` 全亮。
"""

import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
MODELS = os.path.join(ROOT, "resourcepack", "assets", "airport", "models", "block")

BODY_COMMENT = "# 跑道端灯：暂留资源包模型（end_body_r0/r1），下一步再改"
LENS_COMMENT = "# 跑道端灯灯罩：暂留资源包模型（end_lens_r0..r3）"
BODY_COMMENT_NEW = ("# 跑道端灯（11 号）：1 个长条方块灯体 + 3 个混凝土灯罩片，逐元素从 end_lens_r*.json 生成；\n"
                    "# 红/绿面由 elements 的贴图决定（green=lime_concrete，red=red_concrete），四朝向各自独立")
LENS_COMMENT_NEW = "# 跑道端灯灯罩：3 块薄片（两端绿 + 中间红），尺寸/位置 = 原模型 elements ÷ 16"

LENS_MODEL = {0: "end_lens_r0", 90: "end_lens_r1", 180: "end_lens_r2", 270: "end_lens_r3"}
BODY_AXIS = {0: "x", 90: "z", 180: "x", 270: "z"}  # r0/r2 长在 X，r1/r3 长在 Z
COLOR = {"green": "minecraft:lime_concrete", "red": "minecraft:red_concrete"}
BODY_BLOCK = "minecraft:gray_concrete"
# 灯体长条：x 向 12px 长、4px 高、4px 宽（原模型 top bar 2..14 px）
# 灯箱：长 12px、高 4px、宽 3px（宽度 2026-12-08 由 4px 减到 3px：用户要"水平更薄"）
LENS_Y_CENTER = 0.16  # 灯罩中心高度：灯箱 y 0..0.25，取"中上"位置（不贴顶、不居中）
RED_WIDE = 0.25       # 红珠是单个主灯，比绿珠大：宽度填满两块绿珠之间（0.375..0.625）
RED_TALL = 0.1        # 红珠高度（绿珠 0.0875）
BAR = {"x": ((0.75, 0.25, 0.1875), (0.5, 0.125, 0.5)),
       "z": ((0.1875, 0.25, 0.75), (0.5, 0.125, 0.5))}


def f(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def vf(v):
    return "[" + ",".join(f(x) for x in v) + "]"


def summon(predicate, block, size, center, tags, brightness):
    t = tuple(center[i] - size[i] / 2 for i in range(3))
    b = "brightness:{block:15,sky:15}," if brightness else ""
    tagstr = '["' + '","'.join(tags) + '"]'
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:[0f,0f,0f,1f],'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:4.0f}}')


def lens_pieces(rot):
    """读 end_lens_r*.json，把每个 element 变成一个方块件。

    灯罩片的**厚度和纵向位置**照抄模型；垂直于长条的那个坐标改成"贴着新灯箱侧面"，
    否则灯箱变薄后灯罩会悬空。
    """
    axis = BODY_AXIS[rot]                 # 长条方向
    perp = 2 if axis == "x" else 0        # 垂直于长条的轴
    half = BAR[axis][0][perp] / 2         # 灯箱半宽
    path = os.path.join(MODELS, LENS_MODEL[rot] + ".json")
    data = json.load(io.open(path, encoding="utf-8"))
    pieces = []
    for e in data["elements"]:
        tex = " ".join(f["texture"] for f in e["faces"].values())
        color = "green" if "green" in tex else "red"
        size = [(e["to"][i] - e["from"][i]) / 16 for i in range(3)]
        center = [(e["to"][i] + e["from"][i]) / 32 for i in range(3)]
        t = size[perp]
        lo = (0.5 - half - t) if center[perp] < 0.5 else (0.5 + half)
        center[perp] = lo + t / 2
        center[1] = LENS_Y_CENTER  # 灯罩"中上"：灯箱中线 0.125 偏上 0.035，既不贴顶也不居中
        if color == "red":
            par = 0 if axis == "x" else 2
            size[par] = RED_WIDE
            size[1] = RED_TALL
            center[par] = 0.5
        pieces.append((COLOR[color], tuple(size), tuple(center), color))
    return pieces


def body_lines():
    out = []
    for rot in (0, 90, 180, 270):
        size, center = BAR[BODY_AXIS[rot]]
        for src in ("glow", "plain"):
            out.append(summon(f"tag=airport_kind_end,tag=airport_src_{src},tag=airport_rot_{rot}",
                              BODY_BLOCK, size, center,
                              ["airport_lamp", "airport_body", f"airport_src_{src}", f"airport_rot_{rot}"], False))
    return out


def lens_lines():
    out = []
    for rot in (0, 90, 180, 270):
        for block, size, center, color in lens_pieces(rot):
            # airport_light_red_end 必须写进实体 Tags：回收（take_lamp_corner）靠它判断还哪张纸
            out.append(summon(f"tag=airport_light_red_end,tag=airport_rot_{rot}",
                              block, size, center,
                              ["airport_lamp", "airport_lens", "airport_light_red_end",
                               f"airport_rot_{rot}"], True))
    return out


def check():
    errors = []
    for rot in (0, 90, 180, 270):
        size, center = BAR[BODY_AXIS[rot]]
        lo = [center[i] - size[i] / 2 for i in range(3)]
        hi = [center[i] + size[i] / 2 for i in range(3)]
        print(f"body rot_{rot:3d} ({BODY_AXIS[rot]}): "
              f"x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}]")
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"body rot_{rot}: 超出本格")
        for block, size, center, color in lens_pieces(rot):
            l_lo = [center[i] - size[i] / 2 for i in range(3)]
            l_hi = [center[i] + size[i] / 2 for i in range(3)]
            print(f"   lens {color:5s} {block.split(':')[1]:16s} "
                  f"x[{l_lo[0]:.4f},{l_hi[0]:.4f}] y[{l_lo[1]:.4f},{l_hi[1]:.4f}] z[{l_lo[2]:.4f},{l_hi[2]:.4f}]")
            if min(l_lo) < -1e-9 or max(l_hi) > 1 + 1e-9:
                errors.append(f"lens rot_{rot}: 超出本格")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"端灯自检通过：4 朝向 × (1 体 + 3 罩) = {len(body_lines()) + len(lens_lines())} 条 summon，全部在 0..1 格内")


def write():
    """按 summon 行定位，可反复执行；旧注释一并清掉。"""
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    stale_comments = set(BODY_COMMENT_NEW.splitlines() + LENS_COMMENT_NEW.splitlines())
    out = []
    body_done = lens_done = False
    for line in lines:
        if line.startswith("# 跑道端灯") or line in stale_comments:
            continue  # 旧注释（含上一版遗留的续行）丢弃，插入时统一重建
        if "airport_kind_end" in line:
            if not body_done:
                out.extend(BODY_COMMENT_NEW.splitlines())
                out.extend(body_lines())
                body_done = True
            continue
        if "airport_light_red_end" in line:
            if not lens_done:
                out.extend(LENS_COMMENT_NEW.splitlines())
                out.extend(lens_lines())
                lens_done = True
            continue
        out.append(line)
    if not body_done or not lens_done:
        sys.exit("找不到端灯 summon 行（airport_kind_end / airport_light_red_end），未写入")
    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：灯体 {len(body_lines())} 条、灯罩 {len(lens_lines())} 条")


def main():
    print("# 跑道端灯全方块化")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in body_lines() + lens_lines():
            print(line[:150] + " ...")


if __name__ == "__main__":
    main()
