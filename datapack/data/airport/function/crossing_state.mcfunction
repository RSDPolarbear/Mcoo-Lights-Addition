# 道口信号灯：单盏检测（执行位置 = 外壳的方块角）
# #cx: 0 = 待机（左右无车），1 = 有车
# 只看"左右"（沿灯板长边）：±48 格；前后 ±4、上下 ±2（覆盖轨道与道口路面）
# 不用探测铁轨，纯距离检测（D37）；检测对象是 #airport:trains（原版各种矿车）
# 注意：dx/dy/dz 是盒子尺寸（单个 double），不是区间
scoreboard players set #cx airport.warn 0

# 灯板长边沿 X（Facing 2/3，墙在南北两侧）：左右 ±48
execute if entity @s[tag=airport_cross_axis_x] positioned ~-48 ~-2 ~-4 if entity @e[type=#airport:trains,dx=96,dy=4,dz=8] run scoreboard players set #cx airport.warn 1
# 灯板长边沿 Z（Facing 4/5，墙在东西两侧）：左右 ±48
execute if entity @s[tag=airport_cross_axis_z] positioned ~-4 ~-2 ~-48 if entity @e[type=#airport:trains,dx=8,dy=4,dz=96] run scoreboard players set #cx airport.warn 1

# 结果同步到外壳与两枚灯罩（crossing_blink 只读灯罩上的这个分数）
scoreboard players operation @s airport.warn = #cx airport.warn
execute as @e[type=minecraft:block_display,tag=airport_cross_lens,distance=..0.4] run scoreboard players operation @s airport.warn = #cx airport.warn

# 警铃：有车时每秒响一次（#cb 归 0 的那一拍），半径 16
# 先用 if entity @a 挡一下：空服/附近没人时 playsound 会报 "No player was found"
execute if entity @a[distance=..16] if score #cx airport.warn matches 1 if score #cb airport.warn matches 0 run playsound minecraft:block.bell.use block @a[distance=..16] ~ ~ ~ 1.0 0.8
