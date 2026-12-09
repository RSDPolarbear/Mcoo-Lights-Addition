# 2026-12-09 客户端模组启动与 Mixin 应用验证

## 目的

验证 `client/`（mod id `mcoo_lights`，`26.24.2+mc26.2`）在 **MC 26.2 + Fabric Loader 0.19.3 + Java 25** 下：

1. 能被 Fabric 正常加载（无依赖/元数据错误）；
2. `PapiDisplayMixin` / `PapiBlockDisplayAccessor` 能应用到 `net.minecraft.world.entity.Display$BlockDisplay`；
3. 客户端入口 `McooLightsClient` 能执行。

> 画面效果（PAPI 红白随视角、多人各自颜色）不在本记录范围，需要真人进游戏看。

## 环境

| 项 | 值 |
| :--- | :--- |
| 客户端 | `E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3`（复用 libraries/assets/版本 JSON） |
| 隔离 gameDir | `E:\Harness\_test_lights`（`mods/` 只放本模组一个 jar） |
| Java | `java-runtime-epsilon`（Microsoft OpenJDK 25.0.1） |
| Loader / Mixin | Fabric Loader 0.19.3 / sponge-mixin 0.17.3（Mixin 0.8.7） |
| 启动 | PCL 的 `LatestLaunch.bat` 改 `--gameDir` 指向隔离目录，追加 `-Dmixin.debug.verbose=true` |

## 结果

```text
[17:02:36] [main/INFO]: Loading 5 mods:
	- mcoo_lights 26.24.2+mc26.2

[17:02:36] [main/WARN]: Compatibility level JAVA_21 specified by mcoo_lights.mixins.json is higher than the maximum level supported by this version of mixin (JAVA_13).
[17:02:36] [main/INFO]: Compatibility level set to JAVA_21
[17:02:37] [main/INFO]: Selecting config mcoo_lights.mixins.json
[17:02:37] [main/INFO]: Preparing mcoo_lights.mixins.json (2)

[17:02:41] [main/INFO]: Mixing PapiDisplayMixin from mcoo_lights.mixins.json into net.minecraft.world.entity.Display$BlockDisplay
[17:02:41] [main/INFO]: Mixing PapiBlockDisplayAccessor from mcoo_lights.mixins.json into net.minecraft.world.entity.Display$BlockDisplay
[17:02:43] [Render thread/INFO]: Mcoo Lights Client 已加载：PAPI 客户端着色覆盖生效（服务端无需安装）
```

- 无 `Crash report`、无 `Mixin apply failed`、无 `Class version ... higher than` 警告；
- 第一次运行（`options.release = 25`，class v69）会报 `Class version 69 required is higher than ... (JAVA_21 supports class version 65)`；
  改为 `options.release = 21`（class v65）后该警告消失，Mixin 仍正常应用；
- 仍有一条 `Compatibility level JAVA_21 ... (JAVA_13)` 的提示，随后即 `Compatibility level set to JAVA_21`，
  这是 Mixin 0.8.7 自身对最高兼容级别的保守判断，MFS 同配置也有，不影响应用。

## 未验证 / 注意

- **游戏内画面**：PAPI 4 个灯头是否随本地玩家视线变红白、多人是否各自不同——需要真人实机确认。
- **与 MFS 26.4.0 同装**：已确认实例里的 `Mcoo-Flight-Simulator-26.4.0+mc26.2.jar` 仍包含
  `PapiDisplayMixin` / `PapiBlockDisplayAccessor`（MFS 源码已删除，但已安装 jar 未重建），
  两个模组会同时改写 `Display.BlockDisplay#blockRenderState()`；测试本模组时应先禁用 MFS jar。
- 离线 token 导致日志里的 `Failed to fetch user properties` / Realms 401 与模组无关。

## 复现命令

```powershell
$test = 'E:\Harness\_test_lights'
New-Item -ItemType Directory -Force -Path "$test\mods" | Out-Null
Copy-Item 'E:\Harness\Mcoo-Lights-Addition\client\build\libs\mcoo-lights-client-26.24.2+mc26.2.jar' "$test\mods\"

$instance = 'E:\Minecraft\PCL\.minecraft\versions\26.2-Fabric 0.19.3'
$bat = [System.IO.File]::ReadAllText('E:\Minecraft\PCL\PCL\LatestLaunch.bat', [System.Text.Encoding]::UTF8)
$bat = $bat.Replace('cd /D "' + $instance + '\"', 'cd /D "' + $test + '\"')
$bat = $bat.Replace('--gameDir "' + $instance + '"', '--gameDir "' + $test + '"')
$bat = $bat.Replace('java.exe" ', 'java.exe" -Dmixin.debug.verbose=true ')
$bat = $bat.Replace('pause', 'rem pause')
[System.IO.File]::WriteAllText("$test\launch.bat", $bat, (New-Object System.Text.UTF8Encoding($false)))
Start-Process cmd.exe -ArgumentList '/c', "`"$test\launch.bat`"" -WorkingDirectory $test

# 等日志出现 "Mcoo Lights Client 已加载" 后关闭该实例
Get-Content "$test\logs\latest.log" | Select-String 'mcoo_lights|Mcoo Lights|Mixing Papi'
```

清理：关闭该隔离实例（只会影响 `--gameDir E:\Harness\_test_lights` 的那个进程），删掉 `E:\Harness\_test_lights` 即可。

---

## 实机画面验证（冻结法，2026-12-09）

**目的**：单人也能证明颜色来自客户端覆盖，而不是服务端每 5 tick 的“最近玩家”刷色。

**方法**

1. 玩家站到城市那台 PAPI 正面：`Pos = (39.98, -59.59, 35.51)`，灯头在 `x≈27.66, z≈36.16`、灯面朝东，
   距离 **12.3 格**，视线高度差 0.53 → 视线角约 **2.5°**（期望 i0/i1 红、i2/i3 白）；
2. `tick freeze`；
3. `scoreboard players set #pt airport.papi 1`（下一 tick 变 2，跳过 `tick.mcfunction` 里所有 `matches 5..` 的 5 tick 系统，含 `papi_tick`）；
4. `execute as @e[tag=airport_papi_head] run data merge entity @s {block_state:{Name:"minecraft:red_concrete"}}`
   → **12 个灯头服务端状态全部变红**（`data get` 确认 `{Name:"minecraft:red_concrete"}`）；
5. `tick step 1`：推进 1 tick 让元数据同步到客户端，同时 `#pt` 只走到 2、不会触发 `papi_tick` 覆盖红色。

**结果**

- 用户目视确认：**仍然正常变色（2 白 2 红）**，不是全红；
- 即服务端持有的状态是“全红”，客户端仍按本地玩家视角每帧着色 → `PapiDisplayMixin` 覆盖生效。

**恢复**

- `tick unfreeze`；下一轮 5 tick 刷色后 12 个灯头恢复为混合颜色（实测 8 白 4 红），无残留、无报错。

**未验证**

- 多人各自颜色（需要第二个玩家，同一台 PAPI 不同高度）；
- 7°（4 白）/ 0°（4 红）/ 背面保持——本轮只验证了 2.5° 一档。

