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
# 跑道警戒灯交替闪：同一 5 tick 节拍；场上没有警戒灯就直接跳过（标签+limit=1 预过滤）
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_guard_a,limit=1] run function airport:guard_blink
# 障碍灯慢闪：同样 5 tick 节拍，场上没有障碍灯就跳过
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_light_obstruction,tag=airport_lens,limit=1] run function airport:obstruction_blink
# 信号灯共用时钟：每 5 tick 推进 #vs（机动车 + 行人共用，20s 一周期）
execute if score #pt airport.papi matches 5.. run function airport:signal_clock
# 机动车信号灯两轴交替：同样 5 tick 节拍，场上没有信号灯灯罩就跳过
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_sig_lens,limit=1] run function airport:vehicle_signal_cycle
# 人行横道信号灯：同样 5 tick 节拍，场上没有行人灯灯罩就跳过
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_ped_lens,limit=1] run function airport:pedestrian_signal_cycle
# 黄闪警示灯：同样 5 tick 节拍（1s 周期），场上没有黄闪灯就跳过
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_warn_lens,limit=1] run function airport:warning_blink
# A型区段信号机：同样 5 tick 节拍，场上没有 A型区段信号机就跳过（矿车占用自动闭塞）
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_block_house,limit=1] run function airport:block_signal_update
# B型区段信号机：同样 5 tick 节拍（本区段红 / 预告区段黄），场上没有就跳过
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_entry_house,limit=1] run function airport:entry_signal_update
# 道口信号灯：先检测左右有没有车，再按节拍交替闪（场上没有道口灯就跳过）
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_cross_house,limit=1] run function airport:crossing_update
execute if score #pt airport.papi matches 5.. if entity @e[type=minecraft:block_display,tag=airport_cross_lens,limit=1] run function airport:crossing_blink
# 探照灯：每 2 tick 沿灯面方向撒一次光束（场上没有探照灯就跳过）
scoreboard players add #sb airport.papi 1
execute if score #sb airport.papi matches 2.. if entity @e[type=minecraft:block_display,tag=airport_search_head,tag=!airport_search_off,limit=1] run function airport:search_beam
execute if score #sb airport.papi matches 2.. run scoreboard players set #sb airport.papi 0
execute if score #pt airport.papi matches 5.. run scoreboard players set #pt airport.papi 0
