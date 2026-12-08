# 进站信号机：单盏状态判定（执行位置 = 外壳的方块角）
# #es: 0 = 绿（本区段 + 预告区段都空），1 = 红（本区段有车），2 = 黄（本区段空、预告区段有车）
# 注意：选择器 dx/dy/dz 是「盒子尺寸」（单个 double），不是范围，必须为正。
# 26.22.1 收紧：纵向只取「下 1 格 ~ 上 1 格」（原来下 2 ~ 上 2，会误吃下方轨道的车）。
scoreboard players set #es airport.block 0

# --- 本区段 0..48 有车 → 红 ---
# Facing 2 朝北：来车从北往南 → 本区段 +Z
execute if entity @s[tag=airport_entry_dir_n] positioned ~-1 ~-1 ~ if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 1
# Facing 3 朝南：本区段 -Z
execute if entity @s[tag=airport_entry_dir_s] positioned ~-1 ~-1 ~-48 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 1
# Facing 4 朝西：本区段 +X
execute if entity @s[tag=airport_entry_dir_w] positioned ~ ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 1
# Facing 5 朝东：本区段 -X
execute if entity @s[tag=airport_entry_dir_e] positioned ~-48 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 1

# --- 本区段空、预告区段 48..96 有车 → 黄 ---
execute if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_n] positioned ~-1 ~-1 ~48 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 2
execute if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_s] positioned ~-1 ~-1 ~-96 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #es airport.block 2
execute if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_w] positioned ~48 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 2
execute if score #es airport.block matches 0 if entity @s[tag=airport_entry_dir_e] positioned ~-96 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #es airport.block 2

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
