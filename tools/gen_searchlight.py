#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""探照灯（25 号）：地面框（Facing 1）+ 天花板框（Facing 0，26.27.0），16 档水平 × 7 档俯仰。

用法：
    python tools/gen_searchlight.py            # 预览件表与包围盒
    python tools/gen_searchlight.py --check    # 只自检（地面/吊装各 112 套姿态）
    python tools/gen_searchlight.py --write    # 写回 convert_now / convert_search(_ceiling) /
                                               # search_apply_pose(_floor/_ceiling) / search_pickup_at 等

设计
----
* 两种安装方式，按展示框 Facing 区分（1 = 地面，0 = 天花板；墙面 2..5 不做）：
  放下时按最近玩家 yaw 分 16 档（每 22.5°），灯面朝玩家视线方向。
* **吊装 = 地面姿态绕灯的水平朝向轴转 180°**（底座翻到格顶、灯头朝下），俯仰取补档，
  所以同一个 airport_ptilt_* 标签在两种安装下世界俯仰角一致（客户端面板读几何算角度）。
* 整灯 5 件：底座 / 立柱 / 灯鼓 / 后盖 / 灯罩，全部原版方块、零资源包。
  底座、立柱不转；灯鼓、后盖、灯罩绕枢轴 P=(0.5, 0.45, 0.5) 先俯仰、再水平旋转。
* 1 个交互箱：底座（开关 / 开面板）；地面箱底 y=0、吊装箱底 y=0.75（贴天花板）。
* 状态 = 姿态（dir i × pitch p）共 112 套（16×7）；转向/俯仰都走「记 target → 落变换 → 换标签」，
  落变换按安装方式分派到 `search_apply_pose_floor` / `search_apply_pose_ceiling`。
* 光束由客户端模组画（`client/SearchlightCone`，跟随灯罩 left_rotation）；
  `search_beam_one` 是 26.25.0 的服务端粒子兜底，已不在 tick 里调用，仅保留历史。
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


def set_dir_path(dir_index):
    return os.path.join(FUNC, f"search_set_dir_{dir_index}_lens.mcfunction")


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
DEFAULT_PITCH = 4


def tilt_tag(pitch_index):
    """按角度命名的状态标签（airport_ptilt_m45/m30/m15/0/p15/p30/p45）。

    用角度而不是序号，是为了以后再加档位时**不用重排旧标签**（序号方案每次加档都得迁移）。
    """
    deg = PITCHES[pitch_index][2]
    if deg == 0:
        return "airport_ptilt_0"
    return "airport_ptilt_" + ("m" if deg < 0 else "p") + str(abs(int(deg)))


def tilt_tag_for_deg(deg):
    for p, _n, d in PITCHES:
        if abs(d - deg) < 1e-9:
            return tilt_tag(p)
    raise SystemExit(f"没有 {deg}° 这一档")
PIVOT = (0.5, 0.45, 0.5)
CENTER = (0.5, 0.5, 0.5)

# 安装方式：地面（Facing 1 展示框）/ 吊装（天花板 Facing 0 展示框）。壁挂（Facing 2..5）不做。
MOUNT_FLOOR = "floor"
MOUNT_CEILING = "ceiling"
CEILING_TAG = "airport_search_ceiling"
CEILING_KIND = "airport_kind_search_ceiling"
# 吊装默认取「持平」：上仰会立刻顶到天花板（遮挡会把它裁掉），持平/下压才是吊灯常用档
DEFAULT_PITCH_CEILING = 3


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
ROT_PIECES = ((2, "airport_search_box"), (3, "airport_search_rear"), (4, "airport_search_head"))
REAR_INDEX = 3
PITCH_BOX_W, PITCH_BOX_H = 0.375, 0.25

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


def quat_for(index, pitch_index):
    """水平档 index（0=南）+ 俯仰档 → 先绕 X 俯仰、再绕 Y 转 (180 - index*STEP)。"""
    phi = math.radians(180.0 - index * STEP)
    theta = math.radians(PITCHES[pitch_index][2])
    qy = (0.0, math.sin(phi / 2), 0.0, math.cos(phi / 2))
    qx = (math.sin(theta / 2), 0.0, 0.0, math.cos(theta / 2))
    return qmul(qy, qx)


