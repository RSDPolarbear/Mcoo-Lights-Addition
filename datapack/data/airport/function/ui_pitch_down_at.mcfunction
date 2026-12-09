# 面板：俯仰到「下压 15°」。执行位置 = 交互箱，先找灯罩再按当前档位补拍
execute as @e[type=minecraft:block_display,tag=airport_search_head,sort=nearest,limit=1,distance=..1.2] at @s run function airport:ui_pitch_down_lens
