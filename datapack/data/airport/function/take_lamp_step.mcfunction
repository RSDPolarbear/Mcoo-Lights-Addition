# 执行位置 = 被点中的交互箱（普通灯在格子中心，信号灯在灯心）
# 信号灯：交互箱带 airport_signal_interact，走精确回收（不碰同格的其它灯）
execute if entity @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2] run function airport:take_signal

# 探照灯：底座箱 = 开/关，灯头箱 = 转向（普通右键都不回收）
execute if entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..0.2] unless predicate airport:is_sneaking run function airport:search_toggle
execute if entity @e[type=minecraft:interaction,tag=airport_search_aim,distance=..0.2] unless predicate airport:is_sneaking run function airport:search_rotate

# 探照灯：潜行 + 右键 = 回收（先删同灯两个箱子，再交回普通灯路径）
execute if entity @e[type=minecraft:interaction,tag=airport_search_interact,distance=..0.2] if predicate airport:is_sneaking run function airport:search_pickup

# 旧版探照灯（v1 只有一个箱子、没有 power/aim 标签）：普通右键直接回收，避免卡住收不走
execute if entity @e[type=minecraft:interaction,tag=airport_search_interact,distance=..0.2] unless entity @e[type=minecraft:interaction,tag=airport_search_power,distance=..0.2] unless entity @e[type=minecraft:interaction,tag=airport_search_aim,distance=..0.2] run function airport:search_pickup

# 普通灯：先把交互箱删掉，再对齐到方块角（探照灯箱子还在说明是普通右键操作，不回收）
execute unless entity @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2] unless entity @e[type=minecraft:interaction,tag=airport_search_interact,distance=..0.2] run function airport:take_lamp_floor

# 信号灯的交互箱留到这里删（take_signal 里不能先删，否则上面的 unless 会误判）
execute if entity @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2] run kill @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2]
