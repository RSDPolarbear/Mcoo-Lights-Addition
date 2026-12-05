# 来源展示框类型（普通 / 发光），回收时原样返还
execute if entity @s[type=minecraft:glow_item_frame] run tag @s add airport_src_glow
execute unless entity @s[type=minecraft:glow_item_frame] run tag @s add airport_src_plain

# 灯体（用不自发光的载体方块，底座不会发光）
execute if entity @s[tag=airport_kind_edge,tag=airport_src_glow] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:barrier",Properties:{waterlogged:"false"}},Tags:["airport_lamp","airport_body","airport_src_glow"],view_range:4.0f}
execute if entity @s[tag=airport_kind_center,tag=airport_src_glow] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:barrier",Properties:{waterlogged:"true"}},Tags:["airport_lamp","airport_body","airport_src_glow"],view_range:4.0f}
execute if entity @s[tag=airport_kind_edge,tag=airport_src_plain] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:barrier",Properties:{waterlogged:"false"}},Tags:["airport_lamp","airport_body","airport_src_plain"],view_range:4.0f}
execute if entity @s[tag=airport_kind_center,tag=airport_src_plain] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:barrier",Properties:{waterlogged:"true"}},Tags:["airport_lamp","airport_body","airport_src_plain"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_glow,tag=airport_rot_0] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:structure_void"},Tags:["airport_lamp","airport_body","airport_src_glow"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_plain,tag=airport_rot_0] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:structure_void"},Tags:["airport_lamp","airport_body","airport_src_plain"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_glow,tag=airport_rot_180] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:structure_void"},Tags:["airport_lamp","airport_body","airport_src_glow"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_plain,tag=airport_rot_180] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:structure_void"},Tags:["airport_lamp","airport_body","airport_src_plain"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_glow,tag=airport_rot_90] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"0"}},Tags:["airport_lamp","airport_body","airport_src_glow"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_plain,tag=airport_rot_90] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"0"}},Tags:["airport_lamp","airport_body","airport_src_plain"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_glow,tag=airport_rot_270] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"0"}},Tags:["airport_lamp","airport_body","airport_src_glow"],view_range:4.0f}
execute if entity @s[tag=airport_kind_end,tag=airport_src_plain,tag=airport_rot_270] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"0"}},Tags:["airport_lamp","airport_body","airport_src_plain"],view_range:4.0f}

# 灯罩：按颜色/种类选模型，强制全亮（light 方块 level 只当模型索引）
execute if entity @s[tag=airport_light_white_edge] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"14"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_white_edge"],view_range:4.0f}
execute if entity @s[tag=airport_light_yellow_edge] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"13"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_yellow_edge"],view_range:4.0f}
execute if entity @s[tag=airport_light_blue_edge] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"12"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_blue_edge"],view_range:4.0f}
execute if entity @s[tag=airport_light_white_center] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"4"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_white_center"],view_range:4.0f}
execute if entity @s[tag=airport_light_white_tdz] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"4"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_white_tdz"],view_range:4.0f}
execute if entity @s[tag=airport_light_red_center] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"11"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_red_center"],view_range:4.0f}
execute if entity @s[tag=airport_light_red_side] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"6"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_red_side"],view_range:4.0f}
execute if entity @s[tag=airport_light_green_center] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"5"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_green_center"],view_range:4.0f}
execute if entity @s[tag=airport_light_yellow_retil] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"3"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_yellow_retil"],view_range:4.0f}
execute if entity @s[tag=airport_light_red_end,tag=airport_rot_0] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"7"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_red_end"],view_range:4.0f}
execute if entity @s[tag=airport_light_red_end,tag=airport_rot_90] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"2"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_red_end"],view_range:4.0f}
execute if entity @s[tag=airport_light_red_end,tag=airport_rot_180] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"1"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_red_end"],view_range:4.0f}
execute if entity @s[tag=airport_light_red_end,tag=airport_rot_270] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"15"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_red_end"],view_range:4.0f}

execute if entity @s[tag=airport_light_white_approach] align xyz run summon minecraft:block_display ~ ~ ~ {block_state:{Name:"minecraft:light",Properties:{level:"10"}},brightness:{block:15,sky:15},Tags:["airport_lamp","airport_lens","airport_light_white_approach"],view_range:4.0f}

# 点击箱
execute align xyz run summon minecraft:interaction ~0.5 ~ ~0.5 {width:0.5f,height:0.5f,response:1b,Tags:["airport_lamp"]}

# 清空框里的物品，避免 kill 时掉落
data merge entity @s {Item:{}}
kill @s