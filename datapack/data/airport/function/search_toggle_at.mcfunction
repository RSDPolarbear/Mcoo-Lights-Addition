# 执行位置 = 灯罩。off 标签存在 = 关；切换后同步灯罩亮度（开 15 / 关 2）
# 红石灯亮时禁止手动开关（红石优先）；红石灯灭时允许手动
execute if entity @s[tag=airport_search_ceiling] if block ~ ~1 ~ minecraft:redstone_lamp[lit=true] run return 0
execute unless entity @s[tag=airport_search_ceiling] if block ~ ~-1 ~ minecraft:redstone_lamp[lit=true] run return 0
execute if entity @s[tag=airport_search_off] run tag @s add airport_search_tmp
execute if entity @s[tag=airport_search_off] run tag @s remove airport_search_off
execute unless entity @s[tag=airport_search_tmp] run tag @s add airport_search_off
tag @s remove airport_search_tmp
execute if entity @s[tag=airport_search_off] run data merge entity @s {brightness:{block:2,sky:2}}
execute unless entity @s[tag=airport_search_off] run data merge entity @s {brightness:{block:15,sky:15}}
