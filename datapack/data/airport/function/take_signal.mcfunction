# 执行位置 = 信号灯的交互箱（格子中心，距离方块角约 0.75）
# 来源框类型记在交互箱上（一盏灯只有一个交互箱）：先判 glow，再兜底 plain
# 灯体在方块角，所以每条先 align 再按 0.1 格精确删除
# 26.13.0 起整灯正好 1.0 格宽、不再伸出本格；仍保留 0.1 格精确半径（同格两面墙各一盏时只能整组删）
# 纸只在灯体存在时才给（防止残留交互箱刷物品）
execute align xyz if entity @e[tag=airport_signal_v1,distance=..0.1] unless entity @e[type=minecraft:interaction,tag=airport_signal_interact,tag=airport_src_glow,distance=..1] run give @s minecraft:item_frame 1
execute align xyz if entity @e[tag=airport_signal_v1,distance=..0.1] if entity @e[type=minecraft:interaction,tag=airport_signal_interact,tag=airport_src_glow,distance=..1] run give @s minecraft:glow_item_frame 1
execute align xyz if entity @e[tag=airport_signal_v1,distance=..0.1] run give @s minecraft:paper[minecraft:custom_name="机动车信号灯"] 1
execute align xyz run kill @e[type=minecraft:block_display,tag=airport_signal_v1,distance=..0.1]
execute align xyz run kill @e[type=minecraft:item_display,tag=airport_signal_v1,distance=..0.1]
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 0.6 1.4
