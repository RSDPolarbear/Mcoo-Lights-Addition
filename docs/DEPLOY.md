# 原版灯光扩展 — 部署到服务器

这套东西不是 mod，是 **数据包（必需）+ 资源包（可选）**。

> 打包只走 `python tools/build.py`（自动校验 + 出包 + 打印资源包 SHA-1），不要手动 `Compress-Archive`（zip 内会变成反斜杠路径，游戏读不到）。

- 数据包：放服务器（决定"放纸变灯 / 右键回收"的逻辑，**唯一必需**的一侧）
- 资源包：只有旧版模型资产。26.8.0 起全部灯具都用原版方块拼装，**不装也能正常显示**；装了也不会改变现有灯具的外观

## 1. 数据包（服务端）

1. 把 `dist/Mcoo-Lights-addition-26.19.0-datapack.zip` 上传到服务器的**主世界**目录：

   ```
   <服务器目录>/world/datapacks/Mcoo-Lights-addition-26.19.0-datapack.zip
   ```

   （直接放 zip 即可，不用解压。服务器用的是哪个世界目录，就放哪个。）

2. 重启服务器，或在控制台/游戏里执行：

   ```
   /reload
   ```

3. 确认已加载：

   ```
   /datapack list
   ```

   能看到 `file/Mcoo-Lights-addition-26.19.0-datapack.zip` 且状态 enabled 就行。
   没有的话手动启用：

   ```
   /datapack enable "file/Mcoo-Lights-addition-26.19.0-datapack.zip"
   ```

4. 检查控制台有没有 `Failed to load function airport:...`，有的话说明包没装完整。

> 注意：数据包是**按世界**加载的。换图、重置世界、换多世界插件的主世界目录后，要重新放一次。

## 2. 资源包（客户端，可选）

26.8.0 起可以不装。要装的话有两种方式，选一种。

### 方式 A：服务器统一下发（推荐）

1. 把 `dist/Mcoo-Lights-addition-26.19.0-resourcepack.zip` 上传到能公网访问的地址（对象存储、GitHub Release、自己的 HTTP 服务器都行），拿到一个**直链**。

2. 修改服务器的 `server.properties`：

   ```properties
   resource-pack=https://你的地址/Mcoo-Lights-addition-26.19.0-resourcepack.zip
   resource-pack-sha1=8d4ffbb46df13e0dc19402754a4224272a18190d
   resource-pack-prompt={"text":"原版灯光扩展（灯具模型）"}
   require-resource-pack=true
   ```

   - `resource-pack-sha1` 必须和 zip 的 SHA-1 **完全一致**（小写十六进制）。
     重新打包后它会变，要重新算：
     ```powershell
     (Get-FileHash .\Mcoo-Lights-addition-26.19.0-resourcepack.zip -Algorithm SHA1).Hash.ToLower()
     ```
   - `require-resource-pack=true` 会踢掉拒绝资源包的玩家（保证所有人看到一致效果）；
     不想强制就设 `false`，但要公告让玩家自己装。

3. 重启服务器。玩家进服会收到资源包提示。

### 方式 B：玩家自己装

把 zip 给玩家，让他们放进：

```
.minecraft/resourcepacks/
```

然后在"选项 → 资源包"里启用。

## 3. 版本要求

| 文件 | 版本字段 |
|---|---|
| 资源包 | `pack_format 88`，min/max `[88,0]` |
| 数据包 | `pack_format 107`，min/max `[107,1]` |

服务器和客户端都要和测试时**同一个 Minecraft 版本**（26.2）。
版本不一致时：资源包可能被标记为不兼容；数据包会提示格式不匹配（仍可强制加载，但函数可能报错）。

## 4. 上线后自测清单

1. `/reload` 后，用普通纸 + 铁砧改名 `白色跑道边线灯`
2. 放进**平放在地面**的物品展示框（框朝上）
3. 下一个 tick：框消失，原地出现灯
4. 对着灯右键：灯消失，背包里回来纸 + 原展示框（普通框/发光框各自对应）
5. 贴在**墙上**的框放 `机动车信号灯`：变成两轴交替信号灯（外壳 1.0×0.375 + 红/黄/绿三色灯罩，四边距 1px 等宽；**20s 两相位**：Z 轴绿 7s + 黄闪 3s / X 轴红 10s，反之；贴墙、灯面朝外）
6. 贴在**墙上**的框放 `人行横道信号灯`：竖向双灯（上红下绿，外壳 0.375×0.6875、灯罩 0.25），与同朝向机动车灯同相；绿 7s + 绿闪 3s / 红 10s；回收返还纸 + 框
7. 贴在**墙上**的框放 `黄闪警示灯`：黑色外壳 + 单个黄灯头（0.375×0.375，四边距 1px），**1 秒一闪**（0.5s 亮 / 0.5s 灭）；回收返还纸 + 框
7. **天花板朝下**的框放同名纸：不转换，框和纸都还在
8. 换 `跑道端灯` 试一次四朝向：站在不同方向放，绿灯面朝你
9. 右键回收信号灯：拿回纸 + 对应框；相邻两格各一盏时，回收一盏另一盏完好

## 5. 注意事项

- **资源包覆盖的方块**：资源包（如果装）覆盖了 `minecraft:light`、`minecraft:barrier`、`minecraft:structure_void`、
  `minecraft:cave_air`、`minecraft:void_air` 的 blockstates。这几种方块在世界里本来就不可见，覆盖模型不影响正常玩法；
  数据包从 26.8.0 起已不再使用它们，所以和别的资源包冲突时**不装本资源包**即可。
- **不能和同类包混装**：两个机场灯包会抢同一批纸名与实体标签（`airport_lamp` 等），只能启用一个。
- **性能**：每 tick 只扫描"朝上且里面是纸"的展示框，正常服务器开销可以忽略。
- **灯不是方块**：不能挖、没碰撞、不发光。回收只能右键。
- 数据包/资源包版本号要一致（同一次构建产出），不要拿 26.7.0 的资源包配 26.19.0 的数据包。
