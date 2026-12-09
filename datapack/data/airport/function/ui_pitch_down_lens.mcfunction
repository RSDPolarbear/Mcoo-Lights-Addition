# 面板：把灯罩俯仰调到「下压 15°」。执行者 = 灯罩。
execute unless entity @s[tag=airport_pitch_0] unless entity @s[tag=airport_pitch_1] unless entity @s[tag=airport_pitch_2] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_pitch_0
# 当前 上仰(0) → +2 档；持平(1) → +1 档；下压(2) → 不动
execute if entity @s[tag=airport_pitch_0] run function airport:ui_pitch_cycle2
execute if entity @s[tag=airport_pitch_1] run function airport:ui_pitch_cycle1
