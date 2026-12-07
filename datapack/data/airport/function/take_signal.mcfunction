# 执行位置 = 信号灯的交互箱（灯心）
# item_display 的实体落在方块角，所以每条命令先 align 再按 0.1 格精确回收
# （灯宽 1.1 格会伸出本格，绝对不能用大半径，否则会误删相邻信号灯）
execute align xyz if entity @e[type=minecraft:item_display,tag=airport_signal_v1,tag=airport_src_glow,distance=..0.1] run give @s minecraft:glow_item_frame 1
execute align xyz if entity @e[type=minecraft:item_display,tag=airport_signal_v1,tag=airport_src_plain,distance=..0.1] run give @s minecraft:item_frame 1
execute align xyz if entity @e[type=minecraft:item_display,tag=airport_signal_v1,distance=..0.1] run give @s minecraft:paper[minecraft:custom_name="公路-机动车灯红"] 1
execute align xyz run kill @e[type=minecraft:item_display,tag=airport_signal_v1,distance=..0.1]
playsound minecraft:block.iron_door.close master @s ~ ~ ~ 0.6 1.4
