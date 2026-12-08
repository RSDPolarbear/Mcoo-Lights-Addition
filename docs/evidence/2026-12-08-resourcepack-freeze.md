# 2026-12-08 资源包冻结（26.22.0，D32）

## 决策

用户确认：**资源包从现在开始停止更新，只需要数据包。**

- 当前 22 种灯全部用原版方块，数据包单独即可完整显示；
- 资源包（26.1–26.5 时期的自定义贴图/旧模型 + `light`/`barrier` 等 blockstates 覆盖）只服务旧存档里 26.8.0 之前摆下的旧灯；
- 继续随版本发资源包没有收益，还多一个和别的资源包抢方块状态的风险。

## 变更

| 文件 | 改动 |
| :--- | :--- |
| `tools/build.py` | 只构建数据包 zip；打印数据包 SHA-1；不再构建资源包 |
| `tools/brief.py` | 检查数据包 zip + `DEPLOY.md` 的 `datapack-sha1`；显示“资源包已冻结” |
| `docs/DEPLOY.md` | 资源包章节改为“已冻结，仅旧存档兼容”；新增数据包 SHA-1 校验 |
| `README.md` | 安装说明改为“只需要数据包”；资源包仅在旧存档兼容时用 26.22.0 那份 |
| `AGENTS.md` | 铁律二改为“资源包已冻结，发布只发数据包”；铁律九只校验数据包 SHA-1 |
| `REQUIREMENTS.md` | D9 发布形态更新；新增 **D32 资源包冻结** |
| `PLAN.md` / `NEW-SESSION.md` | 记录冻结状态与只发数据包的发布形态 |

## 冻结边界

| 项 | 值 |
| :--- | :--- |
| 最后一版资源包 | `Mcoo-Lights-addition-26.22.0-resourcepack.zip` |
| 资源包 SHA-1 | `e01aade576e2a575212031d5c9f9bebfbe6fbdd9`（49 文件 / 43,360 字节） |
| `pack_format` | 88（不再更新） |
| 数据包 | 继续按 `VERSION` 更新，26.22.0 数据包 SHA-1 `c512dc4fb4c14b9ff91dd8089b755d578b05af4e`（51 文件 / 31,226 字节） |

旧存档处理：继续用 26.22.0 资源包，或把旧灯**回收重放**成新版灯（纸名不变），之后完全不需要资源包。

## 验证

```text
python tools\build.py
Mcoo-Lights-addition v26.22.0
  校验通过：JSON / pack.mcmeta / 函数引用 / 回收标签 / data merge 目标
  Mcoo-Lights-addition-26.22.0-datapack.zip  (51 文件, 31226 字节)
  datapack SHA-1: c512dc4fb4c14b9ff91dd8089b755d578b05af4e
  资源包已冻结（26.22.0 起停止更新，不再随版本打包）
```

`python tools/brief.py` 输出 `dist: 数据包已出；SHA-1 … / DEPLOY 数据包 SHA-1: 一致 / 资源包: 已冻结`。
