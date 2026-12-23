# 可拆解双锅炉半自动意式咖啡机

这是一份用于产品建模、机械装配与反向拆解评测的 **Blender 4.5.18 LTS** 纯原生工程。打开 [主工程](gt_espresso_machine.blend) 即可编辑外壳、双锅炉水路、冲煮组件和控制机构。工程使用公制尺度，1 BU = 1 m，无付费插件、无外链、零缺失资源。

![正面三四分视图，展示拉丝机身、双针表、胡桃木手柄与接水盘](previews/hero_front.png)

**[观看 5 秒机械展示](previews/espresso_kinematics_120f.mp4)** · [结构规格与四道评测题](GT_SPEC_AND_TASKS.md) · [来源与授权](LICENSE_AND_PROVENANCE.md) · [独立原创声明](UNIQUENESS_MANIFEST.md)

## 先看装配，再看动作

五个产品集合包含 61 个独立网格对象、12 种程序化 PBR 材质和 80 个未应用的原生修改器。铰链豆仓盖/检修盖、接水盘、冲煮手柄和蒸汽棒由五个局部空间限位控制。

- **特性速览**：**Animation**：是（F1–F120，24 fps 原生关键帧）｜**Rig**：是（空对象枢轴机械限位绑定，无 Armature 骨骼）｜**Simulation**：否｜**Geometry Nodes**：否。
- **实测环境**：Blender `4.5.18 LTS`（内置 Python `3.11.15`）、Python `3.12`、FFmpeg `9.0.2`。

播放 F1–F120，或在时间线上直接定位以下姿态。

| 帧 | 观察重点 |
| --- | --- |
| F1 | 整机闭合，手柄锁紧，蒸汽棒收拢 |
| F40 | 铰链豆仓盖/检修盖打开 80°，蒸汽棒外摆，可见后铰轴、干燥储豆盒与水箱提手 |
| F59 | 接水盘伸出 110 mm，手柄已解锁，俯视格栅和导轨 |
| F80 | 低角度观察卡口、分水网与已下移 58 mm 的手柄 |
| F85 | 全景下四组机构共同保持展开 |
| F120 | 回到初始姿态 |

## 交付内容

| 路径 | 内容 |
| --- | --- |
| [gt_espresso_machine.blend](gt_espresso_machine.blend) | 可编辑装配、材质节点、原生动画、双机位和摄影棚 |
| [assets/](assets/README.md) | 资源随附与 Pack 说明，当前无外部素材 |
| [previews/](previews/) | 四张 1080p 静态图、一张 3840 × 2160 六视图拼图、一段 1080p MP4 |
| [scripts/build_espresso_machine.py](scripts/build_espresso_machine.py) 与 [scripts/espresso/](scripts/espresso/) | 从空场景构建的入口和分系统源代码 |
| [scripts/verify_gt_product.py](scripts/verify_gt_product.py) | 完整性、可编辑性、结构复杂度与运动学验收，含五个故障注入选项 |
| [scripts/render_6views.py](scripts/render_6views.py) | 六个正交视角、四张产品静态图和背板开孔检查 |
| [scripts/render_animation.py](scripts/render_animation.py) 与 [scripts/media.py](scripts/media.py) | 逐帧渲染、拼图、视频编码及流参数复核 |
| [scripts/make_review_sheets.py](scripts/make_review_sheets.py) | 从成片解码生成联系表、关键帧与局部特写 |
| [scripts/audit_docs.py](scripts/audit_docs.py) | 审核四份文档的必要声明及 Git 可见文本 |
| [GT_SPEC_AND_TASKS.md](GT_SPEC_AND_TASKS.md) | 完整清单、实测结果、拆题条件和验题命令 |
| [LICENSE_AND_PROVENANCE.md](LICENSE_AND_PROVENANCE.md) 与 [UNIQUENESS_MANIFEST.md](UNIQUENESS_MANIFEST.md) | 原创溯源、第三方资产清单、书面授权与系列独立性 |
| [README.md](README.md) 与 [AGENTS.md](AGENTS.md) | 使用入口与工程维护约定 |

## 干净模式复现

