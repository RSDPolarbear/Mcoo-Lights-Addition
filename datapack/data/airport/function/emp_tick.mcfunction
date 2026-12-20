# EMP 清理雪球（D67）：每 tick 维护雪球的落点 marker。
# 只认 Item 自定义名为 EMP、且主人（on origin）带 airport_cleaner 标签的雪球；
# 雪球撞碎后 marker 留在落点，下一 tick 附近没有雪球就清场（半径 32，见 emp_clean）。
# 由 tools/build.py 校验函数引用；不依赖客户端模组。
execute as @e[type=minecraft:snowball,nbt={Item:{components:{"minecraft:custom_name":"EMP"}}}] at @s unless entity @e[type=minecraft:marker,tag=airport_clean_marker,distance=..0.8] if function airport:emp_is_admin run function airport:emp_arm
execute as @e[type=minecraft:snowball,nbt={Item:{components:{"minecraft:custom_name":{text:"EMP"}}}}] at @s unless entity @e[type=minecraft:marker,tag=airport_clean_marker,distance=..0.8] if function airport:emp_is_admin run function airport:emp_arm
execute as @e[type=minecraft:marker,tag=airport_clean_marker] at @s unless entity @e[type=minecraft:snowball,distance=..0.8] run function airport:emp_clean
