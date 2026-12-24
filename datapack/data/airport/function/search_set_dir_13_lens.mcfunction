# 复制/粘贴：把水平朝向直接设到 yaw 292.5°（airport_dir_13），俯仰保持不变
# 由 tools/gen_searchlight.py 生成，勿手改
function airport:search_migrate_pitch
tag @s add airport_target_d13
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m90] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p0
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m75] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p1
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m60] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p2
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m45] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p3
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m30] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p4
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m15] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p5
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_0] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p6
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p15] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p7
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p30] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p8
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p45] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p9
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p60] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p10
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p75] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p11
execute if entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p90] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p12
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m45] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p0
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m30] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p1
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_m15] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p2
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_0] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p3
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p15] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p4
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p30] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p5
execute unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_ptilt_p45] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_p6
function airport:search_apply_pose
