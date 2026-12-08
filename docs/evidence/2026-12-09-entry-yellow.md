# 2026-12-09 进站机倒计时两段：红 3s → 黄 3s → 绿（26.23.3）

## 需求

用户：进站信号机在探测模式下，倒计时到**第 3 秒时先回黄**，最后回绿。
即 6 秒倒计时分两段：前 3 秒红、后 3 秒黄、归零绿。

## 修改

`entry_signal_state.mcfunction` 探测模式分支：

```mcfunction
execute if score #rs airport.block matches 2 run scoreboard players set #es airport.block 1
execute if score #rs airport.block matches 1 if score @s airport.block matches 61.. run scoreboard players set #es airport.block 1
execute if score #rs airport.block matches 1 if score @s airport.block matches 1..60 run scoreboard players set #es airport.block 2
```

- timer 61..120（前 3 秒）→ 红；
- timer 1..60（后 3 秒，含正好 60 = 3s 整）→ 黄；
- timer 0 → 绿；
- 倒计时期间再压轨 → 重置 120，回到红。
- 区间信号机（21）不变，仍红到归零。

## 验证（测试服，setblock 强制 powered）

```text
初始（铁轨无车）        (2,2,15) PASS
压轨                    (15,2,2) PASS  timer=120
离轨 1 拍（红）          (15,2,2) PASS  timer=115
计时 65（红）            (15,2,2) PASS  timer=65
计时 60（黄）            (2,15,2) PASS  timer=60
计时 5（黄）             (2,15,2) PASS  timer=5
归零（绿）               (2,2,15) PASS  timer=0
黄灯阶段再压轨           (15,2,2) PASS  timer=120
总计: 全部 PASS
```

区间信号机回归：120→115→5→0，红到归零，PASS。

## 构建

```text
Mcoo-Lights-addition-26.23.3-datapack.zip  (51 文件, 31885 字节)
datapack SHA-1: 5c67448b276bbfb7ab551578effc6b8ce0aa40d0
```
