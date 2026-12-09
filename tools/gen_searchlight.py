#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探照灯（25 号）：地面框，16 档水平朝向 + 固定 15° 仰角，光束用 dust 粒子画。

用法：
    python tools/gen_searchlight.py            # 预览件表与包围盒
    python tools/gen_searchlight.py --check    # 只自检
    python tools/gen_searchlight.py --write    # 写回 convert_now / convert_search / search_beam_one

设计
----
* 地面框（Facing 1），放下时按最近玩家 yaw 分 16 档（每 22.5°），灯面朝玩家视线方向；
  仰角固定 15°（先做"看得见"的版本，俯仰调节留到交互迭代）。
* 整灯 5 件：底座 / 立柱 / 灯鼓 / 后盖 / 灯罩，全部原版方块、零资源包。
  底座、立柱不转；灯鼓、后盖、灯罩绕枢轴 P=(0.5, 0.45, 0.5) 先俯仰 15°、再水平旋转。
* 光束不用实体：每 2 tick 沿灯面方向撒 8 个 `minecraft:dust`（暖白、由细到粗）+ 2 个
  `minecraft:end_rod` 火星，`force` 让远处也能看见；每步的世界坐标由本脚本按同一套
  四元数算出并写死进 `search_beam_one.mcfunction`（运行时不依赖 Rotation NBT）。
