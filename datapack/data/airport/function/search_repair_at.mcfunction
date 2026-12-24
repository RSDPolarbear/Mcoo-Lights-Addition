# 执行位置 = 灯罩（方块角）：本灯 1.2 格内没有底座箱就补一个（其它箱子不动）
# 半径取 1.2：地面底座箱 0.707、吊装小灯 1.124 都在内；相邻灯底座箱 ≥1.58 不会误判
# 尺寸变体（26.35.0）：旧 1.0× 无 size 标签，小 0.5×，大 1.3×；底座箱按各自尺寸/吊装高度补
# 由 tools/build.py 校验；手动维护用，不在 tick 里
# 旧 1.0×
execute if entity @s[tag=airport_search_ceiling] unless entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_size_large] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..1.2] run summon minecraft:interaction ~0.5 ~0.75 ~0.5 {width:0.5f,height:0.25f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power","airport_search_ceiling"]}
execute unless entity @s[tag=airport_search_ceiling] unless entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_size_large] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..1.2] run summon minecraft:interaction ~0.5 ~ ~0.5 {width:0.5f,height:0.25f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power"]}
# 小 0.5×
execute if entity @s[tag=airport_search_size_small,tag=airport_search_ceiling] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..1.2] run summon minecraft:interaction ~0.5 ~0.875 ~0.5 {width:0.25f,height:0.125f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power","airport_search_ceiling","airport_search_size_small"]}
execute if entity @s[tag=airport_search_size_small] unless entity @s[tag=airport_search_ceiling] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..1.2] run summon minecraft:interaction ~0.5 ~ ~0.5 {width:0.25f,height:0.125f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power","airport_search_size_small"]}
# 大 1.3×
execute if entity @s[tag=airport_search_size_large,tag=airport_search_ceiling] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..1.2] run summon minecraft:interaction ~0.5 ~0.675 ~0.5 {width:0.65f,height:0.325f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power","airport_search_ceiling","airport_search_size_large"]}
execute if entity @s[tag=airport_search_size_large] unless entity @s[tag=airport_search_ceiling] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..1.2] run summon minecraft:interaction ~0.5 ~ ~0.5 {width:0.65f,height:0.325f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power","airport_search_size_large"]}
