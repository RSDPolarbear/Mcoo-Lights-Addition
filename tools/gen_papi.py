#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PAPI 灯全原版方块化（数据包侧）：灯体 7 件 + 灯头 4 件。

用法：
    python tools/gen_papi.py            # 预览件表
    python tools/gen_papi.py --check    # 只自检
    python tools/gen_papi.py --write    # 写回 convert_now.mcfunction 的 PAPI 段

设计要点
--------
* 灯体：读 `papi_body.json` 的 elements。底座 / 立柱 / 横梁 / 4 块灯箱面板 = 7 件，
  用 `gray_concrete`（26.8.0 起不再合并面板）。
* 灯头：`white_concrete` / `red_concrete`，尺寸 0.6 × 0.6 × 0.075（沿用原模型的灯面大小），
  灯罩中心仍 = 实体 y + 1.5（模组常量 PAPI_CENTER_OFFSET 不变）。
* 灯头颜色由 `papi_head_update` 每 5 tick 切换 block_state；模组侧靠
  「block_state ∈ {white_concrete, red_concrete} + scale ≈ (0.6, 0.6, 0.075)」识别。

坐标：灯体件的 T = T_body(rot) + R·(C_scaled − S_piece/2)，其中 C_scaled/S_piece 是模型坐标
按原 body 缩放 [1.6667, 1, 1.6667] 放大后的值；灯头 T = (0,1.5,0) − R·(S/2)。
"""

import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONVERT_NOW = os.path.join(ROOT, "datapack", "data", "airport", "function", "convert_now.mcfunction")
MODELS = os.path.join(ROOT, "resourcepack", "assets", "airport", "models", "block")

BODY_BLOCK = "minecraft:gray_concrete"
LENS_BLOCK = {"white": "minecraft:white_concrete", "red": "minecraft:red_concrete"}
BODY_SCALE_XZ = 1.6667           # 原灯体 transformation.scale [1.6667, 1, 1.6667]
LENS_SIZE = (0.6, 0.6, 0.075)    # 灯面世界尺寸（原模型 0.36×0.6×0.075 × 1.6667 的 x 向）
LENS_CENTER_Y = 1.5              # 模组常量 PAPI_CENTER_OFFSET
HEAD_FORWARD = 0.06              # 灯头沿灯面方向（局部 -Z）前移，避免与立柱面板齐平看不出
LENS_ROT = {0: (0.0, 0.0, 0.0, 1.0), 90: (0.0, 0.70710678, 0.0, 0.70710678),
            180: (0.0, 1.0, 0.0, 0.0), 270: (0.0, 0.70710678, 0.0, -0.70710678)}
# 灯体 transformation 的平移部分（照抄原数据包）
BODY_T = {0: (-0.3334, 0.0, -0.3334), 90: (-0.3334, 0.0, 1.3334),
          180: (1.3334, 0.0, 1.3334), 270: (1.3334, 0.0, -0.3334)}
# 4 个灯头的实体偏移（照抄原数据包，单位格）
HEAD_POS = {
    0:   [(-1.4793, 0.0, 0.344), (-0.1598, 0.0, 0.344), (1.1597, 0.0, 0.344), (2.4792, 0.0, 0.344)],
    90:  [(0.344, 0.0, 2.4793), (0.344, 0.0, 1.1598), (0.344, 0.0, -0.1597), (0.344, 0.0, -1.4792)],
    180: [(2.4793, 0.0, 0.656), (1.1598, 0.0, 0.656), (-0.1597, 0.0, 0.656), (-1.4792, 0.0, 0.656)],
    270: [(0.656, 0.0, -1.4793), (0.656, 0.0, -0.1598), (0.656, 0.0, 1.1597), (0.656, 0.0, 2.4792)],
}

# 写回时整段替换的注释头（按前缀 "# PAPI" 清理旧副本，保证可反复执行不堆垃圾）
PAPI_COMMENT = [
    "# PAPI（12 号）：灯体 7 件 gray_concrete（底座 / 立柱 / 横梁 / 4 块灯箱面板）+ 4 个混凝土灯头；",
    "# 灯头 0.6×0.6×0.075，中心 = 实体 y + 1.5（模组常量 PAPI_CENTER_OFFSET 不变），",
    "# 颜色由 papi_head_update 切 block_state：white_concrete ↔ red_concrete（不再用 light[8]/cave_air）",
]


def qmat(q):
    x, y, z, w = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def mv(m, v):
    return tuple(sum(m[i][k] * v[k] for k in range(3)) for i in range(3))


def f(x):
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "") else s) + "f"


def vf(v):
    return "[" + ",".join(f(x) for x in v) + "]"


def summon(predicate, block, size, translation, rot, tags, brightness):
    b = "brightness:{block:15,sky:15}," if brightness else ""
    tagstr = '["' + '","'.join(tags) + '"]'
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(translation)},left_rotation:{vf(rot)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:4.0f}}')


def body_pieces():
    """底座 / 立柱 / 横梁 / 4 根独立立柱（灯箱面板），共 7 件。"""
    data = json.load(io.open(os.path.join(MODELS, "papi_body.json"), encoding="utf-8"))

    def scaled(e):
        lo = [c / 16 for c in e["from"]]
        hi = [c / 16 for c in e["to"]]
        size = ((hi[0] - lo[0]) * BODY_SCALE_XZ, hi[1] - lo[1], (hi[2] - lo[2]) * BODY_SCALE_XZ)
        center = (((lo[0] + hi[0]) / 2) * BODY_SCALE_XZ, (lo[1] + hi[1]) / 2,
                  ((lo[2] + hi[2]) / 2) * BODY_SCALE_XZ)
        return size, center

    return [scaled(e) for e in data["elements"]]


def body_lines():
    out = []
    for rot in (0, 90, 180, 270):
        r = qmat(LENS_ROT[rot])
        tb = BODY_T[rot]
        for size, center in body_pieces():
            half = tuple(s / 2 for s in size)
            t = tuple(tb[i] + mv(r, tuple(center[k] - half[k] for k in range(3)))[i] for i in range(3))
            for src in ("glow", "plain"):
                pred = f"tag=airport_kind_papi,tag=airport_papi_rot_{rot},tag=airport_src_{src}"
                out.append(summon(pred, BODY_BLOCK, size, t, LENS_ROT[rot],
                                  ["airport_lamp", "airport_body", "airport_papi_body",
                                   f"airport_papi_rot_{rot}", f"airport_src_{src}"], False))
    return out


def head_lines():
    out = []
    size = LENS_SIZE
    for rot in (0, 90, 180, 270):
        r = qmat(LENS_ROT[rot])
        half = tuple(s / 2 for s in size)
        center_local = (0.0, LENS_CENTER_Y, -HEAD_FORWARD)
        t = tuple(mv(r, tuple(center_local[k] - half[k] for k in range(3)))[i] for i in range(3))
        for i, (x, y, z) in enumerate(HEAD_POS[rot]):
            for color in ("white",):
                # 谓词只能看展示框上的标签：框只有 airport_kind_papi + rot（i0..i3 是给召唤出来的
                # 灯头自己用的，papi_head_update 靠它算红白）。把它写进谓词会导致一个灯头都不召唤。
                pred = f"tag=airport_kind_papi,tag=airport_papi_rot_{rot}"
                # airport_light_papi 必须写进实体 Tags：回收（take_lamp_corner）靠它判断还哪张纸
                out.append(summon(pred, LENS_BLOCK[color], size, t, LENS_ROT[rot],
                                  ["airport_lamp", "airport_lens", "airport_papi_head",
                                   "airport_light_papi", f"airport_papi_i{i}",
                                   f"airport_papi_rot_{rot}"], True)
                           .replace("align xyz run summon minecraft:block_display ~ ~ ~",
                                    f"align xyz run summon minecraft:block_display ~{x} ~{y} ~{z}"))
    return out


def check():
    errors = []
    pieces = body_pieces()
    print("灯体件（放大后尺寸 / 中心）：")
    for i, (size, center) in enumerate(pieces):
        print(f"  #{i}: S={tuple(round(v, 4) for v in size)}  C={tuple(round(v, 4) for v in center)}")
        if size[0] <= 0 or size[1] <= 0 or size[2] <= 0:
            errors.append(f"灯体件 #{i} 尺寸非法")
    # 灯头中心 = 实体 + (0,1.5,0)
    for rot_deg in (0, 90, 180, 270):
        rot = qmat(LENS_ROT[rot_deg])
        half = tuple(s / 2 for s in LENS_SIZE)
        want = (0.0, LENS_CENTER_Y, -HEAD_FORWARD)
        t = tuple(mv(rot, tuple(want[k] - half[k] for k in range(3)))[i] for i in range(3))
        center = tuple(t[i] + mv(rot, half)[i] for i in range(3))
        got = tuple(mv(qmat(LENS_ROT[rot_deg]), want)[i] for i in range(3))
        print(f"灯头 rot_{rot_deg}: T={tuple(round(v,4) for v in t)} 世界中心={tuple(round(v,4) for v in center)}")
        if any(abs(center[i] - got[i]) > 1e-6 for i in range(3)):
            errors.append(f"灯头 rot_{rot_deg} 中心不对")
        if abs(center[1] - LENS_CENTER_Y) > 1e-6:
            errors.append(f"灯头 rot_{rot_deg} 的 y 中心不是 {LENS_CENTER_Y}（模组常量）")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"PAPI 自检通过：灯体 {len(body_lines())} 条、灯头 {len(head_lines())} 条")


def write():
    lines = io.open(CONVERT_NOW, encoding="utf-8").read().splitlines()
    stale = set(PAPI_COMMENT)
    keep = [l for l in lines
            if "airport_kind_papi" not in l and l not in stale and not l.startswith("# PAPI")]
    idx = next(i for i, l in enumerate(keep) if l.startswith("# 灯罩"))
    while idx > 0 and keep[idx - 1].strip() == "":   # 清掉旧块留下的空行，避免每跑一次多一行
        keep.pop(idx - 1)
        idx -= 1
    out = (keep[:idx]
           + PAPI_COMMENT
           + body_lines() + head_lines() + [""]
           + keep[idx:])
    io.open(CONVERT_NOW, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    print(f"已写入 {os.path.relpath(CONVERT_NOW, ROOT)}：灯体 {len(body_lines())} 条、灯头 {len(head_lines())} 条")


def main():
    print("# PAPI 全方块化")
    check()
    if "--write" in sys.argv:
        write()
    elif "--check" not in sys.argv:
        for line in body_lines()[:2] + head_lines()[:2]:
            print(line[:160] + " ...")


if __name__ == "__main__":
    main()
