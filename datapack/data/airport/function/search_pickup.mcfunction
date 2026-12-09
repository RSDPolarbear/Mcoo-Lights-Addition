# 执行位置 = 被点的探照灯箱子（潜行回收）。两个箱子 y 相差 0.25，按精确位置删，不误伤邻灯
kill @e[type=minecraft:interaction,tag=airport_search_interact,distance=..0.05]
execute positioned ~ ~0.2499 ~ run kill @e[type=minecraft:interaction,tag=airport_search_interact,distance=..0.05]
execute positioned ~ ~-0.2499 ~ run kill @e[type=minecraft:interaction,tag=airport_search_interact,distance=..0.05]
