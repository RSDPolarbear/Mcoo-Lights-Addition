# @s = 落点 marker，执行位置 = 落点。清理半径 32 格（三维球面）内所有本模组灯光实体，
# 然后删掉 marker（雪球本身已在撞碎时消失）。
# 普通灯/信号灯/PAPI/光束灯都带 airport_lamp；旧版 26.3 信号灯另外带 airport_signal_v1；
# 老版光束灯的灯头/后盖点击箱、两条共享总线不是 airport_lamp，单独按标签清掉。
# 只删实体，不返还纸/展示框（D67 拍板：直接删除）。
kill @e[tag=airport_lamp,distance=..32]
kill @e[tag=airport_signal_v1,distance=..32]
kill @e[tag=airport_search_aim,distance=..32]
kill @e[tag=airport_search_pitch,distance=..32]
kill @e[tag=airport_search_bus,distance=..32]
kill @e[tag=airport_search_bus_light,distance=..32]
kill @s
