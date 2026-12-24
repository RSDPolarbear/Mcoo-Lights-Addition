# 天花板展示框（Facing 0）：只支持 25 号光束灯家族（光束灯 / 小光束灯 / 大光束灯）与 26 号激光灯吊装；其它纸一律保持原样（不吞纸、不删框）
# 吊装几何由 tools/gen_searchlight.py 生成（convert_search_ceiling → convert_now 的吊装区域）
execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":"光束灯"}}} run function airport:convert_search_ceiling
execute if entity @s run execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":{text:"光束灯"}}}} run function airport:convert_search_ceiling
execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":"小光束灯"}}} run function airport:convert_search_small_ceiling
execute if entity @s run execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":{text:"小光束灯"}}}} run function airport:convert_search_small_ceiling
execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":"大光束灯"}}} run function airport:convert_search_large_ceiling
execute if entity @s run execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":{text:"大光束灯"}}}} run function airport:convert_search_large_ceiling
execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":"激光灯"}}} run function airport:convert_search_laser_ceiling
execute if entity @s run execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":{text:"激光灯"}}}} run function airport:convert_search_laser_ceiling
