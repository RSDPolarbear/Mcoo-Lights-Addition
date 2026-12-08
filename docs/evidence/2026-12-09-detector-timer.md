# 2026-12-09 探测铁轨离轨计时（26.23.1）

## 需求

用户：探测铁轨只是触发器，车开过不能马上变绿。信号机要按“矿车跑完 3 区块所需时间”保持红灯；
计时从**矿车离开探测铁轨**开始；计时结束前又有车压上 → 重置时钟重新计时。

## 时间计算

- 全动力铁轨上矿车最高速度 **8 格/秒 = 0.4 格/tick**；
- 3 区块 = **48 格** → 48 ÷ 8 = **6.0 秒 = 120 tick**；
- 加上加速、进出探测铁轨的余量，取 **130 tick（6.5 秒）**。

## 实现

- 倒计时记在**灯的外壳实体**的 `airport.block` 分数上（每个外壳实体自带分数，天然一灯一计时器）；
- 每 5 tick（`block_signal_update` 调 `block_signal_state` 时）：
  - 压轨 `powered=true` → `scoreboard players set @s airport.block 130`（重置），红；
  - 离轨 → 每拍 `remove 5`；`1..` 期间保持红；归零 → 绿；
  - 期间再压轨 → 再次 set 130。
- 进站信号机同一套逻辑；探测模式下仍只有红/绿（无预告黄）。
- **没有新增 objective**：复用已有的 `airport.block`。原因见下。

## 踩坑：`/reload` 不会重跑 `#minecraft:load`

测试时新增 `airport.timer` objective 放在 `load.mcfunction` 里，`/reload` 后 objective 不存在 →
倒计时分数写不进去、离轨立刻变绿。实测删掉 objective 再 `/reload` 也不会重建。
解决：**复用已有 objective**（本版用 `airport.block`），不再依赖 load 创建新 objective。
以后新增 objective 必须服务器重启或手动 `function airport:load`。

## 验证（测试服，setblock 强制 powered）

```text
初始（铁轨无车）        (2,15)    PASS
压轨                    (15,2)    PASS   timer=130
离轨第 1 拍（仍红）      (15,2)    PASS   timer=125
离轨 24 拍（仍红）       (15,2)    PASS   timer=10
计时归零（变绿）         (2,15)    PASS   timer=0
复位前 timer=105；再压轨 → (15,2) PASS   timer=130
无铁轨回退扫描           (15,2)    PASS
总计: 全部 PASS
```

真实“矿车压过探测铁轨 → 红 → 离轨 6.5s 后绿”的端到端测试需要玩家在线（空服暂停 tick）。

## 构建

```text
Mcoo-Lights-addition-26.23.1-datapack.zip  (51 文件, 31892 字节)
datapack SHA-1: 5f452ee090387b96055d57166799c7d8e6b89582
```
