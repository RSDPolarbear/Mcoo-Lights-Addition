# 执行位置 = 被点中的交互箱（普通灯在格子中心，信号灯在灯心）
# 信号灯：交互箱带 airport_signal_interact，走精确回收（不碰同格的其它灯）
execute if entity @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2] run function airport:take_signal
# 普通灯：先把交互箱删掉，再对齐到方块角
execute unless entity @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2] run function airport:take_lamp_floor
# 信号灯的交互箱留到这里删（take_signal 里不能先删，否则上面的 unless 会误判）
execute if entity @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2] run kill @e[type=minecraft:interaction,tag=airport_signal_interact,distance=..0.2]
