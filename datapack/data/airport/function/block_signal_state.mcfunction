# 区间信号机：单盏状态判定（执行位置 = 外壳的方块角）
# #bs: 0 = 绿（保护区段空闲），1 = 红（保护区段 0..48 格内有矿车）
# 注意：本版本选择器 dx/dy/dz 是「盒子尺寸」（单个 double），不是范围，必须为正；
#       先用 positioned 把执行点挪到盒子最小角，再给盒子。
# 26.22.1 收紧：纵向只取「下 1 格 ~ 上 1 格」（原来下 2 ~ 上 2，会误吃下方轨道的车）。
scoreboard players set #bs airport.block 0

# Facing 2 朝北：来车从北往南 → 保护区段 +Z（灯背面）
execute if entity @s[tag=airport_block_dir_n] positioned ~-1 ~-1 ~ if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #bs airport.block 1
# Facing 3 朝南：保护区段 -Z
execute if entity @s[tag=airport_block_dir_s] positioned ~-1 ~-1 ~-48 if entity @e[type=#airport:trains,dx=2,dy=2,dz=48] run scoreboard players set #bs airport.block 1
# Facing 4 朝西：来车从西往东 → 保护区段 +X
execute if entity @s[tag=airport_block_dir_w] positioned ~ ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #bs airport.block 1
# Facing 5 朝东：保护区段 -X
execute if entity @s[tag=airport_block_dir_e] positioned ~-48 ~-1 ~-1 if entity @e[type=#airport:trains,dx=48,dy=2,dz=2] run scoreboard players set #bs airport.block 1

# 红：红灯 15 / 绿灯 2
execute if score #bs airport.block matches 1 as @e[type=minecraft:block_display,tag=airport_block_red,distance=..0.4] run data merge entity @s {brightness:{block:15,sky:15}}
execute if score #bs airport.block matches 1 as @e[type=minecraft:block_display,tag=airport_block_green,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
# 绿：绿灯 15 / 红灯 2
execute if score #bs airport.block matches 0 as @e[type=minecraft:block_display,tag=airport_block_green,distance=..0.4] run data merge entity @s {brightness:{block:15,sky:15}}
execute if score #bs airport.block matches 0 as @e[type=minecraft:block_display,tag=airport_block_red,distance=..0.4] run data merge entity @s {brightness:{block:2,sky:2}}
