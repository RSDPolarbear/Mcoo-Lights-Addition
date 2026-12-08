# 机动车信号灯：三色循环（全局同相）
# 由 tick 每 5 tick 调一次；#vs 0..71，1 格 = 5 tick = 0.25s，72 格 = 18s 一周期
#   绿 0..39（40 格 = 10s 常亮）
#   黄 40..51（12 格 = 3s，亮 2 格/灭 2 格 = 0.5s 亮、0.5s 灭，共 3 闪）
#   红 52..71（20 格 = 5s 常亮）
# 亮 = brightness 15，灭 = brightness 2（保留红/黄/绿灯罩颜色，不换方块）
# 注意：data merge entity 只接受单个实体，必须 as @e[...] 再 merge @s
scoreboard players add #vs airport.signal 1
execute if score #vs airport.signal matches 72.. run scoreboard players set #vs airport.signal 0

# 每拍先把三只灯罩全部压暗，再点亮当前相位的灯（避免上一相位残留）
execute as @e[type=minecraft:block_display,tag=airport_sig_lens] run data merge entity @s {brightness:{block:2,sky:2}}

# 绿：0..39 → 10s
execute if score #vs airport.signal matches ..39 as @e[type=minecraft:block_display,tag=airport_sig_green] run data merge entity @s {brightness:{block:15,sky:15}}

# 黄：40..51 → 3s；每 2 格翻转一次（0.5s 半周期）
execute if score #vs airport.signal matches 40..51 run scoreboard players operation #vt airport.signal = #vs airport.signal
execute if score #vs airport.signal matches 40..51 run scoreboard players remove #vt airport.signal 40
execute if score #vs airport.signal matches 40..51 run scoreboard players operation #vt airport.signal %= #c4 airport.signal
execute if score #vs airport.signal matches 40..51 if score #vt airport.signal matches ..1 as @e[type=minecraft:block_display,tag=airport_sig_yellow] run data merge entity @s {brightness:{block:15,sky:15}}

# 红：52..71 → 5s
execute if score #vs airport.signal matches 52.. as @e[type=minecraft:block_display,tag=airport_sig_red] run data merge entity @s {brightness:{block:15,sky:15}}
