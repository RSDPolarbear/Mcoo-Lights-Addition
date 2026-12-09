# 探照灯转向：@s（灯罩）当前 airport_dir_* → 下一档
# 三步：记 target → 落变换 → 换 dir 标签（避免标签级联）
# 由 tools/gen_searchlight.py 生成，勿手改
execute if entity @s[tag=airport_dir_0] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_1
execute if entity @s[tag=airport_dir_1] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_2
execute if entity @s[tag=airport_dir_2] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_3
execute if entity @s[tag=airport_dir_3] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_4
execute if entity @s[tag=airport_dir_4] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_5
execute if entity @s[tag=airport_dir_5] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_6
execute if entity @s[tag=airport_dir_6] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_7
execute if entity @s[tag=airport_dir_7] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_8
execute if entity @s[tag=airport_dir_8] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_9
execute if entity @s[tag=airport_dir_9] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_10
execute if entity @s[tag=airport_dir_10] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_11
execute if entity @s[tag=airport_dir_11] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_12
execute if entity @s[tag=airport_dir_12] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_13
execute if entity @s[tag=airport_dir_13] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_14
execute if entity @s[tag=airport_dir_14] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_15
execute if entity @s[tag=airport_dir_15] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_target_0
execute if entity @s[tag=airport_target_0] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.6875f,0.3336f,0.79f],left_rotation:[0f,0.9914f,-0.1305f,0f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_0] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.625f,0.2646f,0.2909f],left_rotation:[0f,0.9914f,-0.1305f,0f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_0] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.6562f,0.38f,0.8423f],left_rotation:[0f,0.9914f,-0.1305f,0f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_1] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.5622f,0.3336f,0.8397f],left_rotation:[0.0255f,0.9724f,-0.128f,0.1934f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_1] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.6955f,0.2646f,0.3546f],left_rotation:[0.0255f,0.9724f,-0.128f,0.1934f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_1] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.5134f,0.38f,0.876f],left_rotation:[0.0255f,0.9724f,-0.128f,0.1934f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_2] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.4275f,0.3336f,0.8377f],left_rotation:[0.05f,0.916f,-0.1206f,0.3794f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_2] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.7363f,0.2646f,0.4405f],left_rotation:[0.05f,0.916f,-0.1206f,0.3794f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_2] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.3684f,0.38f,0.8525f],left_rotation:[0.05f,0.916f,-0.1206f,0.3794f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_3] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.3038f,0.3336f,0.7842f],left_rotation:[0.0725f,0.8244f,-0.1085f,0.5508f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_3] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.741f,0.2646f,0.5355f],left_rotation:[0.0725f,0.8244f,-0.1085f,0.5508f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_3] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.2436f,0.38f,0.7753f],left_rotation:[0.0725f,0.8244f,-0.1085f,0.5508f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_4] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.21f,0.3336f,0.6875f],left_rotation:[0.0923f,0.7011f,-0.0923f,0.7011f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_4] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.7091f,0.2646f,0.625f],left_rotation:[0.0923f,0.7011f,-0.0923f,0.7011f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_4] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.1577f,0.38f,0.6562f],left_rotation:[0.0923f,0.7011f,-0.0923f,0.7011f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_5] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.1603f,0.3336f,0.5622f],left_rotation:[0.1085f,0.5508f,-0.0725f,0.8244f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_5] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.6454f,0.2646f,0.6955f],left_rotation:[0.1085f,0.5508f,-0.0725f,0.8244f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_5] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.124f,0.38f,0.5134f],left_rotation:[0.1085f,0.5508f,-0.0725f,0.8244f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_6] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.1623f,0.3336f,0.4275f],left_rotation:[0.1206f,0.3794f,-0.05f,0.916f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_6] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.5595f,0.2646f,0.7363f],left_rotation:[0.1206f,0.3794f,-0.05f,0.916f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_6] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.1475f,0.38f,0.3684f],left_rotation:[0.1206f,0.3794f,-0.05f,0.916f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_7] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.2158f,0.3336f,0.3038f],left_rotation:[0.128f,0.1934f,-0.0255f,0.9724f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_7] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.4645f,0.2646f,0.741f],left_rotation:[0.128f,0.1934f,-0.0255f,0.9724f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_7] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.2247f,0.38f,0.2436f],left_rotation:[0.128f,0.1934f,-0.0255f,0.9724f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_8] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.3125f,0.3336f,0.21f],left_rotation:[0.1305f,0f,0f,0.9914f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_8] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.375f,0.2646f,0.7091f],left_rotation:[0.1305f,0f,0f,0.9914f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_8] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.3438f,0.38f,0.1577f],left_rotation:[0.1305f,0f,0f,0.9914f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_9] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.4378f,0.3336f,0.1603f],left_rotation:[0.128f,-0.1934f,0.0255f,0.9724f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_9] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.3045f,0.2646f,0.6454f],left_rotation:[0.128f,-0.1934f,0.0255f,0.9724f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_9] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.4866f,0.38f,0.124f],left_rotation:[0.128f,-0.1934f,0.0255f,0.9724f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_10] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.5725f,0.3336f,0.1623f],left_rotation:[0.1206f,-0.3794f,0.05f,0.916f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_10] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.2637f,0.2646f,0.5595f],left_rotation:[0.1206f,-0.3794f,0.05f,0.916f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_10] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.6316f,0.38f,0.1475f],left_rotation:[0.1206f,-0.3794f,0.05f,0.916f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_11] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.6962f,0.3336f,0.2158f],left_rotation:[0.1085f,-0.5508f,0.0725f,0.8244f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_11] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.259f,0.2646f,0.4645f],left_rotation:[0.1085f,-0.5508f,0.0725f,0.8244f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_11] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.7564f,0.38f,0.2247f],left_rotation:[0.1085f,-0.5508f,0.0725f,0.8244f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_12] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.79f,0.3336f,0.3125f],left_rotation:[0.0923f,-0.7011f,0.0923f,0.7011f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_12] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.2909f,0.2646f,0.375f],left_rotation:[0.0923f,-0.7011f,0.0923f,0.7011f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_12] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.8423f,0.38f,0.3438f],left_rotation:[0.0923f,-0.7011f,0.0923f,0.7011f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_13] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.8397f,0.3336f,0.4378f],left_rotation:[0.0725f,-0.8244f,0.1085f,0.5508f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_13] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.3546f,0.2646f,0.3045f],left_rotation:[0.0725f,-0.8244f,0.1085f,0.5508f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_13] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.876f,0.38f,0.4866f],left_rotation:[0.0725f,-0.8244f,0.1085f,0.5508f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_14] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.8377f,0.3336f,0.5725f],left_rotation:[0.05f,-0.916f,0.1206f,0.3794f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_14] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.4405f,0.2646f,0.2637f],left_rotation:[0.05f,-0.916f,0.1206f,0.3794f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_14] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.8525f,0.38f,0.6316f],left_rotation:[0.05f,-0.916f,0.1206f,0.3794f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute if entity @s[tag=airport_target_15] as @e[tag=airport_search_box,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.7842f,0.3336f,0.6962f],left_rotation:[0.0255f,-0.9724f,0.128f,0.1934f],right_rotation:[0f,0f,0f,1f],scale:[0.375f,0.375f,0.5f]}}
execute if entity @s[tag=airport_target_15] as @e[tag=airport_search_rear,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.5355f,0.2646f,0.259f],left_rotation:[0.0255f,-0.9724f,0.128f,0.1934f],right_rotation:[0f,0f,0f,1f],scale:[0.25f,0.25f,0.0625f]}}
execute if entity @s[tag=airport_target_15] as @e[tag=airport_search_head,distance=..0.2,limit=1] run data merge entity @s {transformation:{translation:[0.7753f,0.38f,0.7564f],left_rotation:[0.0255f,-0.9724f,0.128f,0.1934f],right_rotation:[0f,0f,0f,1f],scale:[0.3125f,0.3125f,0.0625f]}}
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_0
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_1
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_2
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_3
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_4
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_5
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_6
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_7
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_8
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_9
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_10
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_11
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_12
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_13
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_14
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_dir_15
execute if entity @s[tag=airport_target_0] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_0
execute if entity @s[tag=airport_target_1] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_1
execute if entity @s[tag=airport_target_2] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_2
execute if entity @s[tag=airport_target_3] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_3
execute if entity @s[tag=airport_target_4] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_4
execute if entity @s[tag=airport_target_5] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_5
execute if entity @s[tag=airport_target_6] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_6
execute if entity @s[tag=airport_target_7] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_7
execute if entity @s[tag=airport_target_8] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_8
execute if entity @s[tag=airport_target_9] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_9
execute if entity @s[tag=airport_target_10] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_10
execute if entity @s[tag=airport_target_11] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_11
execute if entity @s[tag=airport_target_12] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_12
execute if entity @s[tag=airport_target_13] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_13
execute if entity @s[tag=airport_target_14] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_14
execute if entity @s[tag=airport_target_15] as @e[tag=airport_search_rot,distance=..0.2] run tag @s add airport_dir_15
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_0
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_1
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_2
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_3
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_4
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_5
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_6
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_7
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_8
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_9
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_10
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_11
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_12
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_13
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_14
execute as @e[tag=airport_search_rot,distance=..0.2] run tag @s remove airport_target_15
