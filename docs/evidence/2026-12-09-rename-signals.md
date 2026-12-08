# 2026-12-09 两盏信号机改名（26.23.4）

## 需求

用户：把两盏信号机的名字改掉：

- `区间信号机`（21 号）→ **`A型区段信号机`**
- `进站信号机`（22 号）→ **`B型区段信号机`**

## 修改

| 位置 | 改动 |
| :--- | :--- |
| `convert_frame_wall.mcfunction` | 新增 A/B 型新名的两种 NBT 写法（字符串 / `{text:...}`）；旧名四行保留作兼容 |
| `take_lamp_corner.mcfunction` | 回收返还的纸改成 `A型区段信号机` / `B型区段信号机` |
| `README.md` / `REQUIREMENTS.md` / `docs/DEPLOY.md` / `DISPLAY-RENDERING.md` / `NEW-SESSION.md` | 当前说明与自测单改用新名 |
| `block_signal_*` / `entry_signal_*` / `convert_*` / `load` / `tick` 注释 | 改用新名 |

内部标签与函数名（`airport_block_*` / `airport_entry_*` / `airport_light_block_signal` / `airport_light_entry`）**全部不变**，旧灯与旧存档不受影响。

## 兼容

- 新名纸：正常转换；
- 旧名纸（`区间信号机` / `进站信号机`）：转换入口仍接受，避免玩家背包里的旧纸失效；
- 旧灯回收：返还**新名**纸（以后统一用新名）；
- 内部 ID 不变，已在场上的灯继续工作。

## 验证（测试服）

用展示框 + 纸名直接放灯（`function airport:tick` 触发转换）：

```text
新名 A型区段信号机  → 生成 airport_block_house（成功）
新名 B型区段信号机  → 生成 airport_entry_house（成功）
旧名 区间信号机     → 仍能生成 airport_block_house（兼容）
旧名 进站信号机     → 仍能生成 airport_entry_house（兼容）
```

回收纸名检查：`take_lamp_corner` 已改为新名（代码审查 + build 校验通过）。

## 构建

```text
Mcoo-Lights-addition-26.23.4-datapack.zip  (51 文件, 31995 字节)
datapack SHA-1: c6bf4d2aadd97814418eb36b74d33304e97fef65
```
