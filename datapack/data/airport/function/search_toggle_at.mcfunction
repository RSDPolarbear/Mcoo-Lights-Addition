# 执行位置 = 灯罩。off 标签存在 = 关；切换 = 调绝对电源函数（红石灯亮时由它们拒绝手动改）
# 26.46.1：先用临时 tag 锁存“切换前是否关灯”，避免开灯移除 off 后第二条条件再次匹配、又立刻关回去。
tag @s remove airport_search_toggle_was_off
execute if entity @s[tag=airport_search_off] run tag @s add airport_search_toggle_was_off
execute if entity @s[tag=airport_search_toggle_was_off] run function airport:search_power_on_at
execute unless entity @s[tag=airport_search_toggle_was_off] run function airport:search_power_off_at
tag @s remove airport_search_toggle_was_off
