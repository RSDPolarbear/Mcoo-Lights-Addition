# 面板：俯仰 → 下压 15°（执行者 = 玩家；取最近的探照灯交互箱）
execute at @e[type=minecraft:interaction,tag=airport_lamp,sort=nearest,limit=1,distance=..4.5] run function airport:ui_pitch_down_at
