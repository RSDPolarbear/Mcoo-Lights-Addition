# 执行位置 = 灯罩（方块角）：本灯 0.6 格内没有底座箱就补一个（其它箱子不动）
# 由 tools/build.py 校验；手动维护用，不在 tick 里
execute unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..0.6] run summon minecraft:interaction ~0.5 ~ ~0.5 {width:0.5f,height:0.25f,response:1b,Tags:["airport_lamp","airport_search_interact","airport_search_power"]}
