# 探照灯光柱被方块截断（CPU 射线裁剪）实机验证（2026-12-10）

> 客户端 **26.12.11**（`client/VERSION`）；数据包 **26.26.0 未改**（纯客户端功能）。
> 决策：`REQUIREMENTS.md` D52；方案与调查：`2026-12-10-searchlight-beam-occlusion-probe.md`。
> 契约：`client/docs/SEARCHLIGHT-BEAM.md` §2.3。

## 1. 现象

用户反馈"光柱能穿透方块"。深度测试其实生效（墙背后的那截不画），但锥面几何本身仍沿射程
（默认 50 格）延伸：墙只挡掉了"墙背后"的像素，光柱在墙后继续存在 40 格，从墙后/侧面看就是
"穿墙"。旧证据：`2026-12-10-beam-occlusion-on.png`（同机位能看到墙上有一圈锥面投影）。

## 2. 根因

深度测试只决定"哪些像素不画"，不改变锥面的长度。要让光柱在墙处停止，必须**改几何**：按第一个
碰撞方块的位置逐扇区缩短锥面。

## 3. 修复（客户端 26.12.11）

新增 `client/src/main/java/dev/mcoo/lights/client/BeamOcclusion.java`：

| 项 | 实现 |
| :--- | :--- |
| 更新时机 | `MinecraftTickMixin` 在 `Minecraft#tick()` TAIL 调 `BeamOcclusion.tick`，内部每 **4 tick（0.2s）** 跑一次 |
| 处理对象 | 玩家 **96 格**内、`SearchlightCone.extract` 认出的灯罩且 `brightness >= 10`（开着） |
| 采样 | 从灯口世界坐标（`display.getX()+origin`，origin 是实体局部坐标）沿锥面 **32 个方向**各做一次 `ClientLevel.clip(new ClipContext(from, to, Block.COLLIDER, Fluid.NONE, CollisionContext.empty()))`，方向 `normalize(axis + tan(半角)·radial)`；径向与渲染**共用** `SearchlightCone.radials()`，裁剪点正好落在画出来的锥面上 |
| 长度换算 | `L_i = 命中距离 · (方向·轴)`，钳到 `[0, 射程]`；没打到 = 射程 |
| 缓存 | `ConcurrentHashMap<Long, Entry>`，`Entry = (float[32], range, angleDeg)`；数组发布后不再修改，渲染线程只读 |
| 失效 | 射程/张角与缓存不符 → 返回 `null`（满射程），最多 0.2s 后按新参数重算；灯离开 96 格或灯灭 → 条目删除（下次靠近/开灯重算） |
| 区块 | 只处理 `level.isLoaded(pos)` 的灯；`ClientChunkCache.getChunk` 对未加载区块返回**空区块**（空气），射线不会触发区块加载 |
| 服务器 | **零改动**：不发包、不加载区块、数据包一个字没动 |

`SearchlightCone.emitCone` 改成每个扇区用自己的 `L_i`：

```text
rim_i = origin + axis * L_i + radial_i * tan(半角) * (L_i + 0.5) * 层系数
```

其中 `+0.5` 是灯口顶点后缩量（`BEAM_START`）；`L_i = 射程` 时与 26.26.0 的几何**完全一致**，
所以没有遮挡时外观不变。三层锥面共用同一组 `L_i`。

调试开关：`-Dmcoo.searchlight.occlusion=false` 关闭遮挡（A/B 对比用）。

## 4. 验证（实机）

测试服 25566；测试灯 `(579,-43,272)`（`dir_0` / `p15` / 默认 50 格 / 45°）；夜间（`time set midnight`）。
命令全部走 RCON（`E:\Minecraft\PCL\airport-test-server\rcon.py`），截图用窗口抓取（`_launch/shot.ps1`，1280×720）。

### 4.1 原报告场景的同一机位 A/B

相机 `579.5 -36 292`、yaw 180（北），墙 `fill 559 -60 282 599 0 282 stone`（2501 格，完全盖住锥面横截面）。

| 场景 | 截图 | 结果 |
| :--- | :--- | :--- |
| 修复前（旧版本，来自 probe） | `2026-12-10-beam-occlusion-on.png` | 墙上出现一圈明亮的锥面投影 |
| 修复后，墙在 | `2026-12-10-beam-occlusion-fix-wall.png` | **画面干净，没有任何光柱** |
| 修复后，拆墙（同机位） | `2026-12-10-beam-occlusion-fix-nowall.png` | 光柱恢复满 50 格 |

![修复后：墙后无光柱](2026-12-10-beam-occlusion-fix-wall.png)
![同机位拆墙：光柱满长](2026-12-10-beam-occlusion-fix-nowall.png)

