# 每 tick 只检查"里面是纸"的展示框（避免对全服展示框逐个跑函数）
# 朝上（Facing 1）→ 机场灯；墙面四向（2/3/4/5）→ 信号灯；朝下（0）不处理
execute as @e[type=minecraft:item_frame,nbt={Facing:1b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame
execute as @e[type=minecraft:glow_item_frame,nbt={Facing:1b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame
execute as @e[type=minecraft:item_frame,nbt={Facing:2b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:glow_item_frame,nbt={Facing:2b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:item_frame,nbt={Facing:3b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:glow_item_frame,nbt={Facing:3b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:item_frame,nbt={Facing:4b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:glow_item_frame,nbt={Facing:4b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:item_frame,nbt={Facing:5b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall
execute as @e[type=minecraft:glow_item_frame,nbt={Facing:5b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame_wall


# PAPI 每 5 tick 更新一次
scoreboard players add #pt airport.papi 1
execute if score #pt airport.papi matches 5.. run function airport:papi_tick
execute if score #pt airport.papi matches 5.. run scoreboard players set #pt airport.papi 0
