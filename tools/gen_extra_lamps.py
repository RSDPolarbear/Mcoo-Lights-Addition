#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""扩展灯（15 翼排 / 16 障碍 / 17 直升机坪）：件表 + 写入 convert_now 的独立区域。

用法：
    python tools/gen_extra_lamps.py            # 预览件表与包围盒
    python tools/gen_extra_lamps.py --check    # 只自检
    python tools/gen_extra_lamps.py --write    # 写回 convert_now.mcfunction

为什么单独一个生成器：
    这三盏灯不参与 1–14 号的六段区域，而是自己占 convert_now 底部一段（START/END 注释之间），
    由本脚本整段重写；其余四个生成器都不会碰这段（见各生成器的区域锚点）。

几何约定（与铁律四一致）
------------------------
* 每件都是轴对齐长方体，尺寸 S、件心 C 用方块内坐标 0..1；translation = C − S/2。
* 翼排灯不是绕 Y 轴对称的（一列 3 颗绿灯有方向），按玩家 yaw 四朝向生成：
  件绕方块竖直中轴 (0.5, 0.5) 转 90° 整数倍，轴对齐长方体转 90° 仍轴对齐 →
  S' = (S_z, S_y, S_x)，C' = center + R(a)·(C − center)，left_rotation 保持单位四元数。
  角度映射与端灯/警戒灯一致：r0=0°、r90=−90°、r180=180°、r270=+90°。
