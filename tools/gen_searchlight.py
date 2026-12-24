#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探照灯（25 号）：地面框（Facing 1）+ 天花板框（Facing 0，26.27.0），16 档水平；旧/小 7 档、大灯 13 档俯仰。

26.35.0 起三个尺寸：旧「光束灯」1.0× / 「小光束灯」0.5× 用 5 件旧模型；「大光束灯」1.3× 自 26.36.0
（D70）起用移动头模型；26.38.0（D73）扩为 17 件分层配色（灰底座 / 铁灰 U 型支架 / 黑灯箱 +
灰前框、后盖 + 白玻璃灯罩与白衬板），俯仰 −90°..+90°（每 15°、13 档）。

用法：
    python tools/gen_searchlight.py            # 预览件表与包围盒
    python tools/gen_searchlight.py --check    # 只自检（旧/小地面/吊装各 112 套、大灯各 208 套姿态）
    python tools/gen_searchlight.py --write    # 写回 convert_now / convert_search(_ceiling) /
                                               # search_apply_pose(_floor/_ceiling) / search_pickup_at 等

设计
----
* 两种安装方式，按展示框 Facing 区分（1 = 地面，0 = 天花板；墙面 2..5 不做）：
  放下时按最近玩家 yaw 分 16 档（每 22.5°），灯面朝玩家视线方向。
* **吊装 = 地面姿态绕灯的水平朝向轴转 180°**（底座翻到格顶、灯头朝下），俯仰取补档，
  所以同一个 airport_ptilt_* 标签在两种安装下世界俯仰角一致（客户端面板读几何算角度）。
* 旧模型整灯 5 件：底座 / 立柱 / 灯鼓 / 后盖 / 灯罩，全部原版方块、零资源包。
  底座、立柱不转；灯鼓、后盖、灯罩绕枢轴 P=(0.5, 0.45, 0.5) 先俯仰、再水平旋转。
* 大灯移动头 17 件：底座/顶缘/提手（mount）、U 型支架/转轴盖（pan）、灯箱/后盖/前框/灯罩/白衬板（head），
  绕枢轴 P=(0.5, 0.57, 0.5) 旋转；全部原版方块。
* 1 个交互箱：底座（开关 / 开面板）；地面箱底 y=0、吊装箱底 y=1−0.25k（贴天花板）。
* 状态 = 姿态（dir i × pitch p）：旧/小 16×7=112 套，大灯 16×13=208 套；转向/俯仰都走「记 target → 落变换 → 换标签」，
  落变换按安装方式分派到 `search_apply_pose_floor` / `search_apply_pose_ceiling`。
* 光束由客户端模组画（`client/SearchlightCone`，跟随灯罩 left_rotation）；
  `search_beam_one` 是 26.25.0 的服务端粒子兜底，已不在 tick 里调用，仅保留历史。
* 26 号**激光灯**（纸名 `激光灯`）与 25 号大光束灯共用 17 件移动头模型、16 朝向 × 13 俯仰、
  地面/吊装姿态表、面板/红石/共享总线，只把灯罩方块换成白色石英（`airport_light_laser`）；
  客户端按 `quartz_block` + 大灯灯罩 scale 识别并画 1 像素粗的白色平行光束（无张角）。
