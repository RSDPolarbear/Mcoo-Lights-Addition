# 进站信号机：单盏状态判定（执行位置 = 外壳的方块角）
# #es: 0 = 绿，1 = 红，2 = 黄
# 优先级：
#   1) 紧贴的探测铁轨（灯周围一格内，含斜下）：有车（powered=true）→ 红；没车 → 绿；
#   2) 附近没有探测铁轨 → 回退矿车扫描（本区段 0..48 红 / 预告段 48..96 黄）。
# 探测铁轨是“点占用”：车压在铁轨上才红，车离开就绿；探测模式下没有预告黄。
scoreboard players set #es airport.block 0
scoreboard players set #rs airport.block 0

# --- 1) 紧贴的探测铁轨：先看有没有车（powered=true） ---
execute if block ~ ~-1 ~ minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~ ~-2 ~ minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~1 ~ ~ minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~-1 ~ ~ minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~ ~ ~1 minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~ ~ ~-1 minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~1 ~-1 ~ minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~-1 ~-1 ~ minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~ ~-1 ~1 minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2
execute if block ~ ~-1 ~-1 minecraft:detector_rail[powered=true] run scoreboard players set #rs airport.block 2

# --- 1b) 探测铁轨存在但没车 → 绿（跳过实体扫描） ---
execute if score #rs airport.block matches 0 if block ~ ~-1 ~ minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~ ~-2 ~ minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~1 ~ ~ minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~-1 ~ ~ minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~ ~ ~1 minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~ ~ ~-1 minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~1 ~-1 ~ minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~-1 ~-1 ~ minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~ ~-1 ~1 minecraft:detector_rail run scoreboard players set #rs airport.block 1
execute if score #rs airport.block matches 0 if block ~ ~-1 ~-1 minecraft:detector_rail run scoreboard players set #rs airport.block 1

# --- 2) 没有探测铁轨才回退：本区段 0..48 有车 → 红 ---
execute if score #rs airport.block matches 0 if entity @s[tag=airport_entry_dir_n] positioned ~-1 ~-1 ~ if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 1
execute if score #rs airport.block matches 0 if entity @s[tag=airport_entry_dir_s] positioned ~-1 ~-1 ~-48 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 1
execute if score #rs airport.block matches 0 if entity @s[tag=airport_entry_dir_w] positioned ~ ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 1
execute if score #rs airport.block matches 0 if entity @s[tag=airport_entry_dir_e] positioned ~-48 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 1

# --- 2b) 本区段空、预告区段 48..96 有车 → 黄 ---
execute if score #rs airport.block matches 0 if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_n] positioned ~-1 ~-1 ~48 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 2
execute if score #rs airport.block matches 0 if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_s] positioned ~-1 ~-1 ~-96 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 2
execute if score #rs airport.block matches 0 if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_w] positioned ~48 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 2
execute if score #rs airport.block matches 0 if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_e] positioned ~-96 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 2

# --- 3) 探测铁轨有车 → 红（优先于回退结果） ---
execute if score #rs airport.block matches 2 run scoreboard players set #es airport.block 1

# 红：红灯 15，黄/绿 2
execute if score #es airport.block matches 1 as @e[type=minecraft:block_display,tag=airport_entry_red,distance=..0.4] run data merge entity @s {brightness:{block:15,sky:15}}
execute if score #es airport.block matches 1 as @e[type=minecraft:block_display,tag=airport_entry_yellow,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
execute if score #es airport.block matches 1 as @e[type=minecraft:block_display,tag=airport_entry_green,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
# 黄：黄灯 15，红/绿 2
execute if score #es airport.block matches 2 as @e[type=minecraft:block_display,tag=airport_entry_yellow,distance=..0.4] run data merge entity @s {brightness:{block:15,sky:15}}
execute if score #es airport.block matches 2 as @e[type=minecraft:block_display,tag=airport_entry_red,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
execute if score #es airport.block matches 2 as @e[type=minecraft:block_display,tag=airport_entry_green,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
# 绿：绿灯 15，红/黄 2
execute if score #es airport.block matches 0 as @e[type=minecraft:block_display,tag=airport_entry_green,distance=..0.4] run data merge entity @s {brightness:{block:15,sky:15}}
execute if score #es airport.block matches 0 as @e[type=minecraft:block_display,tag=airport_entry_red,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
execute if score #es airport.block matches 0 as @e[type=minecraft:block_display,tag=airport_entry_yellow,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
