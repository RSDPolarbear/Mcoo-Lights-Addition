# STATUS — 原版灯光扩展 (Mcoo-Lights-addition) v26.1.0

更新时间：2026-11-24 17:40

## 已完成

- 地面展示框 + 命名纸 → 原地生成灯具；墙上/天花板不转换。
- 10 种灯：白色/黄色跑道边线灯、蓝色滑行道边线灯、白色/红色跑道中线灯、绿色滑行道中线灯、
  快速出口滑行道指示灯、跑道接地带灯、侧边短排灯、跑道端灯。
- 三种外形：立式 / 扁平 / 长条（端灯带柱脚 + 立柱 + 盖顶）。
- 灯体用不自发光的载体方块（barrier / structure_void / light[0]），底座不再发光；
  灯罩用 light 各级当模型索引 + `brightness{15,15}` 全亮。
- 端灯四朝向：4 套预旋转模型（灯体复用 r0/r1 两套）+ `shade:false`，按最近玩家朝向选择。
- 右键回收：还对应名字的纸 + 原类型展示框；锚定被点中的 interaction，并排灯不会误删。
- interaction 点击箱 0.5×0.5。

## 已修复的问题

- `convert_now` 少花括号 → 函数加载失败（"放纸没反应"）。
- advancement 条件字段名：26.2 用 `entity_type`（不是 `type`）。
- 回收半径过大误删邻居 → 改为 interaction 锚点 + 0.2 格。
- 端灯朝向四元数不生效 → 改预旋转模型。
- 底座亮度：载体 `light[level]` 的自发光被算进亮度 → 灯体换非自发光载体；同时端灯 `shade:false` 消除面朝向差异。

## 模型档位占用

- 灯罩（light level）：1,2,3,4,6,7,9,10,11,12,13,14,15；空闲 5、8。
- 灯体：barrier(2 态)、structure_void、light[0]。

## 设计约定

- 灯罩尺寸：进近灯光用 4×4 大灯罩（空中识别），跑道面/地面灯具用 2×2 小灯罩。

## 待办

- 跑道端灯比例（底座长度/宽度、灯罩大小与间距）——用户之后单独给。
- PAPI（最后做）。
- 可能还要加更多灯型（需先解决档位容量）。

## 文件

- 工程：`<项目根目录>\`
- 资源包：`dist\Mcoo-Lights-addition-26.1.0-resourcepack.zip`
- 数据包：`dist\Mcoo-Lights-addition-26.1.0-datapack.zip`
- 测试服：`<测试服目录>`（`world-clean`，端口 25566，RCON 25575/test）
- 客户端资源包：`<客户端目录>\resourcepacks\Mcoo-Lights-addition-26.1.0-resourcepack.zip`
