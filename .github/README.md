# 湖南生物机电职业技术学院

**东湖校区三维实景建模** · 长沙市芙蓉区

1.1.0 的[本轮工作总结](../HNBEMC-1.1.0/本轮工作总结.md)与[后续开发规划](../HNBEMC-1.1.0/后续开发规划.md)列出了完成范围、内检结果和待实测事项。文内的三维存档、图纸及检查报告随本地完整包提供。

**本地精修版 1.1.0** 更新了东南片区、图书馆、教学区、东西校门、路网、运动场和北弯道题词碑。完整交付包位于 `dist/HNBEMC-1.1.0.zip`，可编辑场景为 `blender/HNBEMC-1.1.0.blend`。解压后打开 `成果对照.html`，可查看相邻两版的 90 组对照、26 张场地详图、规划资料与复测点。分层地图支持检索楼栋、道路、设施、植株、标线与路面部件，查看照片交会、场地断面和模型平距。尚无独立现场检查点，不能认定为测绘验收合格。

[1.1.0 建模脚本](../HNBEMC-1.1.0/scripts/)　·　[场地数据](../HNBEMC-1.1.0/data/)　·　[版本定义](../HNBEMC-1.1.0/scripts/project_version.py)　·　[参考索引](../HNBEMC-1.1.0/references/index.json)

[下载已发布的 1.0.0 工程（ZIP，约 836 MiB）](https://github.com/QianQianLuLu1/HNBEMC/releases/download/1.0.0/HNBEMC-1.0.0.zip)　·　[1.0.0 校验文件](https://github.com/QianQianLuLu1/HNBEMC/releases/download/1.0.0/HNBEMC-1.0.0.zip.sha256)　·　[1.0.0 发布说明](https://github.com/QianQianLuLu1/HNBEMC/releases/tag/1.0.0)

![东湖校区鸟瞰](../HNBEMC-1.1.0/assets/views/01.webp)

本项目用 Blender 还原东湖校区的室外空间，从东门广场、图书馆和教学楼群延伸到田径场、生活区与东湖岸线。

**发布包 1.0.0** 收录三套可编辑工程、13 张 4K 效果图、校园总平面、离线对照图册和验收记录。浏览图册、编辑模型或完整复建时，请下载并解压上方的 `HNBEMC-1.0.0.zip`。

**Git 仓库** 在 `HNBEMC-1.0.0/` 下提供[建模脚本](../HNBEMC-1.0.0/scripts/)、[地理数据](../HNBEMC-1.0.0/data/)、[参考资料索引](../HNBEMC-1.0.0/references/index.json)、图册源码和五张预览图。原版和对照版是本地保留的两套历史工程。发布包已包含图册所需的对照图和机位数据。

## 浏览与编辑

进入解压后含有 `成果对照.html` 的工程目录。以下两项操作都无需另装 Python 依赖。

1. **查看图册**　双击 `成果对照.html`，可离线查看 60 组实拍与模型对照。本地 1.1.0 还可对比 17 个同站补充方向，切换两版模型、原片和特征点。
2. **编辑场景**　用 Blender 5.3 打开 `blender/` 目录中的工程。`01_校园白模.blend` 和 `02_建筑精修.blend` 适合快速查看建筑布局，另一份 `.blend` 是完整场景。

## 1.1.0 校园近景

| 东门广场 | 图书馆 |
| --- | --- |
| ![东门广场](../HNBEMC-1.1.0/assets/views/02.webp) | ![图书馆](../HNBEMC-1.1.0/assets/views/03.webp) |
| **田径场与生活区** | **东湖滨水** |
| ![田径场与生活区](../HNBEMC-1.1.0/assets/views/07.webp) | ![东湖滨水](../HNBEMC-1.1.0/assets/views/08.webp) |

## 校验与复建

在解压后的工程目录中打开 PowerShell。修改文件前，用 Python 3.12 按包内的 `文件校验.sha256` 核对文件。此步骤只用 Python 标准库。

```powershell
python -B -X utf8 scripts/package_release.py --verify
```

如需复建，准备好中文字体（黑体、楷体），将下面的 Blender 路径改为实际安装位置。示例先安装所用版本的[脚本依赖](../HNBEMC-1.1.0/requirements.txt)，检查随包工程并预览两个镜头，最后重建完整场景。

```powershell
$env:BLENDER_EXE = "D:\Blender\blender.exe"
python -m pip install --target .deps -r requirements.txt
python -B -X utf8 scripts/rebuild.py check
python -B -X utf8 scripts/rebuild.py preview --shots 2 7 --group 试调
python -B -X utf8 scripts/rebuild.py final
```

- `final` 在 `blender/` 下已有同名工程时另存带时间戳的版本。加 `--overwrite` 会替换标准存档。
- `check`、`preview` 和 `render` 默认读取随包的完整场景。要切换存档，请用 `--file` 指定路径。
- 检查与复建会更新 `reports/` 中的报告。示例预览写入 `reports/试调/`，正式渲染默认写入 `renders/`。同名图片会被覆盖，修改后原始校验值可能失效。完整流程见包内 `README.md`。

## 版本与文件名

项目采用 `主版本号.次版本号.修订号`。本地精修版与[已发布版](../HNBEMC-1.0.0/scripts/project_version.py)分别在各自的 `scripts/project_version.py` 中定义版本。请使用所选版本自带的打包和校验脚本。

历史版源码在 `HNBEMC-1.0.0/`，对应标准存档名为 `blender/HNBEMC-1.0.0.blend`。上方发布链接保留了首次发布时的压缩包和校验文件。该包内部的目录和存档沿用当时的文件名，请按包内说明使用。

## 使用范围与许可

模型用于校园室外空间展示。部分尺寸、标高和遮挡区域根据影像估算，不适用于施工、测绘或导航。

本项目原创建模脚本与工程文件采用 [GNU Affero General Public License v3.0（AGPL-3.0）](../LICENSE)。Copyright © 2026 宋博睿。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。使用相关数据时请保留署名和许可链接。校方实拍、全景、图样及其他参考材料仅用于建模核对，内嵌字体用于场景显示，相关权利归各自权利人。