### 4.2 侧面看"在墙处切断"

为了看清"切断"而不是"消失"，把测试墙换成 14×13 的石板（`fill 573 -46 282 586 -34 282 stone`，
正好盖住 10 格处半径 4.35 的锥面横截面），相机移到侧面 `610 -40 277`、yaw 90、pitch −5：

| 场景 | 截图 | 结果 |
| :--- | :--- | :--- |
| 有石板 | `2026-12-10-beam-occlusion-plate.png` | 光柱在石板处**齐平截止**，石板后面没有光柱 |
| 拆石板（同机位） | `2026-12-10-beam-occlusion-noplate.png` | 光柱延伸到 50 格（穿过整个画面） |

![石板处切断](2026-12-10-beam-occlusion-plate.png)
![拆石板后满长](2026-12-10-beam-occlusion-noplate.png)

### 4.3 光影开 / 关都生效

- 光影**关**：走自建无雾 `position_color` 管线 → 4.2 的两张图。
- 光影**开**：按 Iris 键位 `key_iris.keybind.toggleShaders`（本实例 `-`）切到
  ComplementaryReimagined r5.10 + EuphoriaPatches 1.11.2，同机位重拍：
  `2026-12-10-beam-occlusion-shaders-plate.png`（石板处截止）/
  `2026-12-10-beam-occlusion-shaders-noplate.png`（满 50 格）。裁剪行为一致。
- 日志确认光影分支：`探照灯光束：检测到 Iris 光影，改用原版自发光半透明 RenderType`。
- 测完再按 `-` 关光影（日志 `Shaders are disabled because enableShaders is set to false in iris.properties`），
  `config/iris.properties` 未被改写。

![光影下同样在石板处截止](2026-12-10-beam-occlusion-shaders-plate.png)

### 4.4 日志 / 服务端 / 区块

`latest.log` 关键行（无任何 `mcoo_lights` 的 WARN/ERROR）：

```text
[15:57:52] [Render thread/INFO]: 探照灯光束配置已读取 5 盏
[15:58:21] [Render thread/INFO]: 探照灯光柱方块遮挡已启用：96 格内每盏灯每 4 tick 做 32 条射线裁剪
[15:58:22] [Render thread/INFO]: 探照灯锥形光束已绘制（自建无雾 position_color 管线）
```

- 服务端 `tick query`：平均 **6.1ms** / 目标 50ms，P50 5.6ms、P95 8.7ms、P99 12.7ms（与改动前同一量级；服务端没有新增逻辑）。
- 未加载区块：代码只调 `level.isLoaded`；`Level#clip` 读客户端空区块返回空气，**不会**触发加载；
  96 格外的灯根本不进缓存（保持满射程、不闪）。
- 日志里 15:58:04 起有大量 `GL ERROR ... Invalid key -1`，**与本改动无关**：这是本实例模组组合的老问题，
  上一轮会话的日志 `2026-12-10-6.log.gz` 里同样有 93226 条，且本次报错出现在首次绘制光柱（15:58:22）之前。

### 4.5 清场

墙/石板 `fill ... air` 复原；其他 3 盏测试灯 `brightness` 恢复 15、全部亮着；
`hotbar.0` 恢复 64 石头；`time set noon`；玩家送回 `(570.31, -48.29, 276.77)`。

## 5. 版本与产物

- `client/VERSION`：26.12.10 → **26.12.11**；jar `client/build/libs/mcoo-lights-client-26.12.11+mc26.2.jar`。
- 数据包 `VERSION` **26.26.0 不变**（客户端版本独立，纯客户端改动）；`dist/` 不需要重建。

## 6. 已知限制

1. `ClipContext.Block.COLLIDER` + `Fluid.NONE` 只认**方块碰撞箱**：液体（水/岩浆，含流动）完全不参与、直接穿过；草丛/花等无碰撞的不挡；树叶/栅栏/石头等有碰撞的照常挡。**玻璃/玻璃板从客户端 26.12.12 起改走白名单透光（见 `2026-12-10-searchlight-glass-tint.md`），遮光玻璃仍挡。**
2. 只采样本锥面外围 32 条射线：锥体内部不开洞，细柱子只会挡掉它所在的那几个扇区。
3. 采样射线从灯口出发，与"渲染半径 `tan(半角)×(L+0.5)`"相差 `tan(半角)×0.5` 格（默认约 0.2 格），肉眼不可见。
4. 墙面变化最多滞后 0.2s（4 tick）；射程/张角刚改完的那 0~0.2s 内按新参数满射程画。
5. 96 格外的灯不做裁剪（保持 26.26.0 的满射程行为），避免反复加载/远处闪烁。
