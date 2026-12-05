# 每 tick 只检查"朝上 + 里面是纸"的展示框（避免对全服展示框逐个跑函数）
execute as @e[type=minecraft:item_frame,nbt={Facing:1b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame
execute as @e[type=minecraft:glow_item_frame,nbt={Facing:1b,Item:{id:"minecraft:paper"}}] at @s run function airport:convert_frame
