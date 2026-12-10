# 2026-12-10 光束精度六档 + 射程默认 100 / 上限 200（客户端 26.12.14，D56）

## 1. 需求

用户：“我们现在不是有模组独立UI了，我想把这个做成可调的，16、24、32、48、64、128六档。同时既然可以遮挡了，
那我想把灯光的无遮挡默然射程放到100格，最大允许调至200格。”

- **光束精度**（遮挡射线数 = 锥面分段数）放进 L 键「客户端渲染」面板，六档 16/24/32/48/64/128；
- 探照灯**默认射程 100 格**，滑条**最大 200 格**；
- 遮挡已经能把光柱截在墙前，所以更长的默认射程不会“穿墙”。

## 2. 实现

```text
RenderSettings（config/mcoo_lights_render.txt）
  SEGMENT_OPTIONS = {16,24,32,48,64,128}；segments 默认 32，键 segments=
  setSegments(v) → 校验六档 → BeamOcclusion.reset() → 落盘
        │
        ├─ SearchlightCone.segments() = RenderSettings.segments()
        │     ├─ radials(dir) 生成 N 个径向（渲染 rim 与遮挡射线共用）
        │     └─ emitCone 每层按 N 个扇区画（三角形数 3×2×N）
        └─ BeamOcclusion.cast(..., N) → Sector[N]，Entry 记录段数
              sectorsFor 检查段数/射程/张角，任一不符返回 null（满射程）

L 面板（ClientRenderPanelScreen，320×224）
  客户端渲染：PAPI灯 / 探照灯 两个并排开关
  探照灯：OreSegmentedControl [16][24][32][48][64][128]
          → HiOre 无 onChanged → Screen.tick() 轮询 selected() → setSegments

射程（右键面板，每灯）
  BeamConfigStore.DEFAULT_RANGE 50 → 100；MAX_RANGE 100 → 200
  SearchlightPanelScreen 滑条 10..200，注释“默认射程 100 格”
  BeamOcclusion.LAMP_RADIUS 96 → 208（MAX_RANGE + 8）
```

| 点 | 说明 |
| :--- | :--- |
| 段数必须两端一致 | 渲染分段和遮挡射线数**共用** `SearchlightCone.radials()`；只改一边会让裁剪点和画出来的扇区错位 |
| 改段清缓存 | `BeamOcclusion` 的 `Sector[]` 长度跟着变，`setSegments` 必须 `reset()`；`Entry` 里也记段数，`sectorsFor` 不匹配返回 null，避免旧数组越界 |
| 已有配置不迁移 | `config/mcoo_lights_beam.txt` 里显式写着的旧射程（如 50）保持原值；只有**没配过**的灯按新默认 100 |
| 遮挡范围 | 从 96 扩到 208，保证 200 格射程的灯在玩家附近也能被裁剪；代价是 208 格内实体扫描/射线量增加 |
| UI | `OreSegmentedControl` 没有 onChanged；屏幕 `tick()` 每 tick 轮询 `selected()`，变化才写盘/清缓存 |
| 版本 | `client/VERSION` 26.12.13 → **26.12.14**；数据包 `26.27.0` 不变（纯客户端），`dist/` 不重建 |

## 3. 实机验证

测试服 25566，客户端 `26.12.14+mc26.2` + HiOre `26.52.60+26.2`；命令走 RCON，截图 `_launch/shot.ps1`。

### 3.1 L 面板「光束精度」

![L 面板：客户端渲染 + 探照灯→光束精度六档](2026-12-10-client-beam-segments-panel.png)

- 打开 L 面板：新增「探照灯」分区，`OreSegmentedControl` 显示六档，默认 **32** 选中；
  下方小字「32 段 = 32 条遮挡射线；越高越细，越吃 CPU」。
- 点 **128**：选中态切到 128，小字同步变成 128；`config/mcoo_lights_render.txt` 写入
  `segments=128`，日志 `光束精度已切换：128 段`：
  ![选中 128 段](2026-12-10-client-beam-segments-128.png)