def placement(index, pitch_index, piece):
    _name, _block, size, center, rotated, _role, _tags = piece
    if not rotated:
        t = tuple(center[i] - size[i] / 2 for i in range(3))
        return t, (0.0, 0.0, 0.0, 1.0)
    q = quat_for(index, pitch_index)
    rel = tuple(center[i] - PIVOT[i] for i in range(3))
    world_c = tuple(PIVOT[i] + qrot(q, rel)[i] for i in range(3))
    half = tuple(qrot(q, tuple(size[i] / 2 for i in range(3)))[i] for i in range(3))
    return tuple(world_c[i] - half[i] for i in range(3)), q


def piece_center(index, pitch_index, piece):
    _name, _block, size, center, rotated, _role, _tags = piece
    if not rotated:
        return center
    q = quat_for(index, pitch_index)
    rel = tuple(center[i] - PIVOT[i] for i in range(3))
    return tuple(PIVOT[i] + qrot(q, rel)[i] for i in range(3))


# ---------- 吊装（天花板） ----------
# 思路：吊装 = 地面姿态**绕灯的水平朝向轴转 180°**（底座翻到格顶、灯头朝下），
# 朝向不变、左右镜像（灯体左右对称，看不出来）。俯仰随之反向，所以取"补俯仰档"换回 UI 语义：
# 同一个 airport_ptilt_* 标签在地面/吊装上都是同一个世界俯仰角（面板读几何角度，两边一致）。

def comp_pitch(pitch_index):
    """取反俯仰档（±45° 对称 → 索引 0..6 互补）。"""
    return len(PITCHES) - 1 - pitch_index


def facing(index):
    """该朝向档的水平灯面方向（pitch = 0 档）。"""
    return qrot(quat_for(index, 3), (0.0, 0.0, -1.0))


def mount_quat(index):
    """吊装预旋转：绕灯的水平朝向轴转 180°（四元数 = 轴，w=0）。"""
    d = facing(index)
    return (d[0], d[1], d[2], 0.0)


def mount_point(index, point):
    """把地面姿态里的点绕方块中心转 180°：y=0 的底座 → y=1 的吊座。"""
    q = mount_quat(index)
    rel = tuple(point[i] - CENTER[i] for i in range(3))
    return tuple(CENTER[i] + qrot(q, rel)[i] for i in range(3))


def pose_quat(mount, index, pitch_index):
    if mount == MOUNT_CEILING:
        return qmul(mount_quat(index), quat_for(index, comp_pitch(pitch_index)))
    return quat_for(index, pitch_index)


def pose_center(mount, index, pitch_index, piece):
    if mount == MOUNT_CEILING:
        return mount_point(index, piece_center(index, comp_pitch(pitch_index), piece))
    return piece_center(index, pitch_index, piece)


def placement_mount(mount, index, pitch_index, piece):
    _name, _block, size, _center, rotated, _role, _tags = piece
    c = pose_center(mount, index, pitch_index, piece)
    if not rotated:
        # 底座/立柱在灯的竖轴上，吊装只是 y 镜像；件体本身上下对称，不用转
        return tuple(c[i] - size[i] / 2 for i in range(3)), (0.0, 0.0, 0.0, 1.0)
    q = pose_quat(mount, index, pitch_index)
    half = tuple(qrot(q, tuple(size[i] / 2 for i in range(3)))[i] for i in range(3))
    return tuple(c[i] - half[i] for i in range(3)), q


def bbox_mount(mount, index, pitch_index):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in PIECES:
        _name, _block, size, _center, _rot, _role, _tags = piece
        t, q = placement_mount(mount, index, pitch_index, piece)
        for cx in (0, size[0]):
            for cy in (0, size[1]):
                for cz in (0, size[2]):
                    p = qrot(q, (cx, cy, cz))
                    for i in range(3):
                        v = t[i] + p[i]
                        lo[i] = min(lo[i], v)
                        hi[i] = max(hi[i], v)
    return lo, hi


def beam_mount(mount, index, pitch_index):
    q = pose_quat(mount, index, pitch_index)
    pivot = pose_center(mount, index, pitch_index, PIECES[2])
    start = tuple(pivot[i] + qrot(q, LENS_LOCAL)[i] for i in range(3))
    direction = qrot(q, (0.0, 0.0, -1.0))
    return start, direction