以下命令在仓库根目录运行。使用 Blender 4.5.18 LTS 的 `blender` 命令。文档审计需要 Git 和 Python，媒体处理需要支持 `libx264` 与 `-fps_mode passthrough` 的 FFmpeg 及对应的 `ffprobe`。可通过 `FFMPEG` 和 `FFPROBE` 环境变量指定媒体工具。渲染脚本依次尝试 OptiX、CUDA 和 CPU。

**只复验交付文件时，从下一节开始。** 重建会写入同名主工程，渲染会更新同名预览。需要保留原件时，请在独立工作副本中执行这些写入操作。每条 Blender 命令均启动独立的后台进程。

### 直接验收主工程

全量模式按四个维度顺序执行，任何断言失败均返回非零退出码。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend -P scripts/verify_gt_product.py
```

也可以单独运行各维度。运动学检查会在 `work/qa/v03/` 生成 `motion_report.json`，记录逐帧姿态、构图、净空和碰撞结果。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend -P scripts/verify_gt_product.py -- --check-integrity
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend -P scripts/verify_gt_product.py -- --check-editability
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend -P scripts/verify_gt_product.py -- --check-complexity
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend -P scripts/verify_gt_product.py -- --check-kinematics
```

### 从源代码重建

以下 PowerShell 命令在构建完成后把文件浏览器目录设为工程相对目录，并关闭渲染元数据中的源文件名。重建后重新运行上面的全量验收。

```powershell
$prepare = @'
import bpy
for screen in bpy.data.screens:
    for area in screen.areas:
        for space in area.spaces:
            if space.type == 'FILE_BROWSER' and space.params:
                space.params.directory = b'//'
bpy.context.scene.render.use_stamp_filename = False
bpy.context.preferences.filepaths.save_version = 0
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
'@
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -P scripts/build_espresso_machine.py --python-expr $prepare
```

### 六视图、开孔遮罩与四张 1080p 静态图

第一条命令隔离背板，以透明度检查槽孔、槽间实体及水位窗。第二条命令以 256 spp 设置依次渲染六个正交视角，拼合审查图，再生成正面、背面、开盖和分解图。剖视与分解只在渲染进程内改变装配状态。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr "import bpy; bpy.context.scene.render.use_stamp_filename=False" -P scripts/render_6views.py -- --check-cutters
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr "import bpy; bpy.context.scene.render.use_stamp_filename=False" -P scripts/render_6views.py -- --final
```

### 动画渲染、编码与审片

动画脚本按 64 spp 设置渲染 120 帧至 `work/frames/v03/`，自动编码 H.264 并复核临时视频，合格后更新正式 MP4。联系表从该 MP4 解码，涵盖所有帧。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr "import bpy; bpy.context.scene.render.use_stamp_filename=False" -P scripts/render_animation.py -- --samples 64 --res 1920x1080
ffprobe -v error -count_frames -show_streams -show_format -of json previews/espresso_kinematics_120f.mp4
python scripts/make_review_sheets.py --lite-dir work/qa/v03_lite
```

若已有完整的 `0001.png` 至 `0120.png` 序列，可单独复现编码。以下命令将结果写入工作目录，保留正式预览。

```sh
ffmpeg -v error -framerate 24 -start_number 1 -i work/frames/v03/%04d.png -frames:v 120 -fps_mode passthrough -an -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart work/frames/v03/review.mp4
ffprobe -v error -count_frames -show_streams -show_format -of json work/frames/v03/review.mp4
```

### 文档与交付范围

```sh
python scripts/audit_docs.py
git status --short
git ls-files --cached --others --exclude-standard
```

审计覆盖 Git 可见路径及文本内容。主工程的文件浏览器目录、PNG 文本块和 MP4 标签需单独核查。工作目录、日志、交接草稿和自动备份不属于交付内容。

## 预览图集

[正面主图](previews/hero_front.png)位于页首。其余四图可按下列顺序核对外壳、内部水路和拆装关系。

### 背板散热与水位观察窗

![两列贯穿式散热槽与中央水位刻度](previews/rear_vents.png)

### 开盖与内部水路

![移出水箱后的双锅炉、机架支撑、泵和铜管](previews/open_interior_cutaway.png)

### 分解装配

![独立外壳、机架、冲煮组件、水箱及接水盘的分解视图](previews/exploded_assembly.png)

### 六视图审查

![上排为正、背、左视图，下排为右、顶、后三四分视图](previews/six_view_audit.png)
