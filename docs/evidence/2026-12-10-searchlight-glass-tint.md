# 探照灯光柱：玻璃透光 + 染色玻璃染色（客户端 26.12.12，2026-12-10）

> 用户需求：**① 所有玻璃和玻璃板（遮光玻璃除外）都可以透光；② 透过染色玻璃/玻璃板的光被染成对应颜色。**
> 客户端 **26.12.12**（`client/VERSION`）；数据包 **26.26.0 未改**（纯客户端）。
> 契约：`client/docs/SEARCHLIGHT-BEAM.md` §2.3；遮挡基础：`2026-12-10-searchlight-beam-occlusion.md`。

## 1. 实现

`client/.../client/BeamOcclusion.java` 的射线循环从"命中就截止"改成"**可透光玻璃跳过、记颜色**"：

| 项 | 实现 |
| :--- | :--- |
| 玻璃白名单 | `minecraft:glass`、`minecraft:*_stained_glass`、`minecraft:glass_pane`、`minecraft:*_stained_glass_pane`（按注册名匹配，只认 `minecraft` 命名空间） |
| 遮光玻璃 | `minecraft:tinted_glass` **不在白名单**，照常挡住光柱 |
| 透光 | 命中玻璃后记录交点的轴向长度，从该方块立方体**出射点**继续 `clip`（玻璃板只有 1/16 厚，按立方体出射最稳）；最多 16 层 |
| 染色 | 染色玻璃取 `DyeColor#getTextureDiffuseColor()`，按最大通道拉满亮度保留色相；多层玻璃 RGB 相乘 |
| 渲染 | `SearchlightCone.emitCone` 把该扇区锥面按玻璃交界面切成几段：**玻璃前白色、过后乘玻璃颜色**；每段 alpha 仍从灯口到该扇区末端线性衰减到 0 |
| 液体 | `Fluid.NONE`：水/岩浆直接穿过（不染色、不遮挡） |
| 服务器 | 零改动（不发包、不加载区块、数据包没动） |

关键点：**染色只在"穿过玻璃之后"那一段**，不是整条光柱变色——从侧面能看见白→彩的分界正好在玻璃上。

## 2. 实机验证

测试服 25566；灯 `(579,-43,272)`（`dir_0` / `p15` / 50 格 / 45°）；`time set midnight`；
14×13 测试板在 `z=282`（灯前 10 格，正好盖住锥面横截面）；相机 `(610,-40,277)`、yaw 90、pitch −5；
光影关（自建无雾 `position_color` 管线）。命令走 RCON，截图用窗口抓取 1280×720。

| 测试板材料 | 结果 | 截图 |
| :--- | :--- | :--- |
| `minecraft:glass`（普通玻璃） | 光柱**直接穿过**，与没有板时一样满 50 格 | `2026-12-10-beam-glass-plain.png` |
| `minecraft:red_stained_glass`（红色染色玻璃） | 玻璃前白色，**玻璃后整段变红**，分界正好在板面 | `2026-12-10-beam-glass-red.png` |
| `minecraft:tinted_glass`（遮光玻璃） | **照常挡住**，光柱在板处截止（和石头一样） | `2026-12-10-beam-glass-tinted.png` |
| `minecraft:red_stained_glass_pane`（红色染色玻璃板） | 玻璃板也**透光并染红** | `2026-12-10-beam-glass-red-pane.png` |
| 左半红玻璃 + 右半蓝玻璃 | 每个扇区各按自己穿过的玻璃染色：**红色和蓝色两片光柱** | `2026-12-10-beam-glass-mixed.png` |

![普通玻璃：光柱穿过](2026-12-10-beam-glass-plain.png)
![红色染色玻璃：玻璃后变红](2026-12-10-beam-glass-red.png)
![遮光玻璃：照常挡住](2026-12-10-beam-glass-tinted.png)
![左右红/蓝：按扇区分别染色](2026-12-10-beam-glass-mixed.png)

客户端日志（`latest.log`）：

```text
[16:37:20] [Render thread/INFO]: Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）
[16:37:53] [Render thread/INFO]: 探照灯光柱方块遮挡已启用：96 格内每盏灯每 4 tick 做 32 条射线裁剪（玻璃透光/染色）
```

无 `mcoo_lights` 的 WARN/ERROR；服务端无新增逻辑（本次未跑 `tick query`，与上一轮同一实现量级）。

## 3. 限制 / 已知边界

1. **玻璃板是薄碰撞箱**：斜着擦过板边、没有真正与板面相交的射线不算"穿过玻璃"（光从板边绕过去不染色），
   只有打在板上的扇区才染色——物理上说得通，但局部会出现颜色分块；
2. 染色玻璃的"颜色"取染料 `textureDiffuseColor` 并拉满亮度（例如红色 → `#FF4236`），不是贴图原色；
3. 多层染色玻璃颜色相乘（红 + 蓝 → 偏紫），每次重新拉满亮度；最多 16 层；
4. 光影模式下光柱走原版 `entity_translucent_emissive`，染色同样走**顶点色**；本次截图均在光影关（自建管线）下，
   光影开未单独截图；
5. 玻璃只在"光柱射程内、玩家 96 格内、区块已加载"时参与计算，其它情况按满射程画。

## 4. 版本与产物

- `client/VERSION`：26.12.11 → **26.12.12**；jar `client/build/libs/mcoo-lights-client-26.12.12+mc26.2.jar`（已装进测试实例）。
- 数据包 `VERSION` **26.26.0 不变**；`dist/` 不用重建。

## 5. 测试现场

测试板 `(573..586, -46..-34, 282)` 仍在使用中（用户当时在游戏里查看），未清；
时间停在 `midnight`。清场：`fill 573 -46 282 586 -34 282 air` + `time set noon`。