"""

import io
import math
import os
import sys
from collections import namedtuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUNC = os.path.join(ROOT, "datapack", "data", "airport", "function")
CONVERT_NOW = os.path.join(FUNC, "convert_now.mcfunction")
CONVERT_SEARCH = os.path.join(FUNC, "convert_search.mcfunction")
BEAM_ONE = os.path.join(FUNC, "search_beam_one.mcfunction")
ROTATE_AT = os.path.join(FUNC, "search_rotate_at.mcfunction")
ROTATE_REV_AT = os.path.join(FUNC, "search_rotate_rev_at.mcfunction")
PITCH_AT = os.path.join(FUNC, "search_pitch_at.mcfunction")
APPLY_POSE = os.path.join(FUNC, "search_apply_pose.mcfunction")
PICKUP_AT = os.path.join(FUNC, "search_pickup_at.mcfunction")
MIGRATE = os.path.join(FUNC, "search_migrate_pitch.mcfunction")
CONVERT_SEARCH_CEILING = os.path.join(FUNC, "convert_search_ceiling.mcfunction")
APPLY_POSE_FLOOR = os.path.join(FUNC, "search_apply_pose_floor.mcfunction")
APPLY_POSE_CEILING = os.path.join(FUNC, "search_apply_pose_ceiling.mcfunction")


def set_tilt_path(pitch_index):
    return os.path.join(FUNC, f"search_set_tilt_{pitch_index}_lens.mcfunction")


def set_tilt_large_path(pitch_index):
    return os.path.join(FUNC, f"search_set_tilt_large_{pitch_index}_lens.mcfunction")


def set_dir_path(dir_index):
    return os.path.join(FUNC, f"search_set_dir_{dir_index}_lens.mcfunction")


def convert_path(mount, variant):
    if variant.key == "legacy":
        return CONVERT_SEARCH_CEILING if mount == MOUNT_CEILING else CONVERT_SEARCH
    suffix = "_ceiling" if mount == MOUNT_CEILING else ""
    return os.path.join(FUNC, f"convert_search{variant.suffix}{suffix}.mcfunction")


def apply_pose_path(mount, variant):
    if variant.key == "legacy":
        return APPLY_POSE_CEILING if mount == MOUNT_CEILING else APPLY_POSE_FLOOR
    return os.path.join(FUNC, f"search_apply_pose{variant.suffix}_{'ceiling' if mount == MOUNT_CEILING else 'floor'}.mcfunction")


START = "# ---- 探照灯（25 号）——tools/gen_searchlight.py 生成，勿手改 ----"
END = "# ---- 探照灯结束 ----"
EXTRA_MARK = "# ---- 扩展灯（15 翼排"

DIR_COUNT = 16
STEP = 360.0 / DIR_COUNT          # 22.5°
# (索引, 名字, 俯仰角°)；0 = 下压 30°、2 = 持平（旧默认上仰 15° 改为索引 3）
PITCHES = [
    (0, "下压 45°", -45.0),
    (1, "下压 30°", -30.0),
    (2, "下压 15°", -15.0),
    (3, "持平", 0.0),
    (4, "上仰 15°", 15.0),
    (5, "上仰 30°", 30.0),
    (6, "上仰 45°", 45.0),
]
# 大光束灯（26.37.0 起）：俯仰 -90..+90，每 15° 一档，共 13 档。
# 旧动作号 10..16 仍只给 7 档老客户端用（大灯映射到旧 7 个角度）；新 13 档走动作号 17..29。
LARGE_PITCHES = [
    (0, "下压 90°", -90.0),
    (1, "下压 75°", -75.0),
    (2, "下压 60°", -60.0),
    (3, "下压 45°", -45.0),
    (4, "下压 30°", -30.0),
    (5, "下压 15°", -15.0),
    (6, "持平", 0.0),
    (7, "上仰 15°", 15.0),
    (8, "上仰 30°", 30.0),
    (9, "上仰 45°", 45.0),
    (10, "上仰 60°", 60.0),
    (11, "上仰 75°", 75.0),
    (12, "上仰 90°", 90.0),
]
# 旧 7 档动作号（10..16）对大灯仍然对应旧角度 -90/-60/-30/0/+30/+60/+90。
LARGE_LEGACY_PITCH_INDEXES = [0, 2, 4, 6, 8, 10, 12]
DEFAULT_PITCH = 4
DEFAULT_PITCH_CEILING = 3
DEFAULT_PITCH_LARGE = 6
DEFAULT_PITCH_LARGE_CEILING = 6


def tilt_tag_for_deg(deg):
    """按角度命名的状态标签（airport_ptilt_m45/m30/m15/0/p15/p30/p45）。

    用角度而不是序号，是为了以后再加档位时**不用重排旧标签**（序号方案每次加档都得迁移）。
    """
    if deg == 0:
        return "airport_ptilt_0"
    return "airport_ptilt_" + ("m" if deg < 0 else "p") + str(abs(int(deg)))


PIVOT = (0.5, 0.45, 0.5)
PIVOT_MOVING = (0.5, 0.57, 0.5)
PIVOT_LASER = (0.5, 0.38, 0.5)
CENTER = (0.5, 0.5, 0.5)

# 安装方式：地面（Facing 1 展示框）/ 吊装（天花板 Facing 0 展示框）。壁挂（Facing 2..5）不做。
MOUNT_FLOOR = "floor"
MOUNT_CEILING = "ceiling"
CEILING_TAG = "airport_search_ceiling"
CEILING_KIND = "airport_kind_search_ceiling"
# 吊装默认取「持平」：上仰会立刻顶到天花板（遮挡会把它裁掉），持平/下压才是吊灯常用档
DEFAULT_PITCH_CEILING = 3


# 件：(name, 方块, 尺寸, 南向件心, 旋转组, 角色, 额外标签)
# 旋转组：fixed = 完全不转（旧模型底座/立柱，吊装只镜像件心）；
#        mount = 地面不转、吊装整体随安装翻转（大灯底座/提手）；
#        pan = 只随水平转向；head = 随水平转向 + 俯仰。
Piece = namedtuple("Piece", "name block size center group role tags")
PIECES = [
    Piece("base", "minecraft:gray_concrete", (0.5, 0.0625, 0.5), (0.5, 0.03125, 0.5), "fixed", "body", ()),
    Piece("column", "minecraft:black_concrete", (0.1875, 0.25, 0.1875), (0.5, 0.1875, 0.5), "fixed", "body", ()),
    Piece("drum", "minecraft:iron_block", (0.375, 0.375, 0.5), (0.5, 0.45, 0.5), "head", "body",
          ("airport_search_box",)),
    Piece("rear", "minecraft:iron_block", (0.25, 0.25, 0.0625), (0.5, 0.45, 0.78125), "head", "body",
          ("airport_search_rear",)),
    Piece("lens", "minecraft:yellow_concrete", (0.3125, 0.3125, 0.0625), (0.5, 0.45, 0.21875), "head", "lens",
          ("airport_search_head",)),
]

# 大光束灯（26.36.0，D70；26.38.0 D73 分层配色）移动头模型：黑色灯箱 + 白玻璃灯罩与白衬板，
# 铁灰 U 型支架，灰色底座，灯头可在支架间俯仰 -90..+90。
# 南向规范布局（yaw 0，灯面朝 -Z）；枢轴在支架两臂中间。尺寸直接按 1 格体积设计，不再乘 1.3。
# 底座/顶缘/提手 mount（地面不转、吊装随安装翻转）；U 型支架（横梁 + 两臂 + 转轴盖）只随水平转向 pan；
# 灯箱/后盖/前框/灯罩/白衬板随俯仰 head。
MOVING_PIECES = [
    # 灯座：中灰底板 + 浅灰顶缘 + 铁色提手，和灯弓/灯箱分层。
    Piece("base", "minecraft:gray_concrete", (0.75, 0.115, 0.5), (0.5, 0.0575, 0.5), "mount", "body", ()),
    Piece("base_trim", "minecraft:light_gray_concrete", (0.77, 0.01, 0.52), (0.5, 0.12, 0.5), "mount", "body", ()),
    Piece("handle_l", "minecraft:iron_block", (0.0625, 0.0625, 0.25), (0.09375, 0.0625, 0.5), "mount", "body", ()),
    Piece("handle_r", "minecraft:iron_block", (0.0625, 0.0625, 0.25), (0.90625, 0.0625, 0.5), "mount", "body", ()),
    # 灯弓：铁灰 U 型支架 + 深灰转轴盖（盖在灯臂外侧，提示俯仰轴）。
    Piece("yoke", "minecraft:iron_block", (0.566, 0.085, 0.5), (0.5, 0.1675, 0.5), "pan", "body",
          ("airport_search_yoke",)),
    Piece("arm_l", "minecraft:iron_block", (0.03, 0.49, 0.5), (0.232, 0.455, 0.5), "pan", "body",
          ("airport_search_arm_l",)),
    Piece("arm_r", "minecraft:iron_block", (0.03, 0.49, 0.5), (0.768, 0.455, 0.5), "pan", "body",
          ("airport_search_arm_r",)),
    Piece("axle_l", "minecraft:gray_concrete", (0.04, 0.16, 0.20), (0.217, 0.57, 0.5), "pan", "body",
          ("airport_search_axle_l",)),
    Piece("axle_r", "minecraft:gray_concrete", (0.04, 0.16, 0.20), (0.783, 0.57, 0.5), "pan", "body",
          ("airport_search_axle_r",)),
    # 灯箱：黑色主体 + 浅灰后盖 + 中灰前框，白染色玻璃灯罩嵌在框内。
    Piece("body", "minecraft:black_concrete", (0.5, 0.50, 0.54), (0.5, 0.57, 0.56), "head", "body",
          ("airport_search_box",)),
    Piece("rear_panel", "minecraft:light_gray_concrete", (0.46, 0.36, 0.02), (0.5, 0.57, 0.84), "head", "body",
          ("airport_search_rear_panel",)),
    # 前框四条 + 内嵌灯罩：灯罩缩在框内 0.05 格，前框不再往灯罩面上压块。
    Piece("frame_top", "minecraft:gray_concrete", (0.5, 0.046875, 0.14), (0.5, 0.7965625, 0.22), "head", "body",
          ("airport_search_frame_top",)),
    Piece("frame_bottom", "minecraft:gray_concrete", (0.5, 0.046875, 0.14), (0.5, 0.3434375, 0.22), "head", "body",
          ("airport_search_frame_bottom",)),
    Piece("frame_left", "minecraft:gray_concrete", (0.046875, 0.40625, 0.14), (0.2734375, 0.57, 0.22), "head", "body",
          ("airport_search_frame_left",)),
    Piece("frame_right", "minecraft:gray_concrete", (0.046875, 0.40625, 0.14), (0.7265625, 0.57, 0.22), "head", "body",
          ("airport_search_frame_right",)),
    # 灯罩后面的白色衬板：白染色玻璃中间透明，衬板让灯罩看起来是亮白灯面而不是黑窟窿。
    Piece("lens_back", "minecraft:white_concrete", (0.40625, 0.40625, 0.01),
          (0.5, 0.57, 0.286), "head", "body", ("airport_search_lens_back",)),
    Piece("lens", "minecraft:white_stained_glass", (0.40625, 0.40625, 0.08125),
          (0.5, 0.57, 0.240625), "head", "lens", ("airport_search_head",)),
]

# 26 号激光灯（26.42.0，D76 外观再改）：底座简化为一块黑色底板，灯弓降低并进一步变细，
# 枢轴从 0.57 降到 0.38；灯箱保持扁长方体，灯罩仍是前脸小石英孔。
LASER_PIECES = [
    Piece("base", "minecraft:black_concrete", (0.75, 0.0625, 0.5), (0.5, 0.03125, 0.5), "mount", "body", ()),
    Piece("yoke", "minecraft:gray_concrete", (0.52, 0.05, 0.25), (0.5, 0.0875, 0.5), "pan", "body",
          ("airport_search_yoke",)),
    Piece("arm_l", "minecraft:gray_concrete", (0.018, 0.37, 0.25), (0.249, 0.2975, 0.5), "pan", "body",
          ("airport_search_arm_l",)),
    Piece("arm_r", "minecraft:gray_concrete", (0.018, 0.37, 0.25), (0.751, 0.2975, 0.5), "pan", "body",
          ("airport_search_arm_r",)),
    Piece("axle_l", "minecraft:black_concrete", (0.02, 0.10, 0.14), (0.231, 0.38, 0.5), "pan", "body",
          ("airport_search_axle_l",)),
    Piece("axle_r", "minecraft:black_concrete", (0.02, 0.10, 0.14), (0.769, 0.38, 0.5), "pan", "body",
          ("airport_search_axle_r",)),
    Piece("body", "minecraft:black_concrete", (0.46, 0.22, 0.46), (0.5, 0.38, 0.51), "head", "body",
          ("airport_search_box",)),
    Piece("rear_panel", "minecraft:light_gray_concrete", (0.40, 0.16, 0.02), (0.5, 0.38, 0.75), "head", "body",
          ("airport_search_rear_panel",)),
    # 灯箱前脸做成 4 条围出 0.14² 小孔的挡板；灯罩缩在孔内，前表面比挡板前表面靠后 0.02。
    Piece("front_top", "minecraft:gray_concrete", (0.46, 0.04, 0.04), (0.5, 0.47, 0.26), "head", "body",
          ("airport_search_front_top",)),
    Piece("front_bottom", "minecraft:gray_concrete", (0.46, 0.04, 0.04), (0.5, 0.29, 0.26), "head", "body",
          ("airport_search_front_bottom",)),
    Piece("front_left", "minecraft:gray_concrete", (0.16, 0.14, 0.04), (0.35, 0.38, 0.26), "head", "body",
          ("airport_search_front_left",)),
    Piece("front_right", "minecraft:gray_concrete", (0.16, 0.14, 0.04), (0.65, 0.38, 0.26), "head", "body",
          ("airport_search_front_right",)),
    Piece("lens", "minecraft:quartz_block", (0.125, 0.125, 0.0625), (0.5, 0.38, 0.29125), "head", "lens",
          ("airport_search_head", "airport_light_laser")),
]
# 新移动头模型只有底座需要按来源框类型各召一份（返框用），其余件只召一份（减少实体数）。
SOURCE_PIECE = "base"

# 25 号光束灯家族：旧纸名保留 1.0×；小 0.5× 仍是旧模型；大 1.3× 使用移动头模型（26.36.0）。
# 字段：key、底座箱缩放、尺寸标签、文件后缀、纸名、模型
Variant = namedtuple("Variant", "key scale size_tag suffix paper model")
VARIANTS = (
    Variant("legacy", 1.0, None, "", "光束灯", "classic"),
    Variant("small", 0.5, "airport_search_size_small", "_small", "小光束灯", "classic"),
    Variant("large", 1.3, "airport_search_size_large", "_large", "大光束灯", "moving"),
    Variant("laser", 1.3, "airport_search_size_large", "_laser", "激光灯", "laser"),
)
LEGACY = VARIANTS[0]
LARGE = VARIANTS[2]
LASER = VARIANTS[3]
PITCH_BOX_W, PITCH_BOX_H = 0.375, 0.25

# 26 号激光灯：复用大光束灯模型/姿态，只换纸名、标签与灯罩方块
LASER_TAG = "airport_laser"
LASER_LIGHT_TAG = "airport_light_laser"
LASER_LENS_BLOCK = "minecraft:quartz_block"

BEAM_STEPS = 8
BEAM_SPACING = 1.4                 # 格
DUST_COLOR = "[1.0,0.94,0.78]"


def kind_for(mount, variant):
    kind = "airport_kind_search"
    if variant.key != "legacy":
        kind += "_" + variant.key
    if mount == MOUNT_CEILING:
        kind += "_ceiling"
    return kind


def pitches_for(variant):
    return LARGE_PITCHES if variant.model in ("moving", "laser") else PITCHES


def default_pitch_for(variant, mount):
    if variant.model in ("moving", "laser"):
        return DEFAULT_PITCH_LARGE_CEILING if mount == MOUNT_CEILING else DEFAULT_PITCH_LARGE
    return DEFAULT_PITCH_CEILING if mount == MOUNT_CEILING else DEFAULT_PITCH


def tilt_tag(variant, pitch_index):
    return tilt_tag_for_deg(pitches_for(variant)[pitch_index][2])


def all_tilt_tags():
    """两种模型（旧 15° 档 / 大灯 15° 档）用到的全部角度标签（去重）。"""
    tags = []
    for variant in VARIANTS:
        for _p, _name, deg in pitches_for(variant):
            tag = tilt_tag_for_deg(deg)
            if tag not in tags:
                tags.append(tag)
    return tags


def pieces_for(variant):
    """旧模型按整体缩放；移动头模型尺寸已按 1 格设计，直接返回。"""
    if variant.model == "laser":
        return list(LASER_PIECES)
    if variant.model == "moving":
        return list(MOVING_PIECES)
    out = []
    for piece in PIECES:
        scaled_size = tuple(v * variant.scale for v in piece.size)
        scaled_center = (
            0.5 + (piece.center[0] - 0.5) * variant.scale,
            piece.center[1] * variant.scale,
            0.5 + (piece.center[2] - 0.5) * variant.scale,
        )
        out.append(Piece(piece.name, piece.block, scaled_size, scaled_center, piece.group,
                         piece.role, piece.tags))
    return out


def piece_by_name(variant, name):
    for piece in pieces_for(variant):
        if piece.name == name:
            return piece
    raise SystemExit(f"{variant.paper} 没有部件 {name}")


def pivot_for(variant):
    if variant.model == "laser":
        return PIVOT_LASER
    if variant.model == "moving":
        return PIVOT_MOVING
    return (0.5, PIVOT[1] * variant.scale, 0.5)


def lens_local_for(variant):
    """灯罩前表面中心相对枢轴（南向）：旧模型沿用 −0.3125×k，新模型按件表算。"""
    lens = piece_by_name(variant, "lens")
    pivot = pivot_for(variant)
    return (0.0, 0.0, lens.center[2] - pivot[2] - lens.size[2] / 2)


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


def quat_for(index, pitch_deg):
    """水平档 index（0=南）+ 俯仰角（度）→ 先绕 X 俯仰、再绕 Y 转 (180 - index*STEP)。"""
    phi = math.radians(180.0 - index * STEP)
    theta = math.radians(pitch_deg)
    qy = (0.0, math.sin(phi / 2), 0.0, math.cos(phi / 2))
    qx = (math.sin(theta / 2), 0.0, 0.0, math.cos(theta / 2))
    return qmul(qy, qx)


# ---------- 吊装（天花板） ----------
# 思路：吊装 = 地面姿态**绕灯的水平朝向轴转 180°**（底座翻到格顶、灯头朝下），
# 朝向不变、左右镜像（灯体左右对称，看不出来）。俯仰随之反向，所以取"补俯仰档"换回 UI 语义：
# 同一个 airport_ptilt_* 标签在地面/吊装上都是同一个世界俯仰角（面板读几何角度，两边一致）。

def comp_pitch(variant, pitch_index):
    """取反俯仰档（正负对称 → 首尾互补；每类模型的档数各自取长度）。"""
    return len(pitches_for(variant)) - 1 - pitch_index


def facing(index):
    """该朝向档的水平灯面方向（pitch = 0 档）。"""
    return qrot(quat_for(index, 0.0), (0.0, 0.0, -1.0))


def mount_quat(index):
    """吊装预旋转：绕灯的水平朝向轴转 180°（四元数 = 轴，w=0）。"""
    d = facing(index)
    return (d[0], d[1], d[2], 0.0)


def mount_point(index, point):
    """把地面姿态里的点绕方块中心转 180°：y=0 的底座 → y=1 的吊座。"""
    q = mount_quat(index)
    rel = tuple(point[i] - CENTER[i] for i in range(3))
    return tuple(CENTER[i] + qrot(q, rel)[i] for i in range(3))


def head_quat(mount, variant, index, pitch_index):
    """随俯仰的件（灯箱/前框/灯罩）的四元数：吊装取补俯仰档再叠加安装翻转。"""
    deg = pitches_for(variant)[pitch_index][2]
    if mount == MOUNT_CEILING:
        deg = pitches_for(variant)[comp_pitch(variant, pitch_index)][2]
        return qmul(mount_quat(index), quat_for(index, deg))
    return quat_for(index, deg)


def pan_quat(mount, index):
    """只随水平转向的件（U 型支架）的四元数。"""
    qy = quat_for(index, 0.0)
    if mount == MOUNT_CEILING:
        return qmul(mount_quat(index), qy)
    return qy


def piece_center_floor(variant, index, pitch_index, piece):
    """地面姿态下的件心：fixed 不动；pan 只绕竖轴转；head 绕枢轴先俯仰再水平转。"""
    if piece.group in ("fixed", "mount"):
        return piece.center
    center = piece.center
    if piece.group == "pan":
        q = quat_for(index, 0.0)
        rel = (center[0] - 0.5, 0.0, center[2] - 0.5)
        rotated = qrot(q, rel)
        return (0.5 + rotated[0], center[1], 0.5 + rotated[2])
    q = quat_for(index, pitches_for(variant)[pitch_index][2])
    pivot = pivot_for(variant)
    rel = tuple(center[i] - pivot[i] for i in range(3))
    rotated = qrot(q, rel)
    return tuple(pivot[i] + rotated[i] for i in range(3))


def pose_center(mount, variant, index, pitch_index, piece):
    if mount == MOUNT_CEILING:
        return mount_point(index, piece_center_floor(
            variant, index, comp_pitch(variant, pitch_index), piece))
    return piece_center_floor(variant, index, pitch_index, piece)


def placement_mount(mount, variant, index, pitch_index, piece):
    c = pose_center(mount, variant, index, pitch_index, piece)
    size = piece.size
    if piece.group == "fixed":
        # 旧模型底座/立柱在灯的竖轴上且左右/前后对称，吊装只需把件心 y 镜像，件体不用再转
        return tuple(c[i] - size[i] / 2 for i in range(3)), (0.0, 0.0, 0.0, 1.0)
    if piece.group == "mount":
        # 大灯底座/提手不是正方形：吊装要随整个安装翻转（地面仍不转）
        if mount == MOUNT_CEILING:
            q = mount_quat(index)
        else:
            return tuple(c[i] - size[i] / 2 for i in range(3)), (0.0, 0.0, 0.0, 1.0)
    elif piece.group == "pan":
        q = pan_quat(mount, index)
    else:
        q = head_quat(mount, variant, index, pitch_index)
    half = tuple(qrot(q, tuple(size[i] / 2 for i in range(3)))[i] for i in range(3))
    return tuple(c[i] - half[i] for i in range(3)), q


def bbox_mount(mount, variant, index, pitch_index):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in pieces_for(variant):
        size = piece.size
        t, q = placement_mount(mount, variant, index, pitch_index, piece)
        for cx in (0, size[0]):
            for cy in (0, size[1]):
                for cz in (0, size[2]):
                    p = qrot(q, (cx, cy, cz))
                    for i in range(3):
                        v = t[i] + p[i]
                        lo[i] = min(lo[i], v)
                        hi[i] = max(hi[i], v)
    return lo, hi


def beam_mount(mount, variant, index, pitch_index):
    q = head_quat(mount, variant, index, pitch_index)
    pivot = pivot_for(variant)
    if mount == MOUNT_CEILING:
        pivot = mount_point(index, pivot)
    start = tuple(pivot[i] + qrot(q, lens_local_for(variant))[i] for i in range(3))
    direction = qrot(q, (0.0, 0.0, -1.0))
    return start, direction


def pitch_box_offset(index, pitch_index, variant=LEGACY):
    """俯仰箱的「底面中心」相对方块角的偏移（后盖中心往下半个箱高）。

    ±45° 这类极端档位后盖会转到灯头附近，箱子离灯头箱会 < 0.25（决策半径 0.2 的余量不够）；
    这时沿「灯头箱 → 俯仰箱」方向把箱子轻推出去，保证至少 0.26 的间距（箱子仍在格内）。
    """
    rear_piece = piece_by_name(variant, "rear")
    cx, cy, cz = piece_center_floor(variant, index, pitch_index, rear_piece)
    bx, by, bz = cx, cy - PITCH_BOX_H * variant.scale / 2, cz
    ax, ay, az = 0.5, 0.25, 0.5
    dx, dy, dz = bx - ax, by - ay, bz - az
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dist > 1e-6 and dist < 0.26:
        k = 0.26 / dist
        bx, by, bz = ax + dx * k, ay + dy * k, az + dz * k
    return bx, by, bz


def bbox(variant, index, pitch_index):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in pieces_for(variant):
        size = piece.size
        t, q = placement_mount(MOUNT_FLOOR, variant, index, pitch_index, piece)
        for cx in (0, size[0]):
            for cy in (0, size[1]):
                for cz in (0, size[2]):
                    p = qrot(q, (cx, cy, cz))
                    for i in range(3):
                        v = t[i] + p[i]
                        lo[i] = min(lo[i], v)
                        hi[i] = max(hi[i], v)
    return lo, hi


def beam(variant, index, pitch_index):
    return beam_mount(MOUNT_FLOOR, variant, index, pitch_index)


# ---------- 生成 ----------
def summon(index, pitch_index, piece, predicate, src=None, mount=MOUNT_FLOOR, variant=LEGACY):
    name, block, size, _center, group, role, extra = piece
    t, q = placement_mount(mount, variant, index, pitch_index, piece)
    tags = ["airport_lamp"]
    extra_tags = list(extra)
    if role == "body":
        tags.append("airport_body")
        if src:
            tags.append(f"airport_src_{src}")
        brightness = ""
    else:
        tags += ["airport_lens", "airport_light_search"]
        brightness = "brightness:{block:15,sky:15},"
    tags += extra_tags
    if variant.key == "laser":
        tags.append(LASER_TAG)
    if group in ("pan", "head"):
        tags.append("airport_search_rot")
    tags.append(f"airport_dir_{index}")
    if variant.size_tag:
        tags.append(variant.size_tag)
    if group in ("pan", "head"):
        tags.append(tilt_tag(variant, pitch_index))
    if mount == MOUNT_CEILING:
        tags.append(CEILING_TAG)
    tagstr = '["' + '","'.join(tags) + '"]'
    b = brightness
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:8.0f}}')


def interaction(index, pitch_index, predicate, mount=MOUNT_FLOOR, variant=LEGACY):
    """只留一个交互箱：底座（开关/开面板）；灯头转向、后盖俯仰改由客户端面板做（26.26.0）。

    盒子以位置为底面中心，y 给箱底。吊装时箱子贴天花板（箱底 1-0.25k）。"""
    height = 0.25 * variant.scale
    power_offset = (1.0 - height) if mount == MOUNT_CEILING else 0.0
    power_y = "~" if abs(power_offset) < 1e-9 else "~" + fnum(power_offset)
    tags = ["airport_lamp", "airport_search_interact", "airport_search_power", f"airport_dir_{index}"]
    if variant.key == "laser":
        tags.append(LASER_TAG)
    if mount == MOUNT_CEILING:
        tags.append(CEILING_TAG)
    if variant.size_tag:
        tags.append(variant.size_tag)
    tagstr = '["' + '","'.join(tags) + '"]'
    return [f'execute if entity @s[{predicate}] align xyz run summon minecraft:interaction '
            f'~0.5 {power_y} ~0.5 {{width:{f1(0.5 * variant.scale)},'
            f'height:{f1(height)},response:1b,Tags:{tagstr}}}']


def piece_lines(mount, variant, default_pitch, note):
    out = []
    kind = kind_for(mount, variant)
    pieces = pieces_for(variant)
    pitches = pitches_for(variant)
    for i in range(DIR_COUNT):
        out.append(f"# 朝向 airport_dir_{i}（yaw {fnum(i * STEP, 2)}°）：{note}；16 档水平 × "
                   f"{len(pitches)} 档俯仰；放置默认{pitches[default_pitch][1]}，面板可调")
        pred = f"tag={kind},tag=airport_dir_{i}"
        if variant.size_tag:
            pred += f",tag={variant.size_tag}"
        for piece in pieces:
            if variant.model in ("moving", "laser"):
                if piece.name == SOURCE_PIECE:
                    for src in ("glow", "plain"):
                        out.append(summon(i, default_pitch, piece,
                                          f"{pred},tag=airport_src_{src}", src, mount, variant))
                else:
                    out.append(summon(i, default_pitch, piece, pred, mount=mount, variant=variant))
            elif piece.role == "body":
                for src in ("glow", "plain"):
                    out.append(summon(i, default_pitch, piece, f"{pred},tag=airport_src_{src}", src, mount, variant))
            else:
                out.append(summon(i, default_pitch, piece, pred, mount=mount, variant=variant))
        out.extend(interaction(i, default_pitch, pred, mount, variant))
    return out


def region_lines():
    out = [START]
    out.extend(piece_lines(MOUNT_FLOOR, LEGACY, default_pitch_for(LEGACY, MOUNT_FLOOR), "地面框 Facing 1"))
    out.append("")
    out.append("# ---- 吊装（天花板框 Facing 0）：地面姿态绕朝向轴转 180°，底座贴天花板；"
               "俯仰标签语义与地面一致（面板读几何角度）----")
    out.extend(piece_lines(MOUNT_CEILING, LEGACY, default_pitch_for(LEGACY, MOUNT_CEILING),
                           "天花板框 Facing 0"))
    for variant in VARIANTS[1:]:
        out.append("")
        if variant.key == "large":
            model_note = "移动头模型（灰底座/铁灰灯弓/黑灯箱 + 白玻璃灯罩，俯仰 ±90°）"
            number = "25"
        elif variant.key == "laser":
            model_note = "激光移动头模型（灰底座/细灯弓/扁黑灯箱 + 小石英灯孔，俯仰 ±90°）"
            number = "26"
        else:
            model_note = "旧模型"
            number = "25"
        out.append(f"# ---- {variant.paper}（{number} 号 {variant.scale:g}×，{model_note}）：独立纸名与尺寸；"
                   "地面 + 吊装 ----")
        out.extend(piece_lines(MOUNT_FLOOR, variant, default_pitch_for(variant, MOUNT_FLOOR),
                               f"地面框 Facing 1（{variant.paper}）"))
        out.append("")
        out.append(f"# ---- {variant.paper} 吊装：天花板框 Facing 0 ----")
        out.extend(piece_lines(MOUNT_CEILING, variant, default_pitch_for(variant, MOUNT_CEILING),
                               f"天花板框 Facing 0（{variant.paper}）"))
    out.append(END)
    return out


def transform_body(mount, variant, index, pitch_index, piece):
    """`data merge entity` 用的完整 transformation（四字段缺一会被重置）。"""
    t, q = placement_mount(mount, variant, index, pitch_index, piece)
    return (f'{{transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(piece.size)}}}}}')


def pose_cond(dir_index, pitch_index):
    return (f"tag=airport_target_d{dir_index},tag=airport_target_p{pitch_index}")


def apply_pose_lines(mount=MOUNT_FLOOR, variant=LEGACY):
    """按 target 落姿态：转动件 transformation + 换 dir/tilt 标签。"""
    label = "吊装" if mount == MOUNT_CEILING else "地面"
    out = [f"# 探照灯落姿态（{label}）：@s（灯罩）带 airport_target_d* + airport_target_p*；",
           "# 按 target 写转动件的 transformation，最后换 dir/tilt 标签。",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    if variant.key != "legacy":
        if variant.model == "moving":
            model_note = "移动头模型"
        elif variant.model == "laser":
            model_note = "激光移动头模型"
        else:
            model_note = "旧模型"
        out.insert(1, f"# 尺寸变体：{variant.paper}（{variant.scale:g}×，{model_note}）")
    pieces = pieces_for(variant)
    pitches = pitches_for(variant)
    pan_pieces = [piece for piece in pieces if piece.group == "pan"]
    head_pieces = [piece for piece in pieces if piece.group == "head"]
    # 支架只随水平转向：每个朝向写一次，不重复 7 份。
    for d in range(DIR_COUNT):
        for piece in pan_pieces:
            selector = piece.tags[0]
            out.append(f"execute if entity @s[tag=airport_target_d{d}] "
                       f"as @e[tag={selector},distance=..0.2,limit=1] run data merge entity @s "
                       f"{transform_body(mount, variant, d, 0, piece)}")
    # 灯头件随水平 + 俯仰：16 × 7 套。
    for d in range(DIR_COUNT):
        for p, _name, _deg in pitches:
            cond = pose_cond(d, p)
            for piece in head_pieces:
                selector = piece.tags[0]
                out.append(f"execute if entity @s[{cond}] as @e[tag={selector},distance=..0.2,limit=1] "
                           f"run data merge entity @s "
                           f"{transform_body(mount, variant, d, p, piece)}")

    for d in range(DIR_COUNT):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_{d}")
    for p, _name, _deg in pitches:
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove "
                   f"{tilt_tag(variant, p)}")
    for d in range(DIR_COUNT):
        for p, _name, _deg in pitches:
            out.append(f"execute if entity @s[{pose_cond(d, p)}] "
                       f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_{d}")
    for d in range(DIR_COUNT):
        for p, _name, _deg in pitches:
            out.append(f"execute if entity @s[{pose_cond(d, p)}] "
                       f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add "
                       f"{tilt_tag(variant, p)}")
    for d in range(DIR_COUNT):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_d{d}")
    for p, _name, _deg in pitches:
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_p{p}")
    return out


def apply_pose_dispatch_lines():
    out = ["# 光束灯/激光灯落姿态分派：按尺寸/安装方式走各自的姿态表（旧/小 112 套，大灯 208 套，激光灯 208 套）",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    # 激光灯带 airport_search_size_large（复用大灯 13 档/箱/UI），必须先按 airport_laser 分派
    out.append(f"execute if entity @s[tag={LASER_TAG},tag={CEILING_TAG}] "
               f"run function airport:search_apply_pose_laser_ceiling")
    out.append(f"execute if entity @s[tag={LASER_TAG}] unless entity @s[tag={CEILING_TAG}] "
               f"run function airport:search_apply_pose_laser_floor")
    for variant in VARIANTS[1:]:
        if variant.key == "laser":
            continue
        out.append(f"execute if entity @s[tag={variant.size_tag}] unless entity @s[tag={LASER_TAG}] "
                   f"if entity @s[tag={CEILING_TAG}] "
                   f"run function airport:search_apply_pose{variant.suffix}_ceiling")
        out.append(f"execute if entity @s[tag={variant.size_tag}] unless entity @s[tag={LASER_TAG}] "
                   f"unless entity @s[tag={CEILING_TAG}] "
                   f"run function airport:search_apply_pose{variant.suffix}_floor")
    out.append(f"execute unless entity @s[tag={VARIANTS[1].size_tag}] "
               f"unless entity @s[tag={VARIANTS[2].size_tag}] if entity @s[tag={CEILING_TAG}] "
               f"run function airport:search_apply_pose_ceiling")
    out.append(f"execute unless entity @s[tag={VARIANTS[1].size_tag}] "
               f"unless entity @s[tag={VARIANTS[2].size_tag}] unless entity @s[tag={CEILING_TAG}] "
               f"run function airport:search_apply_pose_floor")
    return out


# 两种模型的俯仰档位（旧/小 7 档、大灯 13 档；均每 15°/档）。按尺寸标签二选一。
PITCH_GROUPS = (
    ("moving", "if entity @s[tag=airport_search_size_large]", LARGE_PITCHES),
    ("classic", "unless entity @s[tag=airport_search_size_large]", PITCHES),
)


def pitch_targets_preserve_lines():
    """把当前俯仰标签原样复制成 target（转向/设朝向时保持俯仰）。"""
    out = []
    for _model, cond, pitches in PITCH_GROUPS:
        for p, _name, deg in pitches:
            out.append(f"execute {cond} if entity @s[tag={tilt_tag_for_deg(deg)}] "
                       f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p{p}")
    return out


def rotate_lines():
    """灯头箱右键：水平 +22.5°（16 档循环），俯仰保持不变。"""
    out = ["# 探照灯转向：@s（灯罩）当前 airport_dir_* → 下一档，俯仰不变",
           "# 三步：记 target → 落变换（search_apply_pose）→ 换 dir 标签",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "# 26.26.0 及更早的老灯先迁到 5 档俯仰标签（search_migrate_pitch）",
           "function airport:search_migrate_pitch"]
    for old in range(DIR_COUNT):
        new = (old + 1) % DIR_COUNT
        out.append(f"execute if entity @s[tag=airport_dir_{old}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_d{new}")
    out.extend(pitch_targets_preserve_lines())
    out.append("function airport:search_apply_pose")
    return out


def rotate_rev_lines():
    """面向客户端面板的"反向转向"：水平 −22.5°（16 档循环），俯仰不变。"""
    out = ["# 探照灯反向转向（面板按钮）：@s（灯罩）当前 airport_dir_* → 上一档，俯仰不变",
           "# 三步：记 target → 落变换（search_apply_pose）→ 换 dir 标签",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch"]
    for old in range(DIR_COUNT):
        new = (old + DIR_COUNT - 1) % DIR_COUNT
        out.append(f"execute if entity @s[tag=airport_dir_{old}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_d{new}")
    out.extend(pitch_targets_preserve_lines())
    out.append("function airport:search_apply_pose")
    return out


def pitch_lines():
    """后盖箱右键：俯仰在各自档数间循环（大灯 13 档、其余 7 档，均 15°/档），水平朝向不变。"""
    out = ["# 探照灯俯仰：@s（灯罩）当前 airport_tilt_* → 下一档，水平朝向不变",
           "# 三步：记 target → 落变换（search_apply_pose）→ 换 tilt 标签",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch"]
    for d in range(DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_dir_{d}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_d{d}")
    for _model, cond, pitches in PITCH_GROUPS:
        for p, _name, deg in pitches:
            nxt = (p + 1) % len(pitches)
            out.append(f"execute {cond} if entity @s[tag={tilt_tag_for_deg(deg)}] "
                       f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p{nxt}")
    out.append("function airport:search_apply_pose")
    return out


def migrate_lines():
    """把历史标签统一迁到角度标签 airport_ptilt_*：
    旧 5 档 airport_tilt_0..4（-30/-15/0/+15/+30）→ 角度标签；
    更旧 3 档 airport_pitch_0/1/2（+15/0/-15）→ 角度标签；
    完全没有标签的按尺寸补默认（大灯 0°，其余 +15°）。最后删掉旧标签。"""
    out = ["# 探照灯俯仰标签迁移：旧序号标签 → 角度标签 airport_ptilt_*（加档位不用再重排）",
           "# 旧 5 档 tilt_0..4 = -30/-15/0/+15/+30；更旧 3 档 pitch_0/1/2 = +15/0/-15",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    old5 = [(0, -30.0), (1, -15.0), (2, 0.0), (3, 15.0), (4, 30.0)]
    old3 = [(0, 15.0), (1, 0.0), (2, -15.0)]
    for idx, deg in old5:
        out.append(f"execute if entity @s[tag=airport_tilt_{idx}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add {tilt_tag_for_deg(deg)}")
    for idx, deg in old3:
        out.append(f"execute if entity @s[tag=airport_pitch_{idx}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add {tilt_tag_for_deg(deg)}")
    conds = " ".join(f"unless entity @s[tag={tag}]" for tag in all_tilt_tags())
    out.append(f"execute if entity @s[tag=airport_search_size_large] {conds} "
               f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add {tilt_tag_for_deg(0.0)}")
    out.append(f"execute unless entity @s[tag=airport_search_size_large] {conds} "
               f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add {tilt_tag_for_deg(15.0)}")
    for idx in range(5):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_tilt_{idx}")
    for idx in range(3):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_pitch_{idx}")
    return out


def set_tilt_lines(pitch_index):
    """旧动作号 10..16 的 7 档直设：@s = 灯罩；保留当前水平朝向。

    小灯/旧灯走 7 档；大灯仍映射到旧的 7 个角度（保证 26.12.25 及更早客户端可用）。
    新 13 档大灯走 `search_set_tilt_large_*`（动作号 17..29）。
    """
    legacy = PITCHES[pitch_index]
    large_idx = LARGE_LEGACY_PITCH_INDEXES[pitch_index]
    large = LARGE_PITCHES[large_idx]
    out = [f"# 旧 7 档动作号 10+{pitch_index}：把俯仰设到第 {pitch_index} 档"
           f"（其余 {legacy[1]}；大光束灯沿用 {large[1]}），水平朝向不变",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch",
           f"execute if entity @s[tag=airport_search_size_large] run tag @s add airport_target_p{large_idx}",
           f"execute unless entity @s[tag=airport_search_size_large] run tag @s add airport_target_p{pitch_index}"]
    for d in range(DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_dir_{d}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_d{d}")
    out.append("function airport:search_apply_pose")
    return out


def set_tilt_large_lines(pitch_index):
    """新动作号 17..29：大光束灯 13 档直设（每 15°）；@s = 灯罩；保留当前水平朝向。

    小灯误收到动作号 17..29 时直接返回，不改姿态。
    """
    _i, name, deg = LARGE_PITCHES[pitch_index]
    out = [f"# 大光束灯 13 档动作号 17+{pitch_index}：把俯仰设到第 {pitch_index} 档（{name}），水平朝向不变",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "execute unless entity @s[tag=airport_search_size_large] run return 0",
           "function airport:search_migrate_pitch",
           f"tag @s add airport_target_p{pitch_index}"]
    for d in range(DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_dir_{d}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_d{d}")
    out.append("function airport:search_apply_pose")
    return out


def set_dir_lines(dir_index):
    """复制/粘贴直接把水平朝向设到某一档：@s = 灯罩；俯仰保持不变。

    与 `set_tilt_lines` 对称：把当前俯仰标签复制成 target、把目标朝向写成 target，
    再交给 `search_apply_pose` 统一落变换并换标签。`@s` 是灯罩（同时带
    `airport_search_head` / `airport_search_rot`），所以 target 标签加在它自己身上即可。
    """
    out = [f"# 复制/粘贴：把水平朝向直接设到 yaw {fnum(dir_index * STEP, 2)}°"
           f"（airport_dir_{dir_index}），俯仰保持不变",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch",
           f"tag @s add airport_target_d{dir_index}"]
    out.extend(pitch_targets_preserve_lines())
    out.append("function airport:search_apply_pose")
    return out


def pickup_at_lines():
    """回收：执行位置 = 灯罩（方块角）。只删本灯的交互箱，**不按大半径**——相邻灯只隔 1 格。"""
    ceiling_boxes = []
    seen_boxes = set()
    for variant in VARIANTS[1:]:
        if (variant.size_tag, variant.scale) in seen_boxes:
            continue
        seen_boxes.add((variant.size_tag, variant.scale))
        ceiling_boxes.append(
            f"execute if entity @s[tag={CEILING_TAG},tag={variant.size_tag}] "
            f"positioned ~0.5 ~{fnum(1.0 - 0.25 * variant.scale)} ~0.5 run kill "
            f"@e[type=minecraft:interaction,tag=airport_search_power,distance=..0.05]")
    out = ["# 探照灯回收：执行位置 = 灯罩（方块角）",
           "# 底座箱偏移：地面 y=0；吊装按尺寸 y=1-0.25×缩放（旧 1.0×=0.75 / 小 0.5×=0.875 / 大 1.3×=0.675）",
           "# 老灯（≤26.26.0）另有灯头箱（0.5,0.25,0.5）和后盖俯仰箱（按姿态偏移）",
           "# 俯仰箱必须按姿态精确删：相邻灯的俯仰箱最近只有 ~0.5 格，用 1.1 半径会连带删掉邻居的箱（2026-12-10 修）",
           "# 另删两条共享总线（射程/张角 mcoo_beam + 亮度 mcoo_beam_light；0 尺寸数据交互箱，半径 0.9：吊装箱在 y+0.75 也够，相邻灯 ≥1 格不会被误删）",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch",
           "execute positioned ~0.5 ~ ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_power,distance=..0.05]",
           "execute if entity @s[tag=airport_search_ceiling] positioned ~0.5 ~0.75 ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_power,distance=..0.05]",
           *ceiling_boxes,
           "execute positioned ~0.5 ~0.25 ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_aim,distance=..0.05]",
           "execute positioned ~0.5 ~ ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_bus,distance=..0.9]",
           "execute positioned ~0.5 ~ ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_bus_light,distance=..0.9]"]
    for d in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            bx, by, bz = pitch_box_offset(d, p, LEGACY)
            out.append(f"execute if entity @s[tag=airport_dir_{d},tag={tilt_tag(LEGACY, p)}] "
                       f"positioned ~{fnum(bx)} ~{fnum(by)} ~{fnum(bz)} run kill "
                       f"@e[type=minecraft:interaction,tag=airport_search_pitch,distance=..0.05]")
    return out


def beam_lines():
    out = ["# 探照灯单盏光束（26.25.0 服务端粒子兜底，当前未在 tick 里调用，仅保留历史）",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    for i in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            tag = tilt_tag(LEGACY, p)
            out.append(f"# ---- airport_dir_{i} / {tag} ----")
            start, direction = beam(LEGACY, i, p)
            for step in range(BEAM_STEPS):
                dist = BEAM_SPACING * (step + 1)
                pos = [start[k] + direction[k] * dist for k in range(3)]
                scale = 0.7 + 0.28 * step
                out.append(f'execute if entity @s[tag=airport_dir_{i},tag={tag}] run particle '
                           f'minecraft:dust{{color:{DUST_COLOR},scale:{fnum(scale, 2)}}} '
                           f'~{fnum(pos[0])} ~{fnum(pos[1])} ~{fnum(pos[2])} 0 0 0 0 1 force')
            for k in (0.0, 0.6):
                pos = [start[j] + direction[j] * k for j in range(3)]
                out.append(f'execute if entity @s[tag=airport_dir_{i},tag={tag}] run particle '
                           f'minecraft:end_rod ~{fnum(pos[0])} ~{fnum(pos[1])} ~{fnum(pos[2])} 0 0 0 0 1 force')
    return out


def convert_lines(mount=MOUNT_FLOOR, variant=LEGACY):
    default_label = pitches_for(variant)[default_pitch_for(variant, mount)][1]
    if variant.model == "moving":
        model_note = "；大光束灯移动头模型（灰底座/铁灰灯弓/黑灯箱 + 白玻璃灯罩，俯仰 ±90°）"
    elif variant.model == "laser":
        model_note = "；激光灯移动头模型（灰底座/细灯弓/扁黑灯箱 + 小石英灯孔，俯仰 ±90°）"
    else:
        model_note = ""
    title = "激光灯（26 号）" if variant.key == "laser" else "探照灯（25 号）"
    if mount == MOUNT_CEILING:
        out = [f"# {title}吊装：天花板框（Facing 0）；按最近玩家 yaw 分 16 档（每 22.5°），灯面朝视线方向",
               "# 由 tools/gen_searchlight.py 生成，勿手改",
               "# 吊装 = 地面姿态绕灯的水平朝向轴转 180°（底座贴天花板）；"
               f"默认{default_label}{model_note}",
               f"tag @s add {kind_for(mount, variant)}"]
        if variant.size_tag:
            out.append(f"tag @s add {variant.size_tag}")
        out.append(f"tag @s add {CEILING_TAG}")
        if variant.key == "laser":
            out.append(f"tag @s add {LASER_TAG}")
    else:
        out = [f"# {title}：地面框（Facing 1）；按最近玩家 yaw 分 16 档（每 22.5°），灯面朝视线方向",
               "# 由 tools/gen_searchlight.py 生成，勿手改",
               "# 默认档 0（南）：8 格内没有玩家时也能出灯，不会吞掉框和纸",
               f"# 俯仰默认{default_label}；放置后可用客户端面板调俯仰{model_note}",
               f"tag @s add {kind_for(mount, variant)}"]
        if variant.size_tag:
            out.append(f"tag @s add {variant.size_tag}")
        if variant.key == "laser":
            out.append(f"tag @s add {LASER_TAG}")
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


def check_mount(mount, variant):
    errors = []
    label = "吊装" if mount == MOUNT_CEILING else "地面"
    overflow = 1e-9
    max_y = 0.0
    max_span = [0.0, 0.0, 0.0]
    pitches = pitches_for(variant)
    for p, _pname, pdeg in pitches:
        for i in range(DIR_COUNT):
            lo, hi = bbox_mount(mount, variant, i, p)
            start, direction = beam_mount(mount, variant, i, p)
            max_y = max(max_y, hi[1])
            for k in range(3):
                max_span[k] = max(max_span[k], hi[k] - lo[k])
            prefix = f"[{variant.paper}/{label}] pitch_{p}/dir_{i}"
            if min(lo) < -overflow or max(hi) > 1 + overflow:
                errors.append(f"{prefix}: 超出本格（{lo} .. {hi}）")
            if mount == MOUNT_FLOOR:
                if abs(lo[1]) > 1e-9:
                    errors.append(f"{prefix}: 没有贴地 (y0={lo[1]:.4f})")
                if hi[1] > 1.0 + overflow:
                    errors.append(f"{prefix}: 太高 ({hi[1]:.4f})")
                if variant.key == "legacy":
                    # 旧 1.0× 灯（≤26.26.0）可能还有灯头/后盖俯仰箱，保留旧校验
                    bx, by, bz = pitch_box_offset(i, p, LEGACY)
                    if not (0.0 <= bx < 1.0 and 0.0 <= by < 1.0 and 0.0 <= bz < 1.0):
                        errors.append(f"{prefix}: 俯仰箱偏移越界 ({bx:.3f},{by:.3f},{bz:.3f})")
                    ax, ay, az = 0.5, 0.25, 0.5
                    dist = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
                    if dist < 0.25:
                        errors.append(f"{prefix}: 俯仰箱离灯头箱太近 ({dist:.3f} < 0.25)")
            else:
                if abs(hi[1] - 1.0) > 1e-9:
                    errors.append(f"{prefix}: 吊座没有贴天花板 (y1={hi[1]:.4f})")
                if lo[1] < -overflow:
                    errors.append(f"{prefix}: 灯体低于格底 ({lo[1]:.4f})")
            if abs(math.sqrt(sum(c * c for c in direction)) - 1.0) > 1e-6:
                errors.append(f"{prefix}: 灯面方向不是单位向量 {direction}")
            if not (0.0 <= start[0] <= 1.0 and 0.0 <= start[1] <= 1.0 and 0.0 <= start[2] <= 1.0):
                errors.append(f"{prefix}: 光束起点不在格内 {start}")
            # 同一个 airport_ptilt_* 标签在地面/吊装两个安装方式下必须指向同一个世界俯仰角
            want = math.sin(math.radians(pdeg))
            if abs(direction[1] - want) > 1e-6:
                errors.append(f"{prefix}: 世界俯仰角不对 "
                              f"(dy={direction[1]:.6f}, 期望 {want:.6f})")
    width = 0.5 * variant.scale
    height = 0.25 * variant.scale
    box_y = (1.0 - height) if mount == MOUNT_CEILING else 0.0
    if not (0.0 <= 0.5 - width / 2 and 0.5 + width / 2 <= 1.0
            and 0.0 <= box_y and box_y + height <= 1.0):
        errors.append(f"[{variant.paper}/{label}] 交互箱超出本格")
    print(f"[{variant.paper}/{label}] 最大高度 {max_y:.4f}，最大尺寸 "
          f"{max_span[0]:.3f}×{max_span[1]:.3f}×{max_span[2]:.3f}，"
          f"交互箱 {width:.3f}×{height:.3f} @ y={box_y:.3f}，俯仰 "
          f"{', '.join(n for _i, n, _d in pitches)}")
    return errors


def check():
    print(f"朝向档数 {DIR_COUNT} × {fnum(STEP, 4)}°；安装方式：地面 + 吊装；尺寸变体："
          + "、".join(f"{v.paper}={v.scale:g}×（{v.model}，{len(pitches_for(v))} 档俯仰，"
                      f"{len(pieces_for(v))} 件）" for v in VARIANTS))
    errors = []
    for variant in VARIANTS:
        errors += check_mount(MOUNT_FLOOR, variant)
        errors += check_mount(MOUNT_CEILING, variant)
    # 26 号激光灯：独立模型/区域；检查每种安装方式 16 个石英灯罩、普通大灯白玻璃灯罩仍为 32 行
    laser_lens = [line for line in region_lines() if LASER_LIGHT_TAG in line and LASER_LENS_BLOCK in line]
    plain_lens = [line for line in region_lines() if "white_stained_glass" in line and '"airport_lens"' in line]
    if len(laser_lens) != DIR_COUNT * 2 or any(LASER_TAG not in line for line in laser_lens):
        errors.append(f"激光灯罩行数/标签不对：{len(laser_lens)} 行（期望 {DIR_COUNT * 2} 行、{LASER_LENS_BLOCK}+{LASER_TAG}）")
    if len(plain_lens) != DIR_COUNT * 2:
        errors.append(f"普通大灯白玻璃灯罩行数不对：{len(plain_lens)} 行（期望 {DIR_COUNT * 2}）")
    for mount in (MOUNT_FLOOR, MOUNT_CEILING):
        lines = convert_lines(mount, LASER)
        if f"tag @s add {LASER_TAG}" not in lines or lines[-1] != "function airport:convert_now":
            errors.append(f"激光灯 {mount} 转换函数缺少 {LASER_TAG} 或 convert_now")
    dispatch = apply_pose_dispatch_lines()
    if (not any("search_apply_pose_laser_floor" in line for line in dispatch)
            or not any("search_apply_pose_laser_ceiling" in line for line in dispatch)):
        errors.append("search_apply_pose 分派缺少激光灯姿态表")
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：{len(VARIANTS)} 个尺寸变体 × 地面/吊装 × {DIR_COUNT} 朝向 × "
          f"各自俯仰档 × 各自件数；地面贴地、吊装贴天花板、全部在 0..1 格内；"
          f"俯仰标签两安装方式世界角度一致；（旧 1.0× 地面）俯仰箱在格内")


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

    # 普通灯的全局 0.5 高小箱跳过探照灯（三种尺寸 × 地面/吊装都跳过）
    all_kinds = []
    for variant in VARIANTS:
        for mount in (MOUNT_FLOOR, MOUNT_CEILING):
            kind = kind_for(mount, variant)
            if kind not in all_kinds:
                all_kinds.append(kind)
    target = None
    for i, l in enumerate(lines):
        if l.startswith("execute unless entity @s[tag=airport_kind_signal]") and "height:0.5f" in l:
            line = l
            for tag in all_kinds:
                if f"tag={tag}]" not in line:
                    line = line.replace(" align xyz run summon minecraft:interaction",
                                        f" unless entity @s[tag={tag}] "
                                        f"align xyz run summon minecraft:interaction", 1)
            lines[i] = line
            target = line
            break
    if target is None:
        sys.exit("找不到全局交互箱行，未写入")
    if any(f"tag={tag}]" not in target for tag in all_kinds):
        sys.exit("全局交互箱未包含全部探照灯（尺寸 × 地面/吊装）排除条件，未写入")

    write_text(CONVERT_NOW, lines)
    write_text(BEAM_ONE, beam_lines())
    write_text(ROTATE_AT, rotate_lines())
    write_text(ROTATE_REV_AT, rotate_rev_lines())
    write_text(PITCH_AT, pitch_lines())
    write_text(APPLY_POSE, apply_pose_dispatch_lines())
    for variant in VARIANTS:
        write_text(convert_path(MOUNT_FLOOR, variant), convert_lines(MOUNT_FLOOR, variant))
        write_text(convert_path(MOUNT_CEILING, variant), convert_lines(MOUNT_CEILING, variant))
        write_text(apply_pose_path(MOUNT_FLOOR, variant), apply_pose_lines(MOUNT_FLOOR, variant))
        write_text(apply_pose_path(MOUNT_CEILING, variant), apply_pose_lines(MOUNT_CEILING, variant))
    write_text(PICKUP_AT, pickup_at_lines())
    write_text(MIGRATE, migrate_lines())
    for p, _name, _deg in PITCHES:
        write_text(set_tilt_path(p), set_tilt_lines(p))
    for p, _name, _deg in LARGE_PITCHES:
        write_text(set_tilt_large_path(p), set_tilt_large_lines(p))
    for d in range(DIR_COUNT):
        write_text(set_dir_path(d), set_dir_lines(d))
    convert_desc = "、".join(
        f"{os.path.basename(convert_path(mount, variant))} {len(convert_lines(mount, variant))} 行"
        for variant in VARIANTS for mount in (MOUNT_FLOOR, MOUNT_CEILING))
    print(f"已写入：探照灯/激光灯区域 {len(region_lines())} 行（{len(VARIANTS)} 个纸名 × 地面/吊装）；{convert_desc}；"
          f"search_beam_one.mcfunction {len(beam_lines())} 行；"
          f"search_rotate_at.mcfunction {len(rotate_lines())} 行；"
          f"search_pitch_at.mcfunction {len(pitch_lines())} 行；"
          f"search_apply_pose 分派 + {len(VARIANTS)} 个纸名 × 地面/吊装姿态表；"
          f"search_pickup_at.mcfunction {len(pickup_at_lines())} 行；"
          f"search_migrate_pitch + 7 个旧 set_tilt + 13 个大灯 set_tilt_large + 16 个 set_dir；"
          f"全局交互箱已跳过全部探照灯/激光灯 kind")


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
