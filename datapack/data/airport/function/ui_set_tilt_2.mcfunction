# 面板动作：把最近一盏光束灯的俯仰设到第 2 档（大灯 -30° / 其余 -15°）
execute at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_2_lens
