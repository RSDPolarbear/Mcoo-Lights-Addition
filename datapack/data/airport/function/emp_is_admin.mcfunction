# @s = 雪球。检查它的主人是否带 airport_cleaner 标签（由管理员 /tag 授予）。
# 注意：雪球是 Projectile（TraceableEntity），26.2 的 execute 关系是 on origin（on owner 只认驯服动物）。
# 供 emp_tick 的 execute if function 调用：返回 1 = 有权限，0 = 无权限/无主人。
execute on origin if entity @s[tag=airport_cleaner] run return 1
return 0
