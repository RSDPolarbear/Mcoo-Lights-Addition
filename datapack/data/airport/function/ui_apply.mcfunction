# 客户端面板动作分发：执行者 = 玩家，按 airport.ui 的分数执行一次动作并归零
# 分数表（客户端 SearchlightPanelScreen）：1 开关 / 2 转向+ / 3 转向− /
#   10..16 旧 7 档俯仰（旧 1.0×/小灯 = -45/-30/-15/0/+15/+30/+45°；
#     大灯仍保留旧角度 -90/-60/-30/0/+30/+60/+90°，兼容旧客户端）
#   17..29 大光束灯新 13 档俯仰 = -90/-75/-60/-45/-30/-15/0/+15/+30/+45/+60/+75/+90°
# 复制/粘贴的绝对朝向、绝对电源走独立 trigger（airport.dir / airport.power，见 D65），不在这里。
execute if score @s airport.ui matches 1 run function airport:ui_toggle
execute if score @s airport.ui matches 2 run function airport:ui_rotate
execute if score @s airport.ui matches 3 run function airport:ui_rotate_rev
execute if score @s airport.ui matches 10 run function airport:ui_set_tilt_0
execute if score @s airport.ui matches 11 run function airport:ui_set_tilt_1
execute if score @s airport.ui matches 12 run function airport:ui_set_tilt_2
execute if score @s airport.ui matches 13 run function airport:ui_set_tilt_3
execute if score @s airport.ui matches 14 run function airport:ui_set_tilt_4
execute if score @s airport.ui matches 15 run function airport:ui_set_tilt_5
execute if score @s airport.ui matches 16 run function airport:ui_set_tilt_6
execute if score @s airport.ui matches 17 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_0_lens
execute if score @s airport.ui matches 18 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_1_lens
execute if score @s airport.ui matches 19 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_2_lens
execute if score @s airport.ui matches 20 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_3_lens
execute if score @s airport.ui matches 21 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_4_lens
execute if score @s airport.ui matches 22 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_5_lens
execute if score @s airport.ui matches 23 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_6_lens
execute if score @s airport.ui matches 24 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_7_lens
execute if score @s airport.ui matches 25 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_8_lens
execute if score @s airport.ui matches 26 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_9_lens
execute if score @s airport.ui matches 27 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_10_lens
execute if score @s airport.ui matches 28 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_11_lens
execute if score @s airport.ui matches 29 at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:search_set_tilt_large_12_lens
scoreboard players set @s airport.ui 0
