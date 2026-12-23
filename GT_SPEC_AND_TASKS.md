# 双锅炉半自动意式咖啡机 · 工程规格与反向拆解评测

[工程与复现入口](README.md) · [产品清单](#产品清单) · [材质与修改器](#材质与修改器) · [机构与时序](#机构与时序) · [验收实测](#验收实测) · [反向拆解评测题](#反向拆解评测题)

## 工程基准

本工程保留可拆装的机身、两只锅炉、泵与分配管路、冲煮头及手柄、仪表、水箱、接水盘和蒸汽机构。可直接编辑零件、程序化材质、原生修改器、局部空间约束和动作曲线。开盖检修图和分解图由同一装配派生，主工程以 F1 闭合姿态打开。

| 项目 | 交付基准 |
| --- | --- |
| 文件与运行环境 | [gt_espresso_machine.blend](gt_espresso_machine.blend) · Blender 4.5.18 LTS · 构建标识 `4b433dc91dcc`（内置 Python 3.11.15；文档审计 Python 3.12；媒体编码 FFmpeg 9.0.2） |
| 单位与方向 | 公制，1 BU = 1 m，界面以毫米显示。X 向右、−Y 朝机身正前方、Z 向上，支承地面为 Z = 0 |
| F1 实测外包尺寸 | X × Y × Z = **321.64 × 397.34 × 384.35 mm**，含手柄、机脚及突出件 |
| 产品几何 | 5 个产品集合，61 个独立网格数据块，F1 经修改器求值共 **277,093 个多边形面** |
| 可编辑结构 | 12 种产品 PBR 材质，80 个未应用修改器，4 组机械机构，5 个 `LOCAL` 限位 |
| 动画 / Rig / Simulation / Geometry Nodes | **动画（Animation）**：是（F1–F120，24 fps 原生关键帧）<br>**Rig**：是（机械空对象枢轴 + 5 个 `LOCAL` 限位约束，不含骨骼 Armature）<br>**Simulation**：否（未启用物理仿真缓存）<br>**Geometry Nodes**：否（全部结构采用原生网格与 80 个未应用修改器） |
| 时间与画幅 | F1–F120，24 fps，5 s，1920 × 1080，100% 输出，方形像素 |
| 渲染 | Cycles，AgX。主工程保存的采样值为 48，成片脚本将静态图和动画的采样上限分别设为 256 和 64，启用自适应采样 |

工程为纯原生构建，零付费插件。干净启动检查得到 `missing_files == []`、`bpy.data.libraries == []`（按列表表示）。本版图像、字体、影片、声音、缓存文件和链接库的数据块计数均为 0。产品材质使用节点，活动材质输出的 Surface 已连接，无图像纹理节点。[资源目录](assets/README.md)仅含说明。若后续引入外部图片或贴图，须将源文件放入 `assets/` 并执行 **Pack Resources** 打包进主工程，保存后在独立副本中检查打包状态和资源完整性。

## 产品清单

以下按顶层产品集合的**直接成员**计数，保留原生对象名以便检索。行内各对象均有独立网格数据块。镜像、阵列和同一对象内的多个几何片段不重复计件。

| 产品集合 | 数量 | 按装配功能分组的对象 |
| --- | ---: | --- |
| `01_Chassis_InnerOuter` | 19 | **底座与侧架**　`BasePan`、`RubberFeet`、`SideSkin_L`、`SideSkin_R`、`InnerFrame`<br>**外覆与隔热**　`RearVentPanel`、`FrontFascia`、`Splashback`、`CupWarmerDeck`、`HeatShield`<br>**锅炉与测温**　`Boiler_Brew`、`Boiler_Steam`、`Probe_Brew`、`Probe_Steam`<br>**供水与管路**　`PumpAssembly`、`FeedManifold`、`Pipe_Brew`、`Pipe_Steam`、`Pipe_HotWater` |
| `02_BrewGroup_Portafilter` | 11 | **冲煮头**　`GroupHead`、`BayonetCollar`、`ShowerScreen`、`GroupGasket`<br>**滤杯与导流**　`PF_Body`、`PF_Basket58`、`PF_SpoutUnion`、`PF_DualSpout`<br>**握柄**　`PF_Ferrule`、`PF_WalnutGrip`、`PF_EndCap` |
| `03_Controls_Gauge` | 13 | **双针仪表**　`GaugeCase`、`GaugeDualDial`、`GaugeGlass`、`Needle_Brew`、`Needle_Steam`<br>**温控**　`PID_Module`、`PID_Digits`、`PID_Plus`、`PID_Minus`<br>**操作件**　`PowerToggle`、`BrewLever`、`SteamKnob`、`HotWaterKnob` |
| `04_WaterTank_DripTray` | 12 | **储水**　`WaterTank`、`TankHandle`、`TankLevelScale`、`TankCover`<br>**铰链豆仓盖 / 检修与储豆**　`ServiceLid`（后铰豆仓盖 / 检修盖）、`LidHingePin`、`LidDamper`、`DryBeanBin`（独立干燥储豆盒）<br>**接水与导向**　`DripTrayBasin`、`GrateFrame`、`GrateSlats`、`TrayRails` |
| `05_Steam_HotWater` | 6 | **球接与蒸汽组件**　`SteamSocket`、`SteamBall`、`SteamTube`、`SteamSleeve`、`SteamTip`<br>**热水出口**　`HotWaterSpout` |

### 辅助集合

全场景共 **88** 个对象。除上述产品外，另有 8 个网格刀具、9 个空对象、1 个棚景网格、7 盏灯和 2 台相机。刀具保留在线框显示方式，隐藏且禁止选择和渲染，仍参与布尔求值。

| 集合 | 对象与作用 |
| --- | --- |
| `00_Studio_Camera_Lights` | `StudioFloor`、`Camera_A`、`Camera_B`，以及 `Key`、`Soft return`、`Hairline`、`Silver edge`、`Top silk`、`Under group`、`Screen return` |
| `AUX_1_Cutters` | `CUT_Louvres`、`CUT_Sight`、`CUT_Feedthroughs`、`CUT_Inlet` 用于通风、水位窗、管路过孔及进水孔 |
| `AUX_2_Cutters` | `CUT_Bayonet`、`CUT_Distribution`、`CUT_SpoutPorts` 用于卡口、分水网与双导流座 |
| `AUX_5_Cutters` | `CUT_Jets` 用于蒸汽喷孔 |
| `AUX_2_Rig` | `PortafilterMount` → `PF_Drop` → `PF_Twist` |
| `AUX_4_Rig` | `LidAxisBase` → `LidPivot`，`TrayAxisBase` → `TraySlide` |
| `AUX_5_Rig` | `SteamSocketBase` → `SteamBallPivot` |

## 材质与修改器

### 12 种产品程序化 PBR 材质

金属度与粗糙度取自 Principled BSDF 输入。表中 `Satin` 粗糙度为节点映射端点，其余为常量。摄影棚地面另用 `Studio sweep`，仅统计产品材质时排除该项。

| 材质 | 金属度 | 粗糙度 | 实现与典型用途 |
| --- | ---: | ---: | --- |
| `Satin` | 1 | 0.240–0.445 | 物体属性 `vertical_grain` 控制拉丝方向，各向异性 0.42。侧皮竖纹，前板横纹 |
| `Chrome` | 1 | 0.160 | 低粗糙度金属，用于冲煮头、导流座、双嘴、旋钮端盖与蒸汽管 |
| `Graphite` | 0.34 | 0.330 | 噪声微凹凸，覆盖底座、内架、背板、隔热板和泵体 |
| `Walnut` | 0 | 0.370 | `Wood stock` 坐标驱动噪声、年轮波纹和色带，用于握柄、拨杆及旋钮 |
| `Silicone` | 0 | 0.520 | 低光泽微纹理，用于机脚、冲煮密封圈与防烫套 |
| `PMMA` | 0 | 0.088 | 透射权重 1，折射率 1.49，用于水箱 |
| `Crystal` | 0 | 0.038 | 折射率 1.51，与透明着色器混合，保留表镜反光和刻度可读性 |
| `Copper` | 1 | 0.250 | 铜色基底与微凹凸，用于两只锅炉、分配器和三路管线 |
| `Brass` | 1 | 0.240 | 暖色金属，用于锅炉束环、六角接头、探针及管件 |
| `Enamel` | 0 | 0.315 | 读取面角颜色属性 `Vitreous ink`，用于表盘色区、指针、刻度及按键标记 |
| `Amber` | 0 | 0.290 | 发光强度 3.8，用于七段数字 `93.0` 与电源指示灯 |
| `Smoke` | 0.16 | 0.135 | 涂层权重 0.43，用于 PID 深色显示窗 |

### 80 个未应用的原生修改器

| 类型 | 数量 | 分布与作用 |
| --- | ---: | --- |
| `BEVEL` | 59 | 除 `GaugeDualDial` 和 `SteamBall` 外的产品对象均保留倒角 |
| `SOLIDIFY` | 8 | 底盘、两侧皮、背板、前面板、防溅板、隔热板及水箱 |
| `BOOLEAN` | 8 | 背板两处，前面板、隔热板、卡口、分水网、导流座及蒸汽头各一处，均为 `EXACT` 差集 |
| `MIRROR` | 4 | 机脚、内架、双导流嘴、接水盘导轨 |
| `ARRAY` | 1 | `GrateSlats` 沿 X 轴排列 32 根格条，步距 8 mm |

五类合计 80，均开启视口与渲染求值。辅助刀具 `CUT_Louvres` 自身另有一个 13 项阵列，故连同辅助对象统计时为 81 个修改器。下列栈按自上而下的求值顺序列出。

| 对象 | 修改器栈 |
| --- | --- |
| `RearVentPanel` | SOLIDIFY 1.2 mm → BOOLEAN `CUT_Louvres` → BOOLEAN `CUT_Sight` → BEVEL 0.21 mm |
| `FrontFascia` | SOLIDIFY 1.6 mm → BOOLEAN `CUT_Feedthroughs` → BEVEL 0.34 mm |
| `ShowerScreen` | BOOLEAN `CUT_Distribution` → BEVEL 0.085 mm |
| `PF_SpoutUnion` | BOOLEAN `CUT_SpoutPorts` → BEVEL 0.14 mm |
| `PF_DualSpout` | BEVEL 0.12 mm → MIRROR X，左右弯管从独立连接座的两孔引出 |
| `GrateSlats` | BEVEL 0.63 mm → ARRAY，导轨留在机架上 |

### 壁厚与孔位实测

F1 在求值网格上从测点两侧相向发射射线，计算两次命中位置之间的距离。每处厚度与标称值的绝对误差须小于 0.09 mm。

| 部件 | 测量轴 | 实测厚度（mm） |
| --- | :---: | ---: |
| `SideSkin_L` | X | 1.5 |
| `SideSkin_R` | X | 1.5 |
| `RearVentPanel` | Y | 1.2 |
| `Splashback` | Y | 1.5 |
| `FrontFascia` | Y | 1.6 |
| `WaterTank` | Y | 2.6 |
| `DripTrayBasin` | Z | 1.5 |

接水盘由内外截面直接构造。底盘和隔热板的 SOLIDIFY 设定值分别为 2.0 和 1.3 mm，未列入上述七处射线测厚。

- **背板**有两列各 13 条贯穿散热槽。X = ±121 mm，首行 Z = 79 mm，行距 16 mm。每槽横向取三个通孔样点，再检查槽间实体和中央水位窗。独立遮罩渲染核实 26 个槽位透明、26 个实体样点不透明、水位窗贯通。
- **分水网**以 (0, −30) mm 为平面中心，六圈半径依次为 4、8、12、16、20、24 mm，每圈有 6、12、18、24、30、36 个孔。共 **126 个孔位**射线穿透，中心仍为实体。
- **双导流座**在 X = ±5.05 mm 的座孔和 X = ±19 mm 的出口分别取样。中央隔壁位于 Z = 180 mm，中心命中位置允许偏差小于 0.01 mm。

## 机构与时序

约束作用于空对象，均为 `LOCAL` 空间、影响权重 1、启用状态。未列出的轴上下限均为 0。角度以度表示，位移以毫米表示。表中的峰值指动画实际行程，机械限位留有余量。

| 机构 | 控制对象与约束 | 局部限位 | 动画峰值 | 起动 → 到位 → 开始复位 → 归零 |
| --- | --- | --- | --- | --- |
| 铰链豆仓盖 / 检修盖 | `LidPivot` · `LIMIT_ROTATION` | X 0° 至 85° | X 80° | F5 → F34 → F97 → F116 |
| 接水盘 | `TraySlide` · `LIMIT_LOCATION` | Y 0 至 120 | Y 110 | F44 → F59 → F90 → F112 |
| 手柄旋锁 | `PF_Twist` · `LIMIT_ROTATION` | Z 0° 至 34° | Z 32° | F44 → F56 → F102 → F114 |
| 手柄升降 | `PF_Drop` · `LIMIT_LOCATION` | Z −60 至 0 | Z −58 | F57 → F73 → F89 → F101 |
| 蒸汽棒球接 | `SteamBallPivot` · `LIMIT_ROTATION` | X −16° 至 0°，Y 0° 至 28° | X −14°，Y 25° | F14 → F36 → F99 → F115 |

各动作另在 F1 与 F120 写入零值，采用 Bézier 插值和自动钳制手柄。托盘基轴绕 Z 反转 180°，局部 +Y 对应整机前方。上盖带动 `ServiceLid`，托盘带动盆体、格框和格条。手柄的旋锁控制器挂在升降控制器下，导流座刀具与手柄一起转动。蒸汽球、管、隔热套、喷头和喷孔刀具跟随球心。

### 四个实测姿态

数值来自求值后的局部变换矩阵，按验收日志保留至 0.001，零位统一记为 0。为便于阅读，下移量取局部 Z 位移的相反数。

| 帧 | 相机 | 上盖 X（°） | 盘行程（mm） | 旋锁 Z（°） | 下移（mm） | 蒸汽 X（°） | 蒸汽 Y（°） |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| F1 | A | 0 | 0 | 0 | 0 | 0 | 0 |
| F40 | A | 80 | 0 | 0 | 0 | −14 | 25 |
| F80 | B | 80 | 110 | 32 | 58 | −14 | 25 |
| F120 | A | 0 | 0 | 0 | 0 | 0 | 0 |

手柄下移量大于 0.001 mm 时，旋锁角与 32° 的偏差必须小于 0.01°。回程先抬升后回锁。F83–F89 七帧共同保持展开，各通道相对 F80 目标的误差小于 0.01° 或 0.01 mm。

### 碰撞与轴向净空

F1 对固定装配和同父级对象检查配合面及插接深度，记录 **29 处允许接触、0 处异常接触**。随后逐帧检查直接父级不同的产品对象对。每帧 765 对，120 帧共 91,800 次配对检查，先用包围盒排除分离对象，再对候选对象做网格 BVH 相交检测。120 帧的 `collisions` 列表均为空。

下表为各对零件在指定世界轴上的包围范围间隔，取全部整数帧的最小值。每项均须大于 0.12 mm。此项测量只描述相应轴向，不代表任意方向上的曲面最短距离。

| 对象对 | 轴 | 最小净空（mm） | 首次达到该记录值 |
| --- | :---: | ---: | ---: |
| `PF_DualSpout` 与 `GrateFrame` | Z | 51.0000 | F73 |
| `SteamTip` 与 `GrateFrame` | Z | 30.0000 | F1 |
| `ServiceLid` 与 `CupWarmerDeck` | Y | 2.2905 | F115 |
| `PF_Basket58` 与 `ShowerScreen` | Z | 1.0129 | F1 |
| `DripTrayBasin` 与 `Splashback` | Y | 5.5000 | F1 |

### 双机位构图

`Camera_A` 覆盖 F1–F43 和 F83–F120，`Camera_B` 覆盖 F44–F82。B 机位先从上方观察接水盘拉出，再下移展示手柄脱离和分水网。验收脚本将产品顶点投影至 1920 × 1080 画幅，按对应边长归一化画边余量。

| 指标 | 实测 | 通过条件 |
| --- | ---: | ---: |
| A 机位最小画边余量 | 5.431%，F90 接水盘 | ≥ 2.5% |
| B 机位最小画边余量 | 5.166%，F66 上盖 | ≥ 5% |
| B 机位前面板顶部余量 | 75.86 px | ≥ 64.8 px |
| B 机位压力表壳顶部余量 | 177.60 px | ≥ 64.8 px |
| B 机位 PID 模块顶部余量 | 172.10 px | ≥ 64.8 px |
| B 机位 PID 数字顶部余量 | 191.16 px | ≥ 64.8 px |
| F44 至 F59 接水盘底边投影位移 | 115.4 px | > 65 px |

B 机位还逐帧检查四个面板部件的投影顶部坐标，一阶差分绝对值须小于 28 px，二阶差分绝对值须小于 9 px。F44–F59 的格条投影高度须大于 100 px。

## 预览与视频流

下表为交付文件实测字节数。四张静态图及拼图的六张源图均记录 256 spp，动画的 120 张源帧均记录 64 spp。六视图由六张 1280 × 1015 正交图按三列两行拼合，另含标签区。

| 相对路径 | 像素尺寸 | 字节数 | 观察内容 |
| --- | --- | ---: | --- |
| [previews/hero_front.png](previews/hero_front.png) | 1920 × 1080 | 2,000,952 | 闭合整机、仪表与手柄 |
| [previews/rear_vents.png](previews/rear_vents.png) | 1920 × 1080 | 1,812,551 | 后铰轴、两列槽孔与水位窗 |
| [previews/open_interior_cutaway.png](previews/open_interior_cutaway.png) | 1920 × 1080 | 1,977,778 | F40 临时隐藏右侧皮、背板与隔热板，水箱移至地面，保留内架和双锅炉 |
| [previews/exploded_assembly.png](previews/exploded_assembly.png) | 1920 × 1080 | 1,976,139 | 按装配关系展开外覆层、冲煮头、内部件和底座 |
| [previews/six_view_audit.png](previews/six_view_audit.png) | 3840 × 2160 | 4,724,200 | 正、背、左、右、顶、后三四分 |
| [previews/espresso_kinematics_120f.mp4](previews/espresso_kinematics_120f.mp4) | 1920 × 1080 | 3,947,939 | 120 帧双机位机械展示，约 3.95 MB |

六张正交源图分别通过曝光检查。按三通道最小值 ≥ 0.999 和 ≥ 0.97 两个阈值统计，六图的两项占比在脚本报告精度下均为 0.0%。

```sh
ffprobe -v error -count_frames -show_streams -show_format -of json previews/espresso_kinematics_120f.mp4
```

| 探测项 | 实测值 |
| --- | --- |
| 容器与流 | MP4，单视频流，无音频流。H.264 / AVC，`avc1`，High，`level=50` |
| 画面 | 1920 × 1080，逐行，`yuv420p`，8 bit，像素宽高比 1∶1，显示宽高比 16∶9 |
| 时基与帧率 | `time_base=1/12288`，`r_frame_rate=24/1`，`avg_frame_rate=24/1` |
| 时长与帧数 | `start_time=0.000000`，`duration=5.000000`，`nb_frames=120`，`nb_read_frames=120` |
| 码率 | 视频流 6,312,984 bit/s，容器总计 6,316,702 bit/s |

全片解码成功。逐帧显示时间戳间隔为 512 个时基单位，关键帧在 F1、F44、F83，与机位切换相符。六张解码联系表每张覆盖连续 20 帧，另以铰轴、表盘、格栅、面板、卡口和共同展开姿态的局部图复核。

## 验收实测

在仓库根目录执行全量命令。分项命令和从源代码重建、渲染、编码的步骤见 [README](README.md)。`--python-exit-code 1` 保证脚本异常能传给调用进程。验证脚本独立读取已保存的装配。

```sh
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend -P scripts/verify_gt_product.py
```

### 五项正向测试

| 模式 | exit | 日志摘要 |
| --- | ---: | --- |
| 全量，无分项参数 | 0 | 四个维度依次完成，运动报告包含 120 帧 |
| `--check-integrity` | 0 | `integrity OK missing_files=[] libraries=[]`，版本、单位、时间线、相机切换和节点输出通过 |
| `--check-editability` | 0 | 五类修改器共 80 个，约束类型、局部范围、动作和父子挂接通过 |
| `--check-complexity` | 0 | 集合成员 19 / 11 / 13 / 12 / 6，61 个独立网格，12 种材质，277,093 面。流形边、绕向、正体积、壁厚与开孔通过 |
| `--check-kinematics` | 0 | 765 对/帧，帧间单调性、卡口顺序、展开保持、轴向净空和机位构图通过 |

验收基准与最低门槛分开使用。复杂度脚本对 F1 外包尺寸按 (320, 400, 380) mm 逐轴检查，偏差须小于 5 mm，最低点距地面须小于 0.02 mm。可编辑性脚本要求五类修改器齐全且总计至少 45 个，交付文件实测为 80 个。全量及运动学模式会生成逐帧报告。独立重建副本通过全量检查，运动报告与参考文件逐项一致。

### 五项负例

在全量命令末尾追加 `-- --negative` 及下表中的选项值，每个负例单独启动一次。故障只注入当前进程。下列退出码均为捕获故障时的实测值。

| 选项值 | 注入故障 | 检出的断言 | exit |
| --- | --- | --- | ---: |
| `fps` | 帧率改为 25 fps | `timeline` | 1 |
| `constraint` | 移除手柄升降限位 | `PF_Drop constraint count` | 1 |
| `vent` | 关闭背板散热槽布尔的视口求值 | `RearVentPanel Pierce CUT_Louvres inactive` | 1 |
| `stroke` | 升降行程下限改为 −24 mm | `PF_Drop range` | 1 |
| `framing` | 在 F68 注入 B 机位纵向偏移 | `panel top`，F68 的 `FrontFascia` 顶部余量 −116.59 px | 1 |

另行运行的 `render_6views.py -- --check-cutters` 返回 0，背板透明遮罩通过检查，渲染前后主工程摘要一致。该项独立于上表的十项测试。

## 来源与授权

整机、零件、程序化着色、动作曲线、摄影布光和预览均从零原创构建，零第三方资产。权利人以[书面授权](LICENSE_AND_PROVENANCE.md)明确授权 **AI 模型训练、内部评测分析、改编造题**。系列独立性和源文件对应关系见[独立原创结构声明](UNIQUENESS_MANIFEST.md)。

## 反向拆解评测题

每题从**独立的工程副本**出发。出题者按题面制造缺损并保存，保留其余对象、命名和脚本。答题者在该副本上修复，答案文件放在副本根目录，仍名为 `gt_espresso_machine.blend`。不得用整机替换、修改验收程序、应用修改器或逐帧烘焙来绕过考点。

每个 PowerShell 代码块均可独立运行。先执行题目专用断言，再执行原生工程验收。仅退出码 0 通过。本版已逐题实跑。完整参考工程四题均返回 0，分别在内存中注入题述缺损后，四题均返回 1。

### 评测题 1　重建背板通风结构

**初始破坏**　从 `RearVentPanel` 删除引用 `CUT_Louvres` 的布尔修改器，把增厚改为 0.6 mm，把 `CUT_Louvres` 的 `Repeat` 数量改为 10。保留原刀具、观察窗及倒角。

**操作要求**　恢复两列散热槽。沿 Z 重设刀具阵列并恢复背板厚度，在观察窗差集之前重新加入槽孔差集，保持刀具隐藏。背板仍须可单独调整壁厚和槽数。

**通过标准**　背板求值栈依次为增厚、槽孔差集、观察窗差集、倒角。两个差集均使用 EXACT。阵列恰为 13 项，常量偏移 (0, 0, 16) mm，各轴偏差小于 0.001 mm。实测壁厚与 1.2 mm 相差小于 0.09 mm。26 槽的 78 条射线均穿透，26 处实体样点命中，观察窗中心贯通，且网格保持封闭。

```powershell
$check = @'
import bpy
o = bpy.data.objects
stack = o['RearVentPanel'].modifiers
assert [m.type for m in stack] == ['SOLIDIFY','BOOLEAN','BOOLEAN','BEVEL']
assert [stack[i].object.name for i in (1,2)] == ['CUT_Louvres','CUT_Sight']
a = o['CUT_Louvres'].modifiers['Repeat']
assert a.type == 'ARRAY' and a.count == 13 and a.show_viewport and a.show_render
assert a.use_constant_offset and not a.use_relative_offset
assert max(abs(v*1000-t) for v,t in zip(a.constant_offset_displace,(0,0,16))) < 0.001
'@
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr $check -P scripts/verify_gt_product.py -- --check-editability --check-complexity
```

### 评测题 2　恢复双导流座与镜像弯管

**初始破坏**　删除 `PF_SpoutUnion` 的端口布尔与 `PF_DualSpout` 的镜像，解除 `CUT_SpoutPorts` 与 `PF_Twist` 的父子关系。保留左、右座孔刀具所在的原网格和单侧弯管。

**操作要求**　在连接座倒角前以 `CUT_SpoutPorts` 作精确差集。弯管先倒角，再以局部 X 轴镜像，关闭合并。将刀具挂回 `PF_Twist` 并保持 F1 世界变换，使端口、连接座和双嘴同步解锁与升降。

**通过标准**　连接座与弯管均采用四段倒角，宽度分别为 0.14 和 0.12 mm，误差各小于 0.001 mm。F1 从 Z = 179 mm 向上探测两个座孔，首个命中点须高于 185 mm，中心隔壁距 Z = 180 mm 小于 0.01 mm。两出口从 Z = 160 mm 向上探测，首个命中点须高于 170 mm。全帧运动检查无碰撞，五项轴向净空均大于 0.12 mm。

```powershell
$check = @'
import bpy
o = bpy.data.objects
m = o['PF_DualSpout'].modifiers
assert [k.type for k in m] == ['BEVEL','MIRROR']
assert tuple(m[1].use_axis) == (True,False,False)
assert not m[1].use_mirror_merge
for name,w in [('PF_SpoutUnion',0.14),('PF_DualSpout',0.12)]:
    b = next(k for k in o[name].modifiers if k.type == 'BEVEL')
    assert b.segments == 4 and abs(b.width*1000-w) < 0.001
'@
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr $check -P scripts/verify_gt_product.py -- --check-editability --check-complexity --check-kinematics
```

### 评测题 3　修复温控显示与共享发光材质

**初始破坏**　把 `PID_Digits` 的材质槽改为 `Smoke`。保留电源指示灯对 `Amber` 的引用，将该材质的发光颜色改为黑、强度改为 0，并断开 Surface 连线。七段数字几何保持完整。

**操作要求**　恢复显示数字与电源指示灯共用的 `Amber`，把 Principled BSDF 直接接到活动输出的 Surface，使用常量设置发光颜色和强度。保持深色显示窗、几何数字与小数点独立于着色节点。

**通过标准**　数字对象仅有一个材质槽，引用 `Amber`，`PowerToggle` 仍引用同一材质。发光线性 RGBA 为 (1, 0.42, 0.093, 1)，强度 3.8，逐项绝对误差小于 0.0001。产品材质总数仍为 12，产品节点输出全部连通，无图像纹理节点、缺失资源或外链库。

```powershell
$check = @'
import bpy
o = bpy.data.objects
a = bpy.data.materials['Amber']
assert list(o['PID_Digits'].data.materials) == [a]
assert 'Amber' in o['PowerToggle'].data.materials
nodes = a.node_tree.nodes
out = next(n for n in nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
assert out.inputs['Surface'].is_linked
bs = out.inputs['Surface'].links[0].from_node
assert bs.type == 'BSDF_PRINCIPLED'
for name,target in [('Emission Strength',(3.8,)),('Emission Color',(1,0.42,0.093,1))]:
    slot = bs.inputs[name]
    assert not slot.is_linked
    values = (slot.default_value,) if len(target)==1 else tuple(slot.default_value)
    assert max(abs(x-y) for x,y in zip(values,target)) < 0.0001
'@
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr $check -P scripts/verify_gt_product.py -- --check-integrity --check-complexity
```

### 评测题 4　重绑手柄升降与接水盘抽拉时序

**初始破坏**　将 `PF_Drop` 局部 Z 下限改为 −24 mm。删除其 Z 位移曲线及 `TraySlide` 的 Y 位移曲线，两轴归零。保留旋锁曲线和其余控制对象。

**操作要求**　恢复升降与滑动的 LOCAL 位置限位及两条位移曲线。接水盘在 F44–F59 抽出，保持至 F90，F112 回位。手柄在 F56 完成旋锁解锁，F57–F73 下移，保持至 F89，F101 抬回，随后回锁。使用自动钳制的 Bézier 关键帧并保留首尾零位。

**通过标准**　升降范围 −60 至 0 mm，滑动范围 0 至 120 mm。下列六个键的帧号逐条精确匹配，峰值分别为 −58 和 +110 mm，限位与键值误差均小于 0.001 mm。四个实测姿态相对目标的各通道误差小于 0.25° 或 0.25 mm。旋锁顺序、七帧共同保持、120 帧碰撞、净空与构图检查须全部通过。

```powershell
$check = @'
import bpy
for name,axis,frames,peak in [
    ('PF_Drop',2,[1,57,73,89,101,120],-58),
    ('TraySlide',1,[1,44,59,90,112,120],110)]:
    curves = bpy.data.objects[name].animation_data.action.fcurves
    curve = curves.find('location',index=axis)
    assert curve is not None
    keys = curve.keyframe_points
    assert [k.co.x for k in keys] == frames
    for k,v in zip(keys,[0,0,peak,peak,0,0]):
        assert abs(k.co.y*1000-v) < 0.001
        assert k.interpolation == 'BEZIER'
        assert k.handle_left_type == k.handle_right_type == 'AUTO_CLAMPED'
'@
blender --background --factory-startup --disable-autoexec --python-exit-code 1 gt_espresso_machine.blend --python-expr $check -P scripts/verify_gt_product.py
```
