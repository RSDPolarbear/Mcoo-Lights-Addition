# 执行位置 = 被点中的交互箱（格子中心）
# 先删掉这个交互箱（同一格内唯一，距离 1 格以上的其它交互箱不会被波及）
kill @e[type=minecraft:interaction,tag=airport_lamp,distance=..0.2]

# 对齐到方块角，就是这盏灯灯体所在的位置
execute align xyz run function airport:take_lamp_corner
