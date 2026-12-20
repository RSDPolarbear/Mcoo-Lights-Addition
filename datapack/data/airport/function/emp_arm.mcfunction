# @s = 命名 EMP 的雪球，执行位置 = 雪球。给它挂一个隐藏 marker 作为乘客；
# 雪球飞行时 marker 跟着走，雪球碎掉后 marker 留在落点，由 emp_tick 触发 emp_clean。
summon minecraft:marker ~ ~ ~ {Tags:["airport_clean_marker"]}
ride @e[type=minecraft:marker,tag=airport_clean_marker,sort=nearest,limit=1,distance=..0.8] mount @s
