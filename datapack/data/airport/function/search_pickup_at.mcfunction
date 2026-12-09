# 探照灯回收：执行位置 = 灯罩（方块角），按固定偏移删本灯的交互箱
# 新灯只有底座箱（0.5,0,0.5）；26.26.0 及更早的老灯另有灯头箱（0.5,0.25,0.5）和后盖俯仰箱（姿态相关）
# 由 tools/gen_searchlight.py 生成，勿手改
execute positioned ~0.5 ~ ~0.5 run kill @e[type=minecraft:interaction,tag=airport_search_power,distance=..0.05]
execute positioned ~0.5 ~0.25 ~0.5 run kill @e[type=minecraft:interaction,tag=airport_search_aim,distance=..0.05]
kill @e[type=minecraft:interaction,tag=airport_search_pitch,distance=..1.1]