* 障碍灯 / 直升机坪灯都是绕 Y 轴对称的，只平移不旋转。
"""

import io
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")

CENTER = (0.5, 0.5)
ROT_ANGLE = {0: 0.0, 90: -90.0, 180: 180.0, 270: 90.0}

START = "# ---- 扩展灯（15 翼排 / 16 障碍 / 17 直升机坪）——tools/gen_extra_lamps.py 生成，勿手改 ----"
END = "# ---- 扩展灯结束 ----"

# 灯表：kind -> {name, rotate, pieces}
# 件 = (方块, 尺寸 S, 件心 C, 角色, 灯头标签)；角色 body=灯体（按 glow/plain 各召唤一次）、lens=灯罩
LAMPS = [
    {
        "kind": "wing",
        "name": "跑道入口翼排灯",
        "rotate": True,
        "pieces": [
            # 直接复用 11 号端灯的灯体：gray_concrete 长条 0.75 × 0.25 × 0.1875
            ("minecraft:gray_concrete", (0.75, 0.25, 0.1875), (0.5, 0.125, 0.5), "body", ""),
            # 只要单侧绿珠（端灯那两颗，去掉红珠）：0.1875 × 0.0875 × 0.03125，贴 -Z 侧外面
            ("minecraft:lime_concrete", (0.1875, 0.0875, 0.03125), (0.28125, 0.16, 0.390625), "lens", ""),
            ("minecraft:lime_concrete", (0.1875, 0.0875, 0.03125), (0.71875, 0.16, 0.390625), "lens", ""),
        ],
    },
    {
        "kind": "obstruction",
        "name": "障碍灯",
        "rotate": False,
        "pieces": [
            # 放大版：给航空器从空中看；红灯头做成正方体 0.375³（原 0.375²×0.1875 太扁）
            ("minecraft:gray_concrete", (0.375, 0.03125, 0.375), (0.5, 0.015625, 0.5), "body", ""),
            ("minecraft:gray_concrete", (0.1875, 0.5625, 0.1875), (0.5, 0.3125, 0.5), "body", ""),
            ("minecraft:red_concrete", (0.375, 0.375, 0.375), (0.5, 0.78125, 0.5), "lens", ""),
        ],
    },
    {
        "kind": "helipad",
        "name": "绿色直升机坪灯",
        "rotate": False,
        "pieces": [
            # 灯泡压扁：0.09375 → 0.0625 高（整灯 0.125 → 0.09375）
            ("minecraft:gray_concrete", (0.25, 0.03125, 0.25), (0.5, 0.015625, 0.5), "body", ""),
            ("minecraft:lime_concrete", (0.1875, 0.0625, 0.1875), (0.5, 0.0625, 0.5), "lens", ""),
        ],
    },
    {
        "kind": "helipad_white",
        "name": "白色直升机坪灯",
        "rotate": False,
        "pieces": [
            # 与绿色坪灯同款几何，只换灯罩颜色
            ("minecraft:gray_concrete", (0.25, 0.03125, 0.25), (0.5, 0.015625, 0.5), "body", ""),
            ("minecraft:white_concrete", (0.1875, 0.0625, 0.1875), (0.5, 0.0625, 0.5), "lens", ""),
        ],
    },
]


def f(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def vf(v):
    return "[" + ",".join(f(x) for x in v) + "]"


def rotate_point(x, z, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    dx, dz = x - CENTER[0], z - CENTER[1]
    return (CENTER[0] + dx * ca + dz * sa, CENTER[1] - dx * sa + dz * ca)


def variants(lamp):
    """返回 [(rot 或 None, [(方块, S, C, 角色, 标签)])]"""
    rots = (0, 90, 180, 270) if lamp["rotate"] else (None,)
    out = []
    for rot in rots:
        if rot is None:
            out.append((None, lamp["pieces"]))
            continue
        swapped = rot in (90, 270)
        pieces = []
        for block, size, center, role, tag in lamp["pieces"]:
            x, z = rotate_point(center[0], center[2], ROT_ANGLE[rot])
            size_rot = (size[2], size[1], size[0]) if swapped else size
            pieces.append((block, size_rot, (x, center[1], z), role, tag))
        out.append((rot, pieces))
    return out


def summon(predicate, block, size, center, tags, brightness):
    t = tuple(center[i] - size[i] / 2 for i in range(3))
    b = "brightness:{block:15,sky:15}," if brightness else ""
    tagstr = '["' + '","'.join(tags) + '"]'
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:[0f,0f,0f,1f],'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:4.0f}}')


def lamp_lines(lamp):
    kind = lamp["kind"]
    lens_tag = f"airport_light_{kind}"
    body, lens = [], []
    for rot, pieces in variants(lamp):
        rotsel = f",tag=airport_rot_{rot}" if rot is not None else ""
        for block, size, center, role, _tag in pieces:
            if role == "body":
                for src in ("glow", "plain"):
                    body.append(summon(
                        f"tag=airport_kind_{kind}{rotsel},tag=airport_src_{src}",
                        block, size, center,
                        ["airport_lamp", "airport_body", f"airport_src_{src}"]
                        + ([f"airport_rot_{rot}"] if rot is not None else []), False))
            else:
                lens.append(summon(
                    f"tag=airport_kind_{kind}{rotsel}",
                    block, size, center,
                    ["airport_lamp", "airport_lens", lens_tag]
                    + ([f"airport_rot_{rot}"] if rot is not None else []), True))
    return body, lens


def region_lines():
    out = [START]
    for lamp in LAMPS:
        out.append(f"# {lamp['name']}（airport_kind_{lamp['kind']}）"
                   + ("：按玩家 yaw 四朝向" if lamp["rotate"] else "：绕 Y 轴对称，无需旋转"))
        body, lens = lamp_lines(lamp)
        out.extend(body)
        out.extend(lens)
    out.append(END)
    return out


def bbox(pieces):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for _, size, center, _, _tag in pieces:
        for i in range(3):
            lo[i] = min(lo[i], center[i] - size[i] / 2)
            hi[i] = max(hi[i], center[i] + size[i] / 2)
    return lo, hi


def check():
    errors = []
    for lamp in LAMPS:
        for rot, pieces in variants(lamp):
            lo, hi = bbox(pieces)
            label = f"{lamp['kind']}/{rot}"
            print(f"{label:22s} x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] z[{lo[2]:.4f},{hi[2]:.4f}]")
            if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
                errors.append(f"{label}: 超出本格（回收半径 0.2 会误删邻居）")
            if abs(lo[1]) > 1e-9:
                errors.append(f"{label}: 没有贴地 (y0={lo[1]:.4f})")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    total = sum(len(lamp_lines(l)[0]) + len(lamp_lines(l)[1]) for l in LAMPS)
    print(f"件表自检通过：{len(LAMPS)} 盏灯、共 {total} 条 summon，全部贴地且在 0..1 格内")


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
        sys.exit("扩展灯区域锚点只找到一半，未写入")
    try:
        idx = next(i for i, l in enumerate(lines) if l.startswith("# 点击箱"))
    except StopIteration:
        sys.exit("找不到 '# 点击箱' 锚点，未写入")
    # 去掉插入点前的多余空行，再整齐插一段（前后各一个空行，最后整体折叠多余空行）
    while idx > 0 and lines[idx - 1].strip() == "":
        lines.pop(idx - 1)
        idx -= 1
    out = normalize(lines[:idx] + [""] + region_lines() + [""] + lines[idx:])
    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：扩展灯区域 {len(region_lines())} 行")


def main():
    print("# 扩展灯（15 翼排 / 16 障碍 / 17 直升机坪）")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in region_lines()[:4]:
            print(line[:150] + " ...")


if __name__ == "__main__":
    main()