def pitch_box_offset(index, pitch_index):
    """俯仰箱的「底面中心」相对方块角的偏移（后盖中心往下半个箱高）。

    ±45° 这类极端档位后盖会转到灯头附近，箱子离灯头箱会 < 0.25（决策半径 0.2 的余量不够）；
    这时沿「灯头箱 → 俯仰箱」方向把箱子轻推出去，保证至少 0.26 的间距（箱子仍在格内）。
    """
    cx, cy, cz = piece_center(index, pitch_index, PIECES[REAR_INDEX])
    bx, by, bz = cx, cy - PITCH_BOX_H / 2, cz
    ax, ay, az = 0.5, 0.25, 0.5
    dx, dy, dz = bx - ax, by - ay, bz - az
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    if dist > 1e-6 and dist < 0.26:
        k = 0.26 / dist
        bx, by, bz = ax + dx * k, ay + dy * k, az + dz * k
    return bx, by, bz


def bbox(index, pitch_index):
    lo = [1e9] * 3
    hi = [-1e9] * 3
    for piece in PIECES:
        _name, _block, size, _center, _rot, _role, _tags = piece
        t, q = placement(index, pitch_index, piece)
        for cx in (0, size[0]):
            for cy in (0, size[1]):
                for cz in (0, size[2]):
                    p = qrot(q, (cx, cy, cz))
                    for i in range(3):
                        v = t[i] + p[i]
                        lo[i] = min(lo[i], v)
                        hi[i] = max(hi[i], v)
    return lo, hi


def beam(index, pitch_index):
    q = quat_for(index, pitch_index)
    start = tuple(PIVOT[i] + qrot(q, LENS_LOCAL)[i] for i in range(3))
    direction = qrot(q, (0.0, 0.0, -1.0))
    return start, direction


# ---------- 生成 ----------
def summon(index, pitch_index, piece, predicate, src=None, mount=MOUNT_FLOOR):
    name, block, size, _center, rotated, role, extra = piece
    t, q = placement_mount(mount, index, pitch_index, piece)
    tags = ["airport_lamp"]
    extra_tags = list(extra)
    if role == "body":
        tags += ["airport_body", f"airport_src_{src}"]
        brightness = ""
    else:
        tags += ["airport_lens", "airport_light_search"]
        brightness = "brightness:{block:15,sky:15},"
    tags += extra_tags + [f"airport_dir_{index}"]
    if rotated:
        tags.append(tilt_tag(pitch_index))
    if mount == MOUNT_CEILING:
        tags.append(CEILING_TAG)
    tagstr = '["' + '","'.join(tags) + '"]'
    b = brightness
    return (f'execute if entity @s[{predicate}] align xyz run summon minecraft:block_display ~ ~ ~ '
            f'{{block_state:{{Name:"{block}"}},Tags:{tagstr},'
            f'transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(size)}}},{b}view_range:8.0f}}')


def interaction(index, pitch_index, predicate, mount=MOUNT_FLOOR):
    """只留一个交互箱：底座（开关/开面板）；灯头转向、后盖俯仰改由客户端面板做（26.26.0）。

    盒子以位置为底面中心，y 给箱底。吊装时箱子贴天花板（箱底 0.75）。"""
    power_y = "~0.75" if mount == MOUNT_CEILING else "~"
    tags = ["airport_lamp", "airport_search_interact", "airport_search_power", f"airport_dir_{index}"]
    if mount == MOUNT_CEILING:
        tags.append(CEILING_TAG)
    tagstr = '["' + '","'.join(tags) + '"]'
    return [f'execute if entity @s[{predicate}] align xyz run summon minecraft:interaction '
            f'~0.5 {power_y} ~0.5 {{width:0.5f,height:0.25f,response:1b,Tags:{tagstr}}}']


def piece_lines(mount, kind, default_pitch, note):
    out = []
    for i in range(DIR_COUNT):
        out.append(f"# 朝向 airport_dir_{i}（yaw {fnum(i * STEP, 2)}°）：{note}；16 档水平 × 7 档俯仰；"
                   f"放置默认{PITCHES[default_pitch][1]}，面板可调")
        pred = f"tag={kind},tag=airport_dir_{i}"
        for piece in PIECES:
            if piece[5] == "body":
                for src in ("glow", "plain"):
                    out.append(summon(i, default_pitch, piece, f"{pred},tag=airport_src_{src}", src, mount))
            else:
                out.append(summon(i, default_pitch, piece, pred, mount=mount))
        out.extend(interaction(i, default_pitch, pred, mount))
    return out


