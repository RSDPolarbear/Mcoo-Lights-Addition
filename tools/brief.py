#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一条命令打印项目当前状态（新会话交接用，尽量替代通读文档）。

用法：
    python tools/brief.py

输出：版本、git 分支/干净度/领先提交数、灯数、dist/SHA、测试服同步状态、最近提交、下一步提示。
只读，不修改任何文件。
"""

import hashlib
import os
import re
import shutil
import socket
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIREMENTS = os.path.join(ROOT, "REQUIREMENTS.md")
DEPLOY = os.path.join(ROOT, "docs", "DEPLOY.md")
DIST = os.path.join(ROOT, "dist")
SERVER = r"E:\Minecraft\PCL\airport-test-server"
SERVER_PACK = os.path.join(SERVER, "world-clean", "datapacks", "Mcoo-Lights-addition")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def find_git():
    for name in ("git", "git.exe"):
        found = shutil.which(name)
        if found:
            return found
    for cand in (r"C:\Program Files\Git\cmd\git.exe", r"C:\Program Files\Git\bin\git.exe"):
        if os.path.exists(cand):
            return cand
    return None


def git(*args):
    exe = find_git()
    if not exe:
        return None
    try:
        out = subprocess.run([exe] + list(args), cwd=ROOT, capture_output=True,
                             text=True, encoding="utf-8", errors="replace")
        return out.stdout.strip() if out.returncode == 0 else None
    except Exception:  # noqa: BLE001
        return None


def tree_hash(path):
    h = hashlib.sha256()
    files = []
    for base, _, names in os.walk(path):
        for name in sorted(names):
            full = os.path.join(base, name)
            rel = os.path.relpath(full, path).replace(os.sep, "/")
            files.append(rel)
            h.update(rel.encode())
            with open(full, "rb") as f:
                h.update(f.read())
    return h.hexdigest(), len(files)


def lamp_count():
    text = read(REQUIREMENTS)
    block = text.split("### 3.1", 1)[-1].split("###", 1)[0]
    return len(re.findall(r"^\| \d+ \|", block, re.M))


def main():
    version = read(os.path.join(ROOT, "VERSION")).strip()
    print(f"版本: {version}")

    branch = git("branch", "--show-current") or "?"
    status = git("status", "--porcelain")
    ahead = git("rev-list", "--count", "origin/main..HEAD")
    last = git("log", "-1", "--oneline")
    dirty = "干净" if status == "" else f"{len(status.splitlines())} 个未提交改动"
    print(f"git: {branch} / {dirty} / 领先 origin/main {ahead or '?'} 个提交")
    if last:
        print(f"最新提交: {last}")
    print(f"灯具: {lamp_count()} 种")

    rp = os.path.join(DIST, f"Mcoo-Lights-addition-{version}-resourcepack.zip")
    dp = os.path.join(DIST, f"Mcoo-Lights-addition-{version}-datapack.zip")
    if os.path.exists(dp):
        sha1 = hashlib.sha1(open(dp, "rb").read()).hexdigest()
        print(f"dist: 数据包已出；SHA-1 {sha1}")
        m = re.search(r"datapack-sha1=([0-9a-f]{40})", read(DEPLOY))
        if m:
            print(f"DEPLOY 数据包 SHA-1: {'一致' if m.group(1) == sha1 else '不一致！'}")
    else:
        print(f"dist: 缺 {version} 的数据包 zip（先 python tools/build.py）")
    print("资源包: 已冻结（26.22.0 起停止更新）" + ("；当前版本另有历史资源包 zip" if os.path.exists(rp) else ""))

    client_version = read(os.path.join(ROOT, "client", "VERSION")).strip() \
        if os.path.isfile(os.path.join(ROOT, "client", "VERSION")) else version
    client_jar = os.path.join(ROOT, "client", "build", "libs",
                              f"mcoo-lights-client-{client_version}+mc26.2.jar")
    if os.path.exists(client_jar):
        print(f"客户端模组: 已构建 {os.path.basename(client_jar)}")
    elif os.path.isdir(os.path.join(ROOT, "client")):
        print("客户端模组: 当前版本未构建（gradle -p client build，见 client/AGENTS.md）")

    if os.path.isdir(SERVER_PACK):
        repo_hash, repo_n = tree_hash(os.path.join(ROOT, "datapack"))
        srv_hash, srv_n = tree_hash(SERVER_PACK)
        same = "一致" if repo_hash == srv_hash else "不一致（先 sync_pack.py）"
        print(f"测试服数据包: {srv_n} 文件，与仓库 {repo_n} 文件 {same}")
    else:
        print("测试服数据包: 未找到（服务器目录不存在或未安装）")

    try:
        with socket.create_connection(("127.0.0.1", 25566), timeout=0.5):
            print("测试服: 25566 在线")
    except OSError:
        print("测试服: 25566 未监听（可能需要启动）")

    tag = git("tag", "--list", f"v{version}")
    if tag:
        print(f"下一步（{version}）：已打 tag `{tag}`；任务清单见 NEW-SESSION §2"
              "（当前可选：trigger 日志去抖 / 数据包 search_toggle_at 既有问题确认；"
              "客户端侧待验证项见 §1 未做）")
    else:
        print(f"下一步（{version}）：已构建、尚未打 tag/发布（发布需用户明确指示，见 DEPLOY §1 与 §6 #45）；"
              "任务清单见 NEW-SESSION §2（当前可选：trigger 日志去抖 / "
              "数据包 search_toggle_at 既有问题确认）")
    print("详细交接: docs/NEW-SESSION.md §0–§3；状态历史: PLAN.md §5/§6")


if __name__ == "__main__":
    sys.exit(main())
