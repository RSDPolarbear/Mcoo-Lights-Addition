# 探照灯俯仰标签迁移：旧 airport_pitch_0/1/2（上仰15 / 持平 / 下压15）→ 新 airport_tilt_3/2/1
# 0..4 = 下压30 / 下压15 / 持平 / 上仰15 / 上仰30；执行者 = 灯罩（@s）
# 由 tools/gen_searchlight.py 生成，勿手改
execute if entity @s[tag=airport_pitch_0] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_tilt_3
execute if entity @s[tag=airport_pitch_1] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_tilt_2
execute if entity @s[tag=airport_pitch_2] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_tilt_1
execute unless entity @s[tag=airport_tilt_0] unless entity @s[tag=airport_tilt_1] unless entity @s[tag=airport_tilt_2] unless entity @s[tag=airport_tilt_3] unless entity @s[tag=airport_tilt_4] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_tilt_3
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_pitch_0
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_pitch_1
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_pitch_2
