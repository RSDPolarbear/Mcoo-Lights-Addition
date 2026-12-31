# 2027-01-01 — 模组 logo 与 HiOre 菜单图标（客户端 27.1.4）

## 1. 需求

用户提供 `C:\Users\Lenovo\Downloads\05 Mcoo Lights Client.svg`：

- 模组 logo 换成该 SVG；
- HiOre 跨模组切换菜单里 `Mcoo Lights` 前的三条杠（`OreIcons.MENU`）也换成该 logo。

只改客户端品牌资源与 HiOre 注册图标；面板布局、协议、渲染、复制器、数据包均不变。

## 2. 实现

- 源 SVG：`client/src/main/resources/assets/mcoo_lights/icon.svg`（原始文件保留，1024×1024、
  `#0F111A` 背景、米白灯环与橙色扇区）。
- 用 Edge headless 将 SVG 渲染为 1024×1024 PNG，再用 Pillow LANCZOS 生成
  **128×128 RGBA** `assets/mcoo_lights/icon.png`（Fabric/PCL 模组图标路径）。
- 同一 PNG 复制到 `assets/mcoo_lights/textures/gui/icon.png`，供 HiOre GUI 纹理绘制。
- `fabric.mod.json` 新增 `"icon": "assets/mcoo_lights/icon.png"`。
- `HiOreModSwitcher` 注册 `HiOreScreenRegistry.Entry` 时把 `OreIcons.MENU` 改为 `null`，
  第四参 `textureIconId` 设为 `"mcoo_lights:textures/gui/icon.png"`；HiOre 菜单行因此优先画新 logo，
  不再画三条杠。未修改 HiOre/MFS 任何文件。

预览：

![Mcoo Lights Client logo](2027-01-01-lights-logo.png)

## 3. 构建与产物

- `hioreValidateVue: OK (2 files)`；`gradle build --no-daemon` 通过。
- 产物：`client/build/libs/mcoo-lights-client-27.1.4+mc26.2.jar`
  - 163131 字节
  - SHA-1 `7aab215cd06f081837b944a1edc3e796b4ed6dcd`
  - SHA-256 `f3d29db2571f1753c35869637001f7a796125b5cc1821315126e781ce47b6fbd`
  - jar 含 `assets/mcoo_lights/icon.png`、`assets/mcoo_lights/icon.svg`、
    `assets/mcoo_lights/textures/gui/icon.png`；`fabric.mod.json` 版本为 `27.1.4+mc26.2`，
    `icon` 指向 `assets/mcoo_lights/icon.png`。
  - jar 内 `dev/hiore/`、`.vue`、`.cjs`、`node_modules` 均为 0。

## 4. 实机验证

- 隔离 profile 临时加载 MFS 的依赖（仅用于打开含“切换模组”按钮的 MFS 简单面板），
  按 `I` 打开 MFS 面板，点击「切换模组」打开 HiOre 抽屉：

  ![HiOre 切换菜单中的新 logo](2027-01-01-lights-logo-hiore-drawer.png)

  - `Mcoo Lights` 条目前显示新 logo（米白圆环 + 橙色扇区），不再是三条杠；
  - `Mcoo Flight Simulator` 条目显示其原有图标，未受影响；
  - 启动日志 `Mcoo Lights Client 已加载`，无 Mixin / 资源加载异常（仅离线测试账号的 Realms 401）。
- 测试后已移除临时复制的 MFS / architectury / Kotlin / YACL jar 与测试生成的
  `config/yacl.json5`、`config/elytra_flight_simulator.json`；隔离 profile 恢复为
  MLA + Fabric API + HiOre。测试服与客户端均已停止。
- 主 PCL 实例 `mods` 已删除旧 27.1.3 jar，替换为
  `[墨客小筑]mcoo-lights-client-27.1.4+mc26.2.jar`（163131 字节，SHA-1
  `7aab215cd06f081837b944a1edc3e796b4ed6dcd`，与构建产物一致）。

## 5. 结论

通过（本地构建，未推送 / 未打 tag / 未发 Release）。数据包 26.46.0 未变，旧 27.1.3 客户端已由
27.1.4 取代。`fabric.mod.json` 已带标准 `icon`；HiOre 抽屉图标走公开 `textureIconId`，不依赖
HiOre 私有实现。
