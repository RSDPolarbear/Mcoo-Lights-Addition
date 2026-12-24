# 光束灯/激光灯落姿态分派：按尺寸/安装方式走各自的姿态表（旧/小 112 套，大灯 208 套，激光灯 208 套）
# 由 tools/gen_searchlight.py 生成，勿手改
execute if entity @s[tag=airport_laser,tag=airport_search_ceiling] run function airport:search_apply_pose_laser_ceiling
execute if entity @s[tag=airport_laser] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_laser_floor
execute if entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_laser] if entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_small_ceiling
execute if entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_laser] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_small_floor
execute if entity @s[tag=airport_search_size_large] unless entity @s[tag=airport_laser] if entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_large_ceiling
execute if entity @s[tag=airport_search_size_large] unless entity @s[tag=airport_laser] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_large_floor
execute unless entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_size_large] if entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_ceiling
execute unless entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_size_large] unless entity @s[tag=airport_search_ceiling] run function airport:search_apply_pose_floor
