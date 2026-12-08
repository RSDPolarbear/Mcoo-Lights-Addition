#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mcoo-Lights-addition 可复现构建脚本。

用法：
    python tools/build.py            # 校验 + 打包 dist/
    python tools/build.py --check    # 只校验，不打包

产物：
    dist/Mcoo-Lights-addition-<VERSION>-datapack.zip
    dist/Mcoo-Lights-addition-<VERSION>-resourcepack.zip

约定（见 AGENTS.md 铁律九）：
  * zip 内路径一律正斜杠，pack.mcmeta、data/、assets/ 必须在根；
  * 版本号唯一事实源是仓库根的 VERSION 文件；
  * 构建完打印资源包 SHA-1，供 server.properties 的 resource-pack-sha1 使用。
"""

import hashlib
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATAPACK = os.path.join(ROOT, "datapack")
RESOURCEPACK = os.path.join(ROOT, "resourcepack")
DIST = os.path.join(ROOT, "dist")

PACK_FORMATS = {"datapack": 107, "resourcepack": 88}


def read_version():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        return f.read().strip()


def check_json():
    errors = []
    for folder in (DATAPACK, RESOURCEPACK):
        for base, _, files in os.walk(folder):
            for name in files:
                if not name.endswith(".json"):
                    continue
                path = os.path.join(base, name)
                with open(path, "rb") as f:
                    raw = f.read()
                if raw.startswith(b"\xef\xbb\xbf"):
                    errors.append(f"BOM: {os.path.relpath(path, ROOT)}（JSON 不能带 BOM）")
                try:
                    json.loads(raw.decode("utf-8-sig"))
                except Exception as exc:  # noqa: BLE001
                    errors.append(f"JSON: {os.path.relpath(path, ROOT)}: {exc}")
    return errors


def check_pack_mcmeta():
    errors = []
    for kind, folder in (("datapack", DATAPACK), ("resourcepack", RESOURCEPACK)):
        path = os.path.join(folder, "pack.mcmeta")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        actual = data["pack"].get("pack_format")
        if actual != PACK_FORMATS[kind]:
            errors.append(f"{kind}/pack.mcmeta: pack_format={actual}，应为 {PACK_FORMATS[kind]}")
    return errors


def check_function_refs():
    errors = []
    func_dir = os.path.join(DATAPACK, "data", "airport", "function")
    known = {n[:-len(".mcfunction")] for n in os.listdir(func_dir) if n.endswith(".mcfunction")}
    pattern = re.compile(r"\bfunction\s+airport:([a-z0-9_]+)")
    for name in sorted(known):
        path = os.path.join(func_dir, name + ".mcfunction")
        with open(path, encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                for match in pattern.finditer(line):
                    if match.group(1) not in known:
                        errors.append(f"{name}.mcfunction:{lineno}: 引用了不存在的函数 {match.group(1)}")
    return errors


def check_pickup_tags():
    """回收按灯罩标签还纸：take_lamp_corner 认的 airport_light_* 必须真的写进某个 summon 的 Tags。

    这类漏标签不会报命令错误，只会"灯收走了但纸没还回来"，线上极难发现，所以进构建校验。
    """
    errors = []
    take = os.path.join(DATAPACK, "data", "airport", "function", "take_lamp_corner.mcfunction")
    conv = os.path.join(DATAPACK, "data", "airport", "function", "convert_now.mcfunction")
    wanted = set()
    with open(take, encoding="utf-8") as f:
        for line in f:
            wanted.update(re.findall(r"tag=(airport_light_[a-z_]+)", line))
    have = set()
    with open(conv, encoding="utf-8") as f:
        for line in f:
            if "summon minecraft:block_display" not in line:
                continue
            m = re.search(r"Tags:\[([^\]]*)\]", line)
            if m:
                have.update(t for t in re.findall(r'"([^"]+)"', m.group(1))
                            if t.startswith("airport_light_"))
    for tag in sorted(wanted - have):
        errors.append(f"take_lamp_corner 认 {tag}，但 convert_now 没有任何 summon 带上它"
                      f"（灯罩漏标签 → 回收不还纸）")
    return errors


def check_data_merge_target():
    """`data merge entity` 只接受单个实体：目标不是 @s 会在解析期整段函数加载失败。

    这条错误不会在别处报，只会让函数"凭空消失"（Unknown function），所以进构建校验。
    """
    errors = []
    func_dir = os.path.join(DATAPACK, "data", "airport", "function")
    pattern = re.compile(r"data merge entity (\S+)")
    for name in sorted(os.listdir(func_dir)):
        if not name.endswith(".mcfunction"):
            continue
        with open(os.path.join(func_dir, name), encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                if line.lstrip().startswith("#"):
                    continue
                for m in pattern.finditer(line):
                    if m.group(1) != "@s":
                        errors.append(f"{name}.mcfunction:{lineno}: data merge entity 的目标是 "
                                      f"{m.group(1)}，只允许 @s（多目标会解析失败）")
    return errors


def check_zip_slash(path):
    if not os.path.exists(path):
        return []
    with zipfile.ZipFile(path) as z:
        bad = [n for n in z.namelist() if "\\" in n]
    return [f"{os.path.basename(path)}: {len(bad)} 个条目用了反斜杠"] if bad else []


def build(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    count = 0
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for base, _, files in os.walk(src):
            for name in sorted(files):
                full = os.path.join(base, name)
                rel = os.path.relpath(full, src).replace(os.sep, "/")
                z.write(full, rel)
                count += 1
    return count


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    check_only = "--check" in sys.argv
    version = read_version()
    print(f"Mcoo-Lights-addition v{version}")

    errors = (check_json() + check_pack_mcmeta() + check_function_refs()
              + check_pickup_tags() + check_data_merge_target())
    if errors:
        for e in errors:
            print("  ERROR", e)
        sys.exit(1)
    print("  校验通过：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标")

    if check_only:
        return

    os.makedirs(DIST, exist_ok=True)
    dp = os.path.join(DIST, f"Mcoo-Lights-addition-{version}-datapack.zip")
    rp = os.path.join(DIST, f"Mcoo-Lights-addition-{version}-resourcepack.zip")
    n_dp = build(DATAPACK, dp)
    n_rp = build(RESOURCEPACK, rp)
    for e in check_zip_slash(dp) + check_zip_slash(rp):
        print("  ERROR", e)
        sys.exit(1)

    print(f"  {os.path.basename(dp)}  ({n_dp} 文件, {os.path.getsize(dp)} 字节)")
    print(f"  {os.path.basename(rp)}  ({n_rp} 文件, {os.path.getsize(rp)} 字节)")
    print(f"  resourcepack SHA-1: {sha1(rp)}")


if __name__ == "__main__":
    main()
