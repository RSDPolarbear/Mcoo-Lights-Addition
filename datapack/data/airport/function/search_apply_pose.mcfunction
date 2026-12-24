# 探照灯落姿态分派：按尺寸/安装方式走各自的 112 套姿态表
# 由 tools/gen_searchlight.py 生成，勿手改
execute if entity @s[tag=airport_search_size_small,tag=airport_search_ceiling] run function airport:search_apply_pose_small_ceiling
execute if entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_small_floor
execute if entity @s[tag=airport_search_size_large,tag=airport_search_ceiling] run function airport:search_apply_pose_large_ceiling
execute if entity @s[tag=airport_search_size_large] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_large_floor
execute unless entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_ceiling
execute unless entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_size_large] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_floor
