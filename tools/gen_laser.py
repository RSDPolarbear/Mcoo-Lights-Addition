#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""26 号激光灯（纸名「激光灯」）——地面框 16 朝向的小型红色激光发射器。

用法：
    python tools/gen_laser.py            # 预览件表与包围盒
    python tools/gen_laser.py --check    # 只自检
    python tools/gen_laser.py --write    # 写回 convert_now.mcfunction + convert_laser.mcfunction

几何约定（铁律四）
------------------
* 每件都是轴对齐长方体，尺寸 S、件心 C 用方块内坐标 0..1：
  **translation = C' − R·(S/2)，left_rotation = R**。R 是绕方块竖直中轴 (0.5, 0.5) 的
  16 档水平旋转，与 25 号光束灯同一套 yaw 映射（index 0 = 南 / 灯面朝 +Z，
  index i = 玩家 yaw 中心 i×22.5°，区间右端 -0.01 防止边界双命中）。
* 规范布局（index 0 的未旋转件表）灯面朝 **−Z**：
  底座 → 黑灯体 → 浅灰顶盖 / 铁色镜筒 → 红色衬板 → 红玻璃灯罩，从后往前排。
* 灯罩（airport_light_laser，`red_stained_glass`）是唯一带 `airport_lens` 的件，也是客户端
  `SearchlightCone` 画细红光束的识别件：scale = **(0.1875, 0.1875, 0.06)**，
  光束方向 = `left_rotation` 的局部 −Z；灯罩 `brightness` 全亮（开灯）。
