# 天花板展示框（Facing 0）：只支持探照灯（25 号）吊装；其它纸一律保持原样（不吞纸、不删框）
# 吊装几何由 tools/gen_searchlight.py 生成（convert_search_ceiling → convert_now 的吊装区域）
execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":"探照灯"}}} run function airport:convert_search_ceiling
execute if entity @s run execute if data entity @s {Item:{id:"minecraft:paper",components:{"minecraft:custom_name":{text:"探照灯"}}}} run function airport:convert_search_ceiling
