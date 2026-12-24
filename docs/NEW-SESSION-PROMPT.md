# 新会话开场提示（可直接复制）

> 项目现状全部在 [`docs/NEW-SESSION.md`](NEW-SESSION.md) §0–§3 和 `python tools/brief.py` 的输出里；
> 新会话的 AI 会自己读取，**不需要再把版本号、测试服状态、客户端 jar 版本手打一遍**。
> 把下面“通用版”整段贴进新会话，把最后一行换成本次需求即可。

## 通用版（推荐）

```text
先只读 docs/NEW-SESSION.md 的 §0–§3，再运行 python tools/brief.py；不要通读 PLAN/REQUIREMENTS/evidence，按 §3 的表在需要时再读。
现状以 docs/NEW-SESSION.md 和 brief.py 的输出为准，不要沿用旧聊天里的版本号或服务器状态。
本次任务：<在这里写新需求>
```

## 极简版

```text
读 docs/NEW-SESSION.md §0–§3 + 跑 python tools/brief.py；本次任务：<在这里写新需求>
```

## 发布 / 推送用

```text
先只读 docs/NEW-SESSION.md §0–§3，再运行 python tools/brief.py；按 docs/DEPLOY.md 发布当前本地构建，先重新构建并核对版本四处一致，完成后记录 Release 结果。本次任务：<发布说明>
```