* 朝向标签：`airport_dir_0..15`（每档 22.5°，0=南），几何按标签各生成一套。
"""

import io
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUNC = os.path.join(ROOT, "datapack", "data", "airport", "function")
CONVERT_NOW = os.path.join(FUNC, "convert_now.mcfunction")
CONVERT_SEARCH = os.path.join(FUNC, "convert_search.mcfunction")
BEAM_ONE = os.path.join(FUNC, "search_beam_one.mcfunction")
ROTATE_AT = os.path.join(FUNC, "search_rotate_at.mcfunction")

START = "# ---- 探照灯（25 号）——tools/gen_searchlight.py 生成，勿手改 ----"
END = "# ---- 探照灯结束 ----"
EXTRA_MARK = "# ---- 扩展灯（15 翼排"

DIR_COUNT = 16
STEP = 360.0 / DIR_COUNT          # 22.5°
PITCH = 15.0                       # 仰角（度）
PIVOT = (0.5, 0.45, 0.5)

# 件：(name, 方块, 尺寸, 南向件心, 是否随灯头转, 角色, 额外标签)
PIECES = [
    ("base", "minecraft:gray_concrete", (0.5, 0.0625, 0.5), (0.5, 0.03125, 0.5), False, "body", ()),
    ("column", "minecraft:black_concrete", (0.1875, 0.25, 0.1875), (0.5, 0.1875, 0.5), False, "body", ()),
    ("drum", "minecraft:iron_block", (0.375, 0.375, 0.5), (0.5, 0.45, 0.5), True, "body",
     ("airport_search_box", "airport_search_rot")),
    ("rear", "minecraft:iron_block", (0.25, 0.25, 0.0625), (0.5, 0.45, 0.78125), True, "body",
     ("airport_search_rear", "airport_search_rot")),
    ("lens", "minecraft:yellow_concrete", (0.3125, 0.3125, 0.0625), (0.5, 0.45, 0.21875), True, "lens",
     ("airport_search_head", "airport_search_rot")),
]

LENS_LOCAL = (0.0, 0.0, -0.3125)   # 灯罩前表面中心（相对枢轴）
BEAM_STEPS = 8
BEAM_SPACING = 1.4                 # 格
DUST_COLOR = "[1.0,0.94,0.78]"


# ---------- 数学 ----------
def fnum(x, digits=4):
    s = f"{x:.{digits}f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f1(x):
    return fnum(x, 4) + "f"


def vf(v):
    return "[" + ",".join(f1(x) for x in v) + "]"


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    )


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    # v' = v + 2w(q×v) + 2(q×(q×v))
    cx = y * vz - z * vy
    cy = z * vx - x * vz
    cz = x * vy - y * vx
    c2x = y * cz - z * cy
    c2y = z * cx - x * cz
    c2z = x * cy - y * cx
    return (vx + 2 * (w * cx + c2x), vy + 2 * (w * cy + c2y), vz + 2 * (w * cz + c2z))


def quat_for(index):
    """水平档 index（0=南）→ 先绕 X 俯仰 PITCH、再绕 Y 转 (180 - index*STEP)。"""
    phi = math.radians(180.0 - index * STEP)
    theta = math.radians(PITCH)
    qy = (0.0, math.sin(phi / 2), 0.0, math.cos(phi / 2))
    qx = (math.sin(theta / 2), 0.0, 0.0, math.cos(theta / 2))
    return qmul(qy, qx)


def qnorm(q):
    n = math.sqrt(sum(c * c for c in q))
    return tuple(c / n for c in q)


def placement(index, piece):
    _name, _block, size, center, rotated, _role, _tags = piece
    if not rotated:
        t = tuple(center[i] - size[i] / 2 for i in range(3))
        return t, (0.0, 0.0, 0.0, 1.0)
    q = quat_for(index)
    rel = tuple(center[i] - PIVOT[i] for i in range(3))
    world_c = tuple(PIVOT[i] + qrot(q, rel)[i] for i in range(3))
    half = tuple(qrot(q, tuple(size[i] / 2 for i in range(3)))[i] for i in range(3))
    t = tuple(world_c[i] - half[i] for i in range(3))
    return t, q


def bbox(index):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in PIECES:
        _name, _block, size, _center, _rot, _role, _tags = piece
        t, q = placement(index, piece)
        for cx in (0, size[0]):
            for cy in (0, size[1]):
                for cz in (0, size[2]):
                    p = qrot(q, (cx, cy, cz))
                    for i in range(3):
                        v = t[i] + p[i]
                        lo[i] = min(lo[i], v)
                        hi[i] = max(hi[i], v)
    return lo, hi


def beam(index):
    q = quat_for(index)
    start = tuple(PIVOT[i] + qrot(q, LENS_LOCAL)[i] for i in range(3))
    direction = qrot(q, (0.0, 0.0, -1.0))
    return start, direction


# ---------- 生成 ----------
def summon(index, piece, predicate, src=None):
    name, block, size, _center, _rot, role, extra = piece
    t, q = placement(index, piece)
    tags = ["airport_lamp"]
    extra_tags = list(extra)
    if role == "body":
        tags += ["airport_body", f"airport_src_{src}"]
        brightness = ""
    else:
        tags += ["airport_lens", "airport_light_search"]
        brightness = "brightness:{block:15,sky:15},"
    tags += extra_tags + [f"airport_dir_{index}"]
    tagstr = '["' + '","'.join(tags) + '"]'
    b = brightness
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:8.0f}}')


def interaction(index, predicate):
    """底座箱（开关）+ 灯头箱（转向）；命中盒以位置为底面中心，y 给箱底。"""
    power = (f'execute if entity @s[{predicate}] align xyz run summon minecraft:interaction '
             f'~0.5 ~ ~0.5 {{width:0.5f,height:0.25f,response:1b,'
             f'Tags:["airport_lamp","airport_search_interact","airport_search_power","airport_dir_{index}"]}}')
    aim = (f'execute if entity @s[{predicate}] align xyz run summon minecraft:interaction '
           f'~0.5 ~0.25 ~0.5 {{width:0.5f,height:0.5f,response:1b,'
           f'Tags:["airport_lamp","airport_search_interact","airport_search_aim","airport_dir_{index}"]}}')
    return [power, aim]


def region_lines():
    out = [START]
    for i in range(DIR_COUNT):
        out.append(f"# 朝向 airport_dir_{i}（yaw {fnum(i * STEP, 2)}°）："
                   f"16 档水平 + 仰角 {fnum(PITCH, 2)}°，灯面朝玩家视线方向")
        pred = f"tag=airport_kind_search,tag=airport_dir_{i}"
        for piece in PIECES:
            if piece[5] == "body":
                for src in ("glow", "plain"):
                    out.append(summon(i, piece, f"{pred},tag=airport_src_{src}", src))
            else:
                out.append(summon(i, piece, pred))
        out.extend(interaction(i, pred))
    out.append(END)
    return out


def transform_body(index, piece):
    """`data merge entity` 用的完整 transformation（四字段缺一会被重置）。"""
    t, q = placement(index, piece)
    return (f'{{transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(piece[2])}}}}}')


def rotate_lines():
    """灯头箱右键：水平 +22.5°（16 档循环）。执行位置 = 灯罩，同格 0.2 内改三个转动件。

    分三步，避免标签级联：先记目标档（target，不动 dir）→ 按 target 落变换 →
    清旧 dir、按 target 落新 dir、清 target。如果边判断边改 dir_*，
    后面的分支会立刻命中新标签，一路级联转回原档（26.25.0 踩过）。
    """
    out = ["# 探照灯转向：@s（灯罩）当前 airport_dir_* → 下一档",
           "# 三步：记 target → 落变换 → 换 dir 标签（避免标签级联）",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    for old in range(DIR_COUNT):
        new = (old + 1) % DIR_COUNT
        out.append(f"execute if entity @s[tag=airport_dir_{old}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_{new}")
    for target in range(DIR_COUNT):
        for idx, tag in ((2, "airport_search_box"), (3, "airport_search_rear"), (4, "airport_search_head")):
            out.append(f"execute if entity @s[tag=airport_target_{target}] "
                       f"as @e[tag={tag},distance=..0.2,limit=1] "
                       f"run data merge entity @s {transform_body(target, PIECES[idx])}")
    for old in range(DIR_COUNT):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_{old}")
    for target in range(DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_target_{target}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_{target}")
    for target in range(DIR_COUNT):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_{target}")
    return out


def beam_lines():
    out = ["# 探照灯单盏光束：由 @s（灯罩实体）位置出发，沿 airport_dir_* 方向撒粒子",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    for i in range(DIR_COUNT):
        out.append(f"# ---- airport_dir_{i} ----")
        start, direction = beam(i)
        for step in range(BEAM_STEPS):
            dist = BEAM_SPACING * (step + 1)
            p = [start[k] + direction[k] * dist for k in range(3)]
            scale = 0.7 + 0.28 * step
            out.append(f'execute if entity @s[tag=airport_dir_{i}] run particle '
                       f'minecraft:dust{{color:{DUST_COLOR},scale:{fnum(scale, 2)}}} '
                       f'~{fnum(p[0])} ~{fnum(p[1])} ~{fnum(p[2])} 0 0 0 0 1 force')
        for k in (0.0, 0.6):
            p = [start[j] + direction[j] * k for j in range(3)]
            out.append(f'execute if entity @s[tag=airport_dir_{i}] run particle '
                       f'minecraft:end_rod ~{fnum(p[0])} ~{fnum(p[1])} ~{fnum(p[2])} 0 0 0 0 1 force')
    return out


def convert_lines():
    out = ["# 探照灯（25 号）：地面框；按最近玩家 yaw 分 16 档（每 22.5°），灯面朝视线方向",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "# 默认档 0（南）：8 格内没有玩家时也能出灯，不会吞掉框和纸"]
    out.append("tag @s add airport_kind_search")
    for i in range(DIR_COUNT):
        out.append(f"tag @s remove airport_dir_{i}")
    out.append("")
    out.append("tag @s add airport_dir_0")
    for i in range(1, DIR_COUNT):
        # yaw 档心先归一到 (-180, 180]，再按需要跨 ±180 拆成两段；右端减 0.01 防止边界双命中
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
                       f"run tag @s add airport_dir_{i}")
    out.append("")
    for i in range(1, DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_dir_{i}] run tag @s remove airport_dir_0")
    out.append("")
    out.append("function airport:convert_now")
    return out


def check():
    errors = []
    print(f"朝向档数 {DIR_COUNT} × {fnum(STEP, 4)}°，仰角 {PITCH}°，件数 {len(PIECES)}")
    for i in range(DIR_COUNT):
        lo, hi = bbox(i)
        start, direction = beam(i)
        span = [hi[k] - lo[k] for k in range(3)]
        print(f"dir_{i:<2d} x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] "
              f"z[{lo[2]:.4f},{hi[2]:.4f}] 尺寸={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} "
              f"灯面=({direction[0]:.2f},{direction[1]:.2f},{direction[2]:.2f})")
        if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
            errors.append(f"dir_{i}: 超出本格（{lo} .. {hi}）")
        if abs(lo[1]) > 1e-9:
            errors.append(f"dir_{i}: 没有贴地 (y0={lo[1]:.4f})")
        if hi[1] > 0.95:
            errors.append(f"dir_{i}: 太高 ({hi[1]:.4f})")
        if abs(math.sqrt(sum(c * c for c in direction)) - 1.0) > 1e-6:
            errors.append(f"dir_{i}: 灯面方向不是单位向量 {direction}")
        if not (0.0 <= start[0] <= 1.0 and 0.0 <= start[1] <= 1.0 and 0.0 <= start[2] <= 1.0):
            errors.append(f"dir_{i}: 光束起点不在格内 {start}")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：{DIR_COUNT} 朝向 × {len(PIECES)} 件，全部贴地且在 0..1 格内；"
          f"光束 {BEAM_STEPS} 步 × {BEAM_SPACING} 格 = {BEAM_STEPS * BEAM_SPACING:.1f} 格")


def normalize(lines):
    out = []
    for line in lines:
        if line.strip() == "" and out and out[-1].strip() == "":
            continue
        out.append(line)
    return out


def write_text(path, lines):
    with io.open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def write():
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    if START in lines and END in lines:
        s, e = lines.index(START), lines.index(END)
        lines = lines[:s] + lines[e + 1:]
    elif START in lines or END in lines:
        sys.exit("探照灯区域锚点只找到一半，未写入")
    try:
        idx = next(i for i, l in enumerate(lines) if l.startswith(EXTRA_MARK))
    except StopIteration:
        sys.exit("找不到扩展灯锚点，未写入")
    while idx > 0 and lines[idx - 1].strip() == "":
        lines.pop(idx - 1)
        idx -= 1
    lines = normalize(lines[:idx] + [""] + region_lines() + [""] + lines[idx:])

    # 普通灯的全局 0.5 高小箱跳过探照灯（探照灯自带 0.75 高箱）
    changed = False
    for i, l in enumerate(lines):
        if l.startswith("execute unless entity @s[tag=airport_kind_signal]") and "height:0.5f" in l:
            if "airport_kind_search" not in l:
                lines[i] = l.replace(" align xyz run summon minecraft:interaction",
                                     " unless entity @s[tag=airport_kind_search] "
                                     "align xyz run summon minecraft:interaction", 1)
                changed = True
            break
    else:
        sys.exit("找不到全局交互箱行，未写入")
    if not changed and not any("airport_kind_search" in l and "height:0.5f" in l for l in lines):
        sys.exit("全局交互箱未包含探照灯排除条件，未写入")

    write_text(CONVERT_NOW, lines)
    write_text(CONVERT_SEARCH, convert_lines())
    write_text(BEAM_ONE, beam_lines())
    write_text(ROTATE_AT, rotate_lines())
    print(f"已写入：探照灯区域 {len(region_lines())} 行；"
          f"convert_search.mcfunction {len(convert_lines())} 行；"
          f"search_beam_one.mcfunction {len(beam_lines())} 行；"
          f"search_rotate_at.mcfunction {len(rotate_lines())} 行；全局交互箱已跳过探照灯")


def main():
    print("# 探照灯（25 号）")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in region_lines()[:3]:
            print(line[:160] + " ...")


if __name__ == "__main__":
    main()
