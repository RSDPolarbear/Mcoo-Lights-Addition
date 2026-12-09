# 客户端面板动作分发：执行者 = 玩家，按 airport.ui 的分数执行一次动作并归零
# 分数表（客户端 SearchlightPanelScreen）：1 开关 / 2 转向+ / 3 转向− / 4 上仰 / 5 持平 / 6 下压
execute if score @s airport.ui matches 1 run function airport:ui_toggle
execute if score @s airport.ui matches 2 run function airport:ui_rotate
execute if score @s airport.ui matches 3 run function airport:ui_rotate_rev
execute if score @s airport.ui matches 4 run function airport:ui_pitch_up
execute if score @s airport.ui matches 5 run function airport:ui_pitch_level
execute if score @s airport.ui matches 6 run function airport:ui_pitch_down
scoreboard players set @s airport.ui 0
