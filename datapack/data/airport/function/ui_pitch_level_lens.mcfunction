# 面板：把灯罩俯仰调到「持平」。执行者 = 灯罩。
execute unless entity @s[tag=airport_pitch_0] unless entity @s[tag=airport_pitch_1] unless entity @s[tag=airport_pitch_2] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_pitch_0
# 当前 上仰(0) → +1 档；持平(1) → 不动；下压(2) → +2 档
execute if entity @s[tag=airport_pitch_0] run function airport:ui_pitch_cycle1
execute if entity @s[tag=airport_pitch_2] run function airport:ui_pitch_cycle2