- 重启客户端后日志 `客户端渲染设置已读取：PAPI=true 探照灯=true 光束精度=32 段`（清理后恢复 32），
  说明六档值能读回（128 的读回在测试中同样验证）。

### 3.2 16 / 128 段的光柱外形（同机位，200 格射程）

测试灯：在开阔天空临时摆一盏地面探照灯（`(600,100,300)`，`summon item_frame` + 数据包转换），
每灯配置射程 **200**、张角 45°；相机 `(625.5,100,300.5)`、yaw 90、pitch 0、`time set midnight`。

| 16 段 | 128 段 |
| :--- | :--- |
| ![16 段：锥面/截断明显折线](2026-12-10-client-beam-200-16.png) | ![128 段：锥面圆滑](2026-12-10-client-beam-200-128.png) |

16 段时锥面轮廓/远端边缘能看出明显折线（45° 锥、200 格处每段弦长约 16 格）；128 段明显更圆滑。
两档都没有越界/崩溃，切换后光柱立即按新段数重画。

### 3.3 射程：默认 100 / 最大 200

- 右键吊装灯 `(579,-39,272)` 打开面板：**射程：100 格**，注释「默认射程 100 格」——该灯没有配置条目，
  走的是新默认值：
  ![右键面板：默认射程 100](2026-12-10-client-beam-range-default-100.png)
- 从滑条滑块中心拖到最右端：**射程：200 格**，`config/mcoo_lights_beam.txt` 写入
  `579 -39 272 200.0 45.0`；拖回/改小同样实时生效：
  ![右键面板：拖动到最大 200](2026-12-10-client-beam-range-max-200.png)

### 3.4 性能（128 段 / 200 格）

用 `-Dmcoo.searchlight.occlusion.debug=true` 启动客户端，日志每次重算打印耗时：

```text
探照灯遮挡重算：1 盏灯 × 128 段（射程受每灯配置），用时 0.33–0.44 ms   // 吊装灯（很快被天花板挡住）
探照灯遮挡重算：2 盏灯 × 128 段（射程受每灯配置），用时 0.82–1.07 ms   // 吊装灯 + 200 格开阔天空灯
```

- 128 段、200 格、1 盏开阔光柱时约 **0.4ms/盏/4 tick**；2 盏合计 <1.1ms，客户端主线程没有可感卡顿。
- 成本随“段数 × 射程 × 同屏开着的灯数”线性增长；208 格扫描也随实体数增长（见限制）。

### 3.5 清理

- 临时天空灯（5 display + 1 interaction）已 `kill`；`config/mcoo_lights_beam.txt` 里的测试条目
  `579 -39 272`、`600 100 300` 已删除（吊装灯恢复默认 100）；
- `segments` 恢复 32；`time set noon`、`weather clear`，玩家送回 `(570.31, -48.29, 276.77)`；
- `latest.log` 无 `mcoo_lights` WARN/ERROR。

## 4. 版本与产物

- `client/VERSION`：26.12.13 → **26.12.14**；
- jar：`client/build/libs/mcoo-lights-client-26.12.14+mc26.2.jar`（已装入测试实例，
  `mods/[Mcoo]mcoo-lights-client-26.12.14+mc26.2.jar`，旧 26.12.13 已删）；
- 数据包 `VERSION` **26.27.0 不变**（纯客户端改动），`dist/` 不重建；26.27.0 仍未发布。

## 5. 已知限制

1. 段数越高成本越高（射线数、三角形数线性增长）；默认 32 是柔光观感/性能的折中，128 适合截图/静态观赏。
2. `LAMP_RADIUS` 208 意味着 208 格内所有开着的探照灯每 4 tick 都参与实体扫描/重算；灯很多时要留意客户端帧时间。
3. 旧配置不迁移：之前手调过 50 的灯仍是 50；只有没配过的灯显示 100。
4. 面板打开时不会自动刷新（与右键面板一致）；六档控件靠 `tick()` 轮询，点击后最多 1 tick（约 50ms）生效。
5. 光柱仍是 32→N 段离散几何 + 半透明柔边；128 段只是更圆滑，不是像素级精确遮挡。
