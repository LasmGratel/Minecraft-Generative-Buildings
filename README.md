# Generative Buildings

用 Python 将建筑照片、场地平面图和游戏截图转化为可步行参观的 Minecraft Java 版建筑。每个项目提供一个完整的结构方块 `.nbt` 文件，可直接导入支持大型结构的 **NeoForge 1.21.1** 存档。只想参观建筑时，无需安装 Python。

![冬季机库内景，中央停机区、两侧夹层与钢屋架](Hangar/预览/02-库内.jpg)

## 建筑目录

尺寸按 X × Y × Z 排列，地面 Y 为相对于结构原点的地面方块高度。

| 建筑与结构文件 | 尺寸 | 地面 Y | 预览与导览 |
| --- | --- | --- | --- |
| [沃尔夫斯堡大众汽车工厂](Wolfsburg-Kanalwerk/volkswagen_wolfsburg.nbt) | 218 × 77 × 178 | 4 | [运河沿岸全景](Wolfsburg-Kanalwerk/wolfsburg_preview.png) |
| [北安娜发电站](North-Anna-Power-Station/north_anna_power_station.nbt) | 224 × 60 × 190 | 5 | [全景](North-Anna-Power-Station/north_anna_preview.png) · [室内剖视](North-Anna-Power-Station/north_anna_interiors.png) · [导览](North-Anna-Power-Station/导入与参观.md) |
| [雅典卫城与现代街区](Acropolis-of-Athens/acropolis_of_athens.nbt) | 416 × 72 × 392 | 5 | [鸟瞰](Acropolis-of-Athens/acropolis_overview.png) · [编号地图](Acropolis-of-Athens/acropolis_visitor_map.png) · [导览](Acropolis-of-Athens/导入与参观.md) |
| [《War Thunder》冬季机库](Hangar/hangar.nbt) | 177 × 56 × 209 | 4 | [正门](Hangar/预览/01-外观.jpg) · [剖视](Hangar/预览/05-剖视.jpg) · [导览](Hangar/导入与参观.md) |

- **沃尔夫斯堡**沿运河布置厂房和烟囱，内部可参观装配车间、展厅、员工餐厅和宿舍。
- **北安娜**从湖边栈桥进入园区，可走访维护工坊、监控室和员工楼。发电设备为静态陈设。
- **雅典**以现代遗址为主体，串联卫城平台、南坡剧场、教堂和商铺。卫城平台位于相对 Y=43，放置时按街面高度对齐。
- **冬季机库**保留半开滑门、采光窗、屋架、维修夹层和节日装饰，中央场地留空，没有飞机或直升机模型。

## 导入存档

四个项目都使用原版、Yuushya 和 Rechiseled 方块。请在目标整合包中安装对应模组及其依赖，并确认加载工具支持表中的结构尺寸。文件采用 gzip 压缩的 Java 版结构模板，`DataVersion` 为 `3955`，无需解压或分片。

1. 备份存档，按表中占地和高度选择开阔区域。地基会覆盖原地形，结构中明确写入的空气也会清除已有方块。
2. 退出存档，将选中的 `.nbt` 文件放到该存档的 `generated/minecraft/structures/` 目录。也可以在游戏内先保存一个同名临时结构，退出存档后用下载的文件替换它。
3. 进入存档，将结构方块切换到加载模式。输入 `minecraft:` 加文件名主干，例如 `minecraft:hangar`。保持完整性为 `1.0`，首次放置建议不旋转、不镜像。
4. 让结构原点的 Y 坐标等于目标地面方块的 Y 坐标减去表中地面 Y。例如地面方块在 Y=64，机库原点就放在 Y=60。若结构方块放在地面上且自身位于 Y=65，竖向偏移填 `-5`。核对边界后加载。

默认朝向下，结构原点在西北底角，X 向东增加，Z 向南增加。预览根据方块网格离线渲染，模组家具、玻璃、光照和碰撞效果以游戏内为准。

## 从源码生成

以下命令在仓库根目录的 PowerShell 中执行。推荐使用 Python 3.12。NumPy 用于处理方块网格，Pillow 用于雅典地形和图片处理，nbtlib 用于独立读回校验。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install numpy pillow nbtlib
```

按需执行一个项目的命令。导出会覆盖该项目同名 NBT，并在其 `work/` 中写入配套网格和调色板。验证脚本依赖本次导出的中间文件，请先导出再验证。

```powershell
# 沃尔夫斯堡
python -X utf8 Wolfsburg-Kanalwerk/build.py
python -X utf8 Wolfsburg-Kanalwerk/verify.py

# 北安娜
python -X utf8 North-Anna-Power-Station/build/export.py
python -X utf8 North-Anna-Power-Station/build/verify.py
python -X utf8 North-Anna-Power-Station/build/work/walkthrough.py North-Anna-Power-Station/build/work --start 117 5 175 --targets North-Anna-Power-Station/build/work/points.json --strict

# 雅典卫城，--test 检查步行路线，--write 写入 NBT
python -X utf8 Acropolis-of-Athens/build/export.py --test --write
python -X utf8 Acropolis-of-Athens/build/verify.py

# 冬季机库，导出时自动检查步行路线
python -X utf8 Hangar/build/export.py
python -X utf8 Hangar/build/verify.py
python -X utf8 Hangar/build/work/audit.py
python -X utf8 Hangar/build/work/supports.py Hangar/build/work
```

校验脚本会将 NBT 与生成网格比对，检查尺寸、方块状态、重复坐标和告示牌。请保持 Python 断言开启。步行检查会模拟楼梯、门和头顶净空，无法覆盖所有模组碰撞体及游戏内方块更新。

### 重新生成预览

三维预览需要 ModernGL 和可用的 OpenGL 上下文。北安娜室内剖视和雅典参观地图使用 Windows 微软雅黑字体路径。先导出对应项目，再按需运行渲染脚本。

```powershell
python -m pip install moderngl

# 同时读取北安娜与沃尔夫斯堡的网格，并更新两张全景图
python -X utf8 North-Anna-Power-Station/build/render.py
python -X utf8 North-Anna-Power-Station/build/sections.py

python -X utf8 Acropolis-of-Athens/build/views.py
python -X utf8 Acropolis-of-Athens/build/visitor_map.py

python -X utf8 Hangar/build/views.py
```

## 目录与素材

- `Wolfsburg-Kanalwerk/` 存放独立建造的工厂和生成脚本。`Volkswagen-Wolfsburg/` 存放参考照片。`generators/`、`mc_builder/` 和 `output/` 属于较早的独立目录，和表中工厂使用不同的生成入口。
- 其他三个项目的生成脚本都位于各自的 `build/`。`work/registry/` 保存方块注册表，多个预览脚本共用 `Wolfsburg-Kanalwerk/work/materials/icon_rgb.json`。
- `icon-exports-x32/` 是可选的本地图标库，文件名格式为 `<modid>__<itemid>[__<metadata>][__<NBT>].png`。已有注册表和配色表足以重建这四个项目。重新选材或制作图集时可放入自己的图标导出。
- `.gitignore` 排除本地图标库、Python 依赖、网格缓存和临时试渲染，保留成品、源码、注册表和手工维护的参观点。新增项目时可参考 [AGENTS.md](AGENTS.md)。