* 交互箱沿用 `convert_now` 末尾的普通灯 0.5×0.5 全局点击箱（潜行 + 右键回收，普通右键不做事）。
* 底座是唯一按来源框类型召 glow/plain 两路的件（其余件只召一次，减少实体数）。
"""

import io
import math
import os
import sys
from collections import namedtuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
CONVERT_LASER = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_laser.mcfunction")

START = "# ---- 激光灯（26 号）——tools/gen_laser.py 生成，勿手改 ----"
END = "# ---- 激光灯结束 ----"
CLICK_BOX_ANCHOR = "# 点击箱"

DIR_COUNT = 16
STEP = 360.0 / DIR_COUNT
CENTER = (0.5, 0.5, 0.5)

Piece = namedtuple("Piece", "name block size center role source")

# 件：(name, 方块, 尺寸 S, 规范件心 C, 角色, 是否来源框件)
# 规范布局：灯面朝 −Z（index 0 的南北映射会整体转 180°，朝南）。
PIECES = [
    Piece("base", "minecraft:gray_concrete", (0.5, 0.0625, 0.5), (0.5, 0.03125, 0.5), "body", True),
    Piece("body", "minecraft:black_concrete", (0.375, 0.25, 0.375), (0.5, 0.1875, 0.5), "body", False),
    Piece("cap", "minecraft:light_gray_concrete", (0.25, 0.03125, 0.25), (0.5, 0.328125, 0.5), "body", False),
    Piece("barrel", "minecraft:iron_block", (0.25, 0.25, 0.125), (0.5, 0.1875, 0.25), "body", False),
    Piece("backing", "minecraft:red_concrete", (0.1875, 0.1875, 0.01), (0.5, 0.1875, 0.1825), "body", False),
    Piece("lens", "minecraft:red_stained_glass", (0.1875, 0.1875, 0.06), (0.5, 0.1875, 0.1475), "lens", False),
]

LENS = next(p for p in PIECES if p.name == "lens")


def fnum(x, digits=4):
    s = f"{x:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f1(x):
    return fnum(x, 4) + "f"


def vf(v):
    return "[" + ",".join(f1(x) for x in v) + "]"


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    cx = y * vz - z * vy
    cy = z * vx - x * vz
    cz = x * vy - y * vx
    c2x = y * cz - z * cy
    c2y = z * cx - x * cz
    c2z = x * cy - y * cx
    return (vx + 2 * (w * cx + c2x), vy + 2 * (w * cy + c2y), vz + 2 * (w * cz + c2z))


def yaw_quat(index):
    """水平 16 档：index 0 = 南（+Z），index i = 玩家 yaw i×22.5°（与 25 号光束灯同一套）。"""
    phi = math.radians(180.0 - index * STEP)
    return (0.0, math.sin(phi / 2.0), 0.0, math.cos(phi / 2.0))


def pose(index, piece):
    """返回 (translation, left_rotation, 旋转后的件心)。"""
    q = yaw_quat(index)
    dx, dy, dz = (piece.center[i] - CENTER[i] for i in range(3))
    rx, ry, rz = qrot(q, (dx, dy, dz))
    center = (CENTER[0] + rx, CENTER[1] + ry, CENTER[2] + rz)
    half = qrot(q, tuple(v / 2.0 for v in piece.size))
    translation = tuple(center[i] - half[i] for i in range(3))
    return translation, q, center


def beam(index):
    """返回 (世界坐标下的灯罩中心, 光束单位方向)。"""
    _t, q, center = pose(index, LENS)
    return center, qrot(q, (0.0, 0.0, -1.0))


def bbox(index):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in PIECES:
        t, q, _center = pose(index, piece)
        for cx in (0.0, piece.size[0]):
            for cy in (0.0, piece.size[1]):
                for cz in (0.0, piece.size[2]):
                    rx, ry, rz = qrot(q, (cx, cy, cz))
                    for i in range(3):
                        v = t[i] + (rx, ry, rz)[i]
                        lo[i] = min(lo[i], v)
                        hi[i] = max(hi[i], v)
    return lo, hi


def summon(index, piece, predicate, src=None):
    t, q, _center = pose(index, piece)
    tags = ["airport_lamp", "airport_kind_laser", f"airport_laser_dir_{index}"]
    if piece.role == "lens":
        tags += ["airport_lens", "airport_light_laser"]
        brightness = "brightness:{block:15,sky:15},"
    else:
        tags.append("airport_body")
        if src:
            tags.append(f"airport_src_{src}")
        brightness = ""
    tagstr = "[" + ",".join(f'"{tag}"' for tag in tags) + "]"
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{piece.block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(piece.size)}}},{brightness}view_range:8.0f}}')


def region_lines():
    out = [START]
    out.append("# 激光灯（airport_kind_laser）：地面框 Facing 1，按玩家 yaw 分 16 档（每 22.5°），红色细光束朝放置者前方；")
    out.append("# 6 件原版方块（底座按来源框召 glow/plain 两路，实际只命中一路）；交互箱用 convert_now 末尾的普通灯 0.5×0.5 全局箱")
    for i in range(DIR_COUNT):
        out.append(f"# 朝向 airport_laser_dir_{i}（yaw {fnum(i * STEP, 2)}°）：灯面朝该 yaw 方向；"
                   "光束固定水平，客户端 100 格红色细光束")
        pred = f"tag=airport_kind_laser,tag=airport_laser_dir_{i}"
        for piece in PIECES:
            if piece.source:
                for src in ("glow", "plain"):
                    out.append(summon(i, piece, f"{pred},tag=airport_src_{src}", src))
            else:
                out.append(summon(i, piece, pred))
    out.append(END)
    return out


def convert_laser_lines():
    out = [
        "# 激光灯（26 号）：地面框（Facing 1）；按最近玩家 yaw 分 16 档（每 22.5°），发射器朝放置者前方",
        "# 由 tools/gen_laser.py 生成，勿手改",
        "# 默认档 0（南）：8 格内没有玩家时也能出灯，不会吞掉框和纸",
        "# 灯面固定水平（0°）；客户端绘制 100 格红色细光束（没装客户端只看到灯体）",
        "tag @s add airport_kind_laser",
        "tag @s add airport_light_laser",
    ]
    for i in range(DIR_COUNT):
        out.append(f"tag @s remove airport_laser_dir_{i}")
    out.append("")
    out.append("tag @s add airport_laser_dir_0")
    for i in range(1, DIR_COUNT):
        center = ((i * STEP + 180.0) % 360.0) - 180.0
        lo, hi = center - STEP / 2, center + STEP / 2
        if lo < -180.0:
            ranges = [(lo + 360.0, 180.0), (-180.0, hi - 0.01)]
        elif hi > 180.0:
            ranges = [(lo, 180.0), (-180.0, hi - 360.0 - 0.01)]
        else:
            ranges = [(lo, hi - 0.01)]
        for a, b in ranges:
            out.append(f"execute if entity @p[distance=..8,y_rotation={fnum(a, 2)}..{fnum(b, 2)}] "
                       f"run tag @s add airport_laser_dir_{i}")
    out.append("")
    for i in range(1, DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_laser_dir_{i}] run tag @s remove airport_laser_dir_0")
    out.append("")
    out.append("function airport:convert_now")
    return out


def check():
    errors = []
    if len(PIECES) != 6:
        errors.append(f"期望 6 件（底座/灯体/顶盖/镜筒/衬板/灯罩），实际 {len(PIECES)}")
    if LENS.size != (0.1875, 0.1875, 0.06):
        errors.append(f"灯罩 scale 应为 (0.1875, 0.1875, 0.06)，实际 {LENS.size}")
    if LENS.block != "minecraft:red_stained_glass":
        errors.append(f"灯罩方块应为 red_stained_glass，实际 {LENS.block}")
    max_y = 0.0
    max_span = [0.0, 0.0, 0.0]
    for i in range(DIR_COUNT):
        lo, hi = bbox(i)
        max_y = max(max_y, hi[1])
        for k in range(3):
            max_span[k] = max(max_span[k], hi[k] - lo[k])
        origin, direction = beam(i)
        yaw = math.radians(i * STEP)
        expected = (-math.sin(yaw), 0.0, math.cos(yaw))
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"dir_{i}: 超出本格 x[{lo[0]:.4f},{hi[0]:.4f}] "
                          f"y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}]")
        if abs(lo[1]) > 1e-9:
            errors.append(f"dir_{i}: 没有贴地 (y0={lo[1]:.4f})")
        if max(abs(direction[k] - expected[k]) for k in range(3)) > 1e-6:
            errors.append(f"dir_{i}: 光束方向 {direction} != 期望 {expected}")
        if not (0.0 < origin[0] < 1.0 and 0.0 < origin[1] < 1.0 and 0.0 < origin[2] < 1.0):
            errors.append(f"dir_{i}: 光束起点不在本格 {origin}")
        # 灯罩前表面中心（朝外一端）也必须还在这格内，避免灯罩从格边戳出去
        front = tuple(origin[k] + direction[k] * LENS.size[2] / 2 for k in range(3))
        if any(v < -1e-9 or v > 1 + 1e-9 for v in front):
            errors.append(f"dir_{i}: 灯罩前表面越界 {front}")
        if i in (0, 4, 8, 12):
            print(f"dir_{i:2d}: x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] "
                  f"z[{lo[2]:.4f},{hi[2]:.4f}] 光束起点=({origin[0]:.4f},{origin[1]:.4f},{origin[2]:.4f}) "
                  f"方向=({direction[0]:.3f},{direction[1]:.3f},{direction[2]:.3f})")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    per_dir = sum(2 if piece.source else 1 for piece in PIECES)
    print(f"件表自检通过：6 件 × 16 朝向，{per_dir} 条 summon/朝向（共 {per_dir * DIR_COUNT} 条），"
          f"最大高度 {max_y:.4f}，最大尺寸 {max_span[0]:.3f}×{max_span[1]:.3f}×{max_span[2]:.3f}，"
          f"全部贴地且在 0..1 格内；灯面水平、16 档方向与 yaw 映射一致")


def normalize(lines):
    out = []
    for line in lines:
        if line.strip() == "" and out and out[-1].strip() == "":
            continue
        out.append(line)
    return out


def write_convert_now():
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    if START in lines and END in lines:
        s, e = lines.index(START), lines.index(END)
        lines = lines[:s] + lines[e + 1:]
    elif START in lines or END in lines:
        sys.exit("激光灯区域锚点只找到一半，未写入")
    try:
        idx = next(i for i, line in enumerate(lines) if line.startswith(CLICK_BOX_ANCHOR))
    except StopIteration:
        sys.exit("找不到 '# 点击箱' 锚点，未写入")
    while idx > 0 and lines[idx - 1].strip() == "":
        lines.pop(idx - 1)
        idx -= 1
    out = normalize(lines[:idx] + [""] + region_lines() + [""] + lines[idx:])
    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：激光灯区域 {len(region_lines())} 行")


def write_convert_laser():
    lines = convert_laser_lines()
    io.open(CONVERT_LASER, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_LASER, ROOT)}：{len(lines)} 行")


def main():
    print("# 激光灯（26 号）")
    check()
    if "--write" in sys.argv:
        write_convert_now()
        write_convert_laser()
    elif "--check" not in sys.argv:
        for line in region_lines()[:5]:
            print(line[:160] + " ...")


if __name__ == "__main__":
    main()