def region_lines():
    out = [START]
    out.extend(piece_lines(MOUNT_FLOOR, "airport_kind_search", DEFAULT_PITCH, "地面框 Facing 1"))
    out.append("")
    out.append("# ---- 吊装（天花板框 Facing 0）：地面姿态绕朝向轴转 180°，底座贴天花板；"
               "俯仰标签语义与地面一致（面板读几何角度）----")
    out.extend(piece_lines(MOUNT_CEILING, CEILING_KIND, DEFAULT_PITCH_CEILING, "天花板框 Facing 0"))
    out.append(END)
    return out


def transform_body(mount, index, pitch_index, piece):
    """`data merge entity` 用的完整 transformation（四字段缺一会被重置）。"""
    t, q = placement_mount(mount, index, pitch_index, piece)
    return (f'{{transformation:{{translation:{vf(t)},left_rotation:{vf(q)},'
            f'right_rotation:[0f,0f,0f,1f],scale:{vf(piece[2])}}}}}')


def pose_cond(dir_index, pitch_index):
    return (f"tag=airport_target_d{dir_index},tag=airport_target_p{pitch_index}")


def apply_pose_lines(mount=MOUNT_FLOOR):
    """按 target 落 112 套姿态：三个转动件 transformation + 换 dir/tilt 标签。"""
    label = "吊装" if mount == MOUNT_CEILING else "地面"
    out = [f"# 探照灯落姿态（{label}）：@s（灯罩）带 airport_target_d* + airport_target_p*；",
           "# 按 target 写三个转动件的 transformation，最后换 dir/tilt 标签。",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    for d in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            cond = pose_cond(d, p)
            for idx, tag in ROT_PIECES:
                out.append(f"execute if entity @s[{cond}] as @e[tag={tag},distance=..0.2,limit=1] "
                           f"run data merge entity @s {transform_body(mount, d, p, PIECES[idx])}")

    for d in range(DIR_COUNT):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_{d}")
    for p, _name, _deg in PITCHES:
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove {tilt_tag(p)}")
    for d in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            out.append(f"execute if entity @s[{pose_cond(d, p)}] "
                       f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_{d}")
    for d in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            out.append(f"execute if entity @s[{pose_cond(d, p)}] "
                       f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add {tilt_tag(p)}")
    for d in range(DIR_COUNT):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_d{d}")
    for p, _name, _deg in PITCHES:
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_p{p}")
    return out


def apply_pose_dispatch_lines():
    return ["# 探照灯落姿态分派：按安装方式走各自的 112 套姿态表",
            "# 由 tools/gen_searchlight.py 生成，勿手改",
            f"execute if entity @s[tag={CEILING_TAG}] run function airport:search_apply_pose_ceiling",
            f"execute unless entity @s[tag={CEILING_TAG}] run function airport:search_apply_pose_floor"]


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
    for p, _name, _deg in PITCHES:
        out.append(f"execute if entity @s[tag={tilt_tag(p)}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p{p}")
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
    for p, _name, _deg in PITCHES:
        out.append(f"execute if entity @s[tag={tilt_tag(p)}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p{p}")
    out.append("function airport:search_apply_pose")
    return out


def pitch_lines():
    """后盖箱右键：俯仰在 5 档间循环（下压 30° → 下压 15° → 持平 → 上仰 15° → 上仰 30°），水平朝向不变。"""
    out = ["# 探照灯俯仰：@s（灯罩）当前 airport_tilt_* → 下一档，水平朝向不变",
           "# 三步：记 target → 落变换（search_apply_pose）→ 换 tilt 标签",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch"]
    for d in range(DIR_COUNT):
        out.append(f"execute if entity @s[tag=airport_dir_{d}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_d{d}")
    for p, _name, _deg in PITCHES:
        nxt = (p + 1) % len(PITCHES)
        out.append(f"execute if entity @s[tag={tilt_tag(p)}] "
                   f"as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p{nxt}")
    out.append("function airport:search_apply_pose")
    return out


def migrate_lines():
    """把历史标签统一迁到角度标签 airport_ptilt_*：
    旧 5 档 airport_tilt_0..4（-30/-15/0/+15/+30）→ 角度标签；
    更旧 3 档 airport_pitch_0/1/2（+15/0/-15）→ 角度标签；
    完全没有标签的按 +15° 补。最后删掉旧标签。"""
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
    conds = " ".join(f"unless entity @s[tag={tilt_tag(p)}]" for p in range(len(PITCHES)))
    out.append(f"execute {conds} as @e[tag=airport_search_rot,distance=..0.2] run tag @s add {tilt_tag(DEFAULT_PITCH)}")
    for idx in range(5):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_tilt_{idx}")
    for idx in range(3):
        out.append(f"execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_pitch_{idx}")
    return out


def set_tilt_lines(pitch_index):
    """面板滑条直接把俯仰设到某一档：@s = 灯罩；保留当前水平朝向。"""
    out = [f"# 面板滑条：把俯仰设到 {PITCHES[pitch_index][1]}（{tilt_tag(pitch_index)}），水平朝向不变",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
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
    for p, _name, _deg in PITCHES:
        out.append(f"execute if entity @s[tag={tilt_tag(p)}] run tag @s add airport_target_p{p}")
    out.append("function airport:search_apply_pose")
    return out


def pickup_at_lines():
    """回收：执行位置 = 灯罩（方块角）。只删本灯的交互箱，**不按大半径**——相邻灯只隔 1 格。"""
    out = ["# 探照灯回收：执行位置 = 灯罩（方块角）",
           "# 底座箱固定偏移（地面 y=0 / 吊装 y=0.75）；老灯（≤26.26.0）另有灯头箱（0.5,0.25,0.5）和后盖俯仰箱（按姿态偏移）",
           "# 俯仰箱必须按姿态精确删：相邻灯的俯仰箱最近只有 ~0.5 格，用 1.1 半径会连带删掉邻居的箱（2026-12-10 修）",
           "# 另删两条共享总线（射程/张角 mcoo_beam + 亮度 mcoo_beam_light；0 尺寸数据交互箱，半径 0.9：吊装箱在 y+0.75 也够，相邻灯 ≥1 格不会被误删）",
           "# 由 tools/gen_searchlight.py 生成，勿手改",
           "function airport:search_migrate_pitch",
           "execute positioned ~0.5 ~ ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_power,distance=..0.05]",
           "execute if entity @s[tag=airport_search_ceiling] positioned ~0.5 ~0.75 ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_power,distance=..0.05]",
           "execute positioned ~0.5 ~0.25 ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_aim,distance=..0.05]",
           "execute positioned ~0.5 ~ ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_bus,distance=..0.9]",
           "execute positioned ~0.5 ~ ~0.5 run kill "
           "@e[type=minecraft:interaction,tag=airport_search_bus_light,distance=..0.9]"]
    for d in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            bx, by, bz = pitch_box_offset(d, p)
            out.append(f"execute if entity @s[tag=airport_dir_{d},tag={tilt_tag(p)}] "
                       f"positioned ~{fnum(bx)} ~{fnum(by)} ~{fnum(bz)} run kill "
                       f"@e[type=minecraft:interaction,tag=airport_search_pitch,distance=..0.05]")
    return out


def beam_lines():
    out = ["# 探照灯单盏光束（26.25.0 服务端粒子兜底，当前未在 tick 里调用，仅保留历史）",
           "# 由 tools/gen_searchlight.py 生成，勿手改"]
    for i in range(DIR_COUNT):
        for p, _name, _deg in PITCHES:
            out.append(f"# ---- airport_dir_{i} / {tilt_tag(p)} ----")
            start, direction = beam(i, p)
            for step in range(BEAM_STEPS):
                dist = BEAM_SPACING * (step + 1)
                pos = [start[k] + direction[k] * dist for k in range(3)]
                scale = 0.7 + 0.28 * step
                out.append(f'execute if entity @s[tag=airport_dir_{i},tag={tilt_tag(p)}] run particle '
                           f'minecraft:dust{{color:{DUST_COLOR},scale:{fnum(scale, 2)}}} '
                           f'~{fnum(pos[0])} ~{fnum(pos[1])} ~{fnum(pos[2])} 0 0 0 0 1 force')
            for k in (0.0, 0.6):
                pos = [start[j] + direction[j] * k for j in range(3)]
                out.append(f'execute if entity @s[tag=airport_dir_{i},tag={tilt_tag(p)}] run particle '
                           f'minecraft:end_rod ~{fnum(pos[0])} ~{fnum(pos[1])} ~{fnum(pos[2])} 0 0 0 0 1 force')
    return out


def convert_lines(mount=MOUNT_FLOOR):
    if mount == MOUNT_CEILING:
        out = ["# 探照灯（25 号）吊装：天花板框（Facing 0）；按最近玩家 yaw 分 16 档（每 22.5°），灯面朝视线方向",
               "# 由 tools/gen_searchlight.py 生成，勿手改",
               "# 吊装 = 地面姿态绕灯的水平朝向轴转 180°（底座贴天花板）；默认持平，上仰会立刻顶到天花板",
               f"tag @s add {CEILING_KIND}",
               f"tag @s add {CEILING_TAG}"]
    else:
        out = ["# 探照灯（25 号）：地面框（Facing 1）；按最近玩家 yaw 分 16 档（每 22.5°），灯面朝视线方向",
               "# 由 tools/gen_searchlight.py 生成，勿手改",
               "# 默认档 0（南）：8 格内没有玩家时也能出灯，不会吞掉框和纸",
               "# 俯仰默认上仰 15°；放置后可用客户端面板调俯仰",
               "tag @s add airport_kind_search"]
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


def check_mount(mount):
    errors = []
    label = "吊装" if mount == MOUNT_CEILING else "地面"
    for p, pname, pdeg in PITCHES:
        print(f"-- [{label}] pitch_{p} {pname} ({pdeg:+.1f}°) --")
        for i in range(DIR_COUNT):
            lo, hi = bbox_mount(mount, i, p)
            start, direction = beam_mount(mount, i, p)
            span = [hi[k] - lo[k] for k in range(3)]
            extra = ""
            if mount == MOUNT_FLOOR:
                bx, by, bz = pitch_box_offset(i, p)
                extra = f" 俯仰箱=({bx:.3f},{by:.3f},{bz:.3f})"
            print(f"  dir_{i:<2d} x[{lo[0]:.4f},{hi[0]:.4f}] y[{lo[1]:.4f},{hi[1]:.4f}] "
                  f"z[{lo[2]:.4f},{hi[2]:.4f}] 尺寸={span[0]:.3f}×{span[1]:.3f}×{span[2]:.3f} "
                  f"灯面=({direction[0]:.2f},{direction[1]:.2f},{direction[2]:.2f}){extra}")
            if min(lo) < -1e-9 or max(hi) > 1 + 1e-9:
                errors.append(f"[{mount}] pitch_{p}/dir_{i}: 超出本格（{lo} .. {hi}）")
            if mount == MOUNT_FLOOR:
                if abs(lo[1]) > 1e-9:
                    errors.append(f"[floor] pitch_{p}/dir_{i}: 没有贴地 (y0={lo[1]:.4f})")
                if hi[1] > 0.95:
                    errors.append(f"[floor] pitch_{p}/dir_{i}: 太高 ({hi[1]:.4f})")
                # 俯仰箱必须在格内（summon 用 align xyz + ~offset，负偏移会掉到隔壁方块）
                bx, by, bz = pitch_box_offset(i, p)
                if not (0.0 <= bx < 1.0 and 0.0 <= by < 1.0 and 0.0 <= bz < 1.0):
                    errors.append(f"[floor] pitch_{p}/dir_{i}: 俯仰箱偏移越界 ({bx:.3f},{by:.3f},{bz:.3f})")
                # 俯仰箱与灯头箱（0.5,0.25,0.5）要拉开 > 0.25，否则 take_lamp_step 的 0.2 判别会串
                ax, ay, az = 0.5, 0.25, 0.5
                dist = math.sqrt((bx - ax) ** 2 + (by - ay) ** 2 + (bz - az) ** 2)
                if dist < 0.25:
                    errors.append(f"[floor] pitch_{p}/dir_{i}: 俯仰箱离灯头箱太近 ({dist:.3f} < 0.25)")
            else:
                if abs(hi[1] - 1.0) > 1e-9:
                    errors.append(f"[ceiling] pitch_{p}/dir_{i}: 吊座没有贴天花板 (y1={hi[1]:.4f})")
                if lo[1] < -1e-9:
                    errors.append(f"[ceiling] pitch_{p}/dir_{i}: 灯体低于格底 ({lo[1]:.4f})")
            if abs(math.sqrt(sum(c * c for c in direction)) - 1.0) > 1e-6:
                errors.append(f"[{mount}] pitch_{p}/dir_{i}: 灯面方向不是单位向量 {direction}")
            if not (0.0 <= start[0] <= 1.0 and 0.0 <= start[1] <= 1.0 and 0.0 <= start[2] <= 1.0):
                errors.append(f"[{mount}] pitch_{p}/dir_{i}: 光束起点不在格内 {start}")
            # 同一个 airport_ptilt_* 标签在地面/吊装两个安装方式下必须指向同一个世界俯仰角
            want = math.sin(math.radians(pdeg))
            if abs(direction[1] - want) > 1e-6:
                errors.append(f"[{mount}] pitch_{p}/dir_{i}: 世界俯仰角不对 "
                              f"(dy={direction[1]:.6f}, 期望 {want:.6f})")
    return errors


def check():
    print(f"朝向档数 {DIR_COUNT} × {fnum(STEP, 4)}°，俯仰 {len(PITCHES)} 档 "
          f"({', '.join(n for _i, n, _d in PITCHES)})，件数 {len(PIECES)}；安装方式：地面 + 吊装")
    errors = check_mount(MOUNT_FLOOR) + check_mount(MOUNT_CEILING)
    if errors:
        for e in errors:
            print("ERROR", e)
        sys.exit(1)
    print(f"件表自检通过：地面/吊装 各 {DIR_COUNT} 朝向 × {len(PITCHES)} 俯仰 × {len(PIECES)} 件；"
          f"地面贴地、吊装贴天花板、全部在 0..1 格内；俯仰标签两安装方式世界角度一致；"
          f"（地面）俯仰箱在格内且与灯头箱拉开 ≥ 0.25")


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

    # 普通灯的全局 0.5 高小箱跳过探照灯（探照灯自带 0.75 高箱）；地面/吊装两个 kind 都要跳过
    target = None
    for i, l in enumerate(lines):
        if l.startswith("execute unless entity @s[tag=airport_kind_signal]") and "height:0.5f" in l:
            line = l
            for tag in ("airport_kind_search", "airport_kind_search_ceiling"):
                if f"tag={tag}]" not in line:
                    line = line.replace(" align xyz run summon minecraft:interaction",
                                        f" unless entity @s[tag={tag}] "
                                        f"align xyz run summon minecraft:interaction", 1)
            lines[i] = line
            target = line
            break
    if target is None:
        sys.exit("找不到全局交互箱行，未写入")
    if "tag=airport_kind_search]" not in target or "tag=airport_kind_search_ceiling]" not in target:
        sys.exit("全局交互箱未包含探照灯（地面/吊装）排除条件，未写入")

    write_text(CONVERT_NOW, lines)
    write_text(CONVERT_SEARCH, convert_lines(MOUNT_FLOOR))
    write_text(CONVERT_SEARCH_CEILING, convert_lines(MOUNT_CEILING))
    write_text(BEAM_ONE, beam_lines())
    write_text(ROTATE_AT, rotate_lines())
    write_text(ROTATE_REV_AT, rotate_rev_lines())
    write_text(PITCH_AT, pitch_lines())
    write_text(APPLY_POSE, apply_pose_dispatch_lines())
    write_text(APPLY_POSE_FLOOR, apply_pose_lines(MOUNT_FLOOR))
    write_text(APPLY_POSE_CEILING, apply_pose_lines(MOUNT_CEILING))
    write_text(PICKUP_AT, pickup_at_lines())
    write_text(MIGRATE, migrate_lines())
    for p, _name, _deg in PITCHES:
        write_text(set_tilt_path(p), set_tilt_lines(p))
    for d in range(DIR_COUNT):
        write_text(set_dir_path(d), set_dir_lines(d))
    print(f"已写入：探照灯区域 {len(region_lines())} 行（地面 + 吊装）；"
          f"convert_search.mcfunction {len(convert_lines(MOUNT_FLOOR))} 行；"
          f"convert_search_ceiling.mcfunction {len(convert_lines(MOUNT_CEILING))} 行；"
          f"search_beam_one.mcfunction {len(beam_lines())} 行；"
          f"search_rotate_at.mcfunction {len(rotate_lines())} 行；"
          f"search_pitch_at.mcfunction {len(pitch_lines())} 行；"
          f"search_apply_pose 分派 + 地面 {len(apply_pose_lines(MOUNT_FLOOR))} 行 / 吊装 {len(apply_pose_lines(MOUNT_CEILING))} 行；"
          f"search_pickup_at.mcfunction {len(pickup_at_lines())} 行；"
          f"search_migrate_pitch + 7 个 set_tilt + 16 个 set_dir；"
          f"全局交互箱已跳过探照灯（地面/吊装）")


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
