# 独立原创结构声明

**可拆解双锅炉半自动意式咖啡机**为本工程从零完成的 **100% 独立原创设计**。整机尺寸、截面、零件拓扑、材质网络、总装层级、机械限位及运动时序均围绕这台咖啡机建立。

本作品与系列中的角色、双层实验室等建筑场景、分拣物理流水线、木构廊桥参数化生成器及其他 GT **无模板共用、无底模复用、无换色套壳关系**。未从这些工程引入网格、骨架、装配层级、动作曲线或场景模板。

## 结构设计依据

下表给出可在原生工程和构建源代码中逐项追溯的设计特征。尺寸以毫米表示，方向按整机世界坐标系描述。

| 设计关系 | 本工程的实现 | 对应源文件 |
| --- | --- | --- |
| 坐标系与比例 | 以地面为 Z = 0，X 为左右方向，前方为 −Y。F1 整机外包尺寸为 321.64 × 397.34 × 384.35。冲煮轴、后盖铰轴基点、蒸汽球心分别位于 (0, −30, 226)、(0, 194, 374)、(−123, −65, 253)。 | [dimensions.py](scripts/espresso/dimensions.py)、[chassis.py](scripts/espresso/chassis.py) |
| 双层钣金与承力结构 | 左右 C 形侧皮包围冲煮凹位，内侧独立机架承托锅炉、泵与水箱。侧皮厚 1.5，前面板厚 1.6，背板厚 1.2。背板两列贯穿槽分列在水位观察窗两侧。 | [chassis.py](scripts/espresso/chassis.py) |
| 双锅炉水路 | 冲煮锅炉与蒸汽锅炉采用不同的筒径、封头和安装高度。泵与分配歧管接入两只锅炉，冲煮管通向中央冲煮头，蒸汽管和热水支路分别通向面板两侧。两套探针、隔热板和机架支座可分开检查。 | [boilers.py](scripts/espresso/boilers.py)、[steam_system.py](scripts/espresso/steam_system.py) |
| 冲煮头与手柄 | 卡口槽角度对应手柄的 32° 解锁动作。分水网采用六圈交错孔位。双导流嘴共用独立车削连接座，座体保留中心隔壁，两根弯管由镜像生成。 | [brewgroup.py](scripts/espresso/brewgroup.py) |
| 水箱与接水盘 | 后置水箱配置独立提手、盖板和水位刻度。上盖围绕后铰轴翻转，前部接水盘带格栅沿固定导轨抽出。上盖、温杯台与水箱分件可拆。 | [water_system.py](scripts/espresso/water_system.py) |
| 操作与识别 | 双量程表盘使用两根独立指针、几何刻度和面角着色。七段显示与实体按键相互独立。拉丝方向按面板和侧皮切换，木柄与旋钮使用各自的木料坐标。 | [controls.py](scripts/espresso/controls.py)、[materials.py](scripts/espresso/materials.py) |
| 四机构联动 | 上盖、接水盘、手柄和蒸汽棒由五个局部空间限位配合驱动。手柄先旋转再下移，复位时先上移再回锁。蒸汽棒绕球心双轴偏转，四机构在 F83–F89 共同保持展开。 | [kinematics.py](scripts/espresso/kinematics.py) |

## 核对方式

[构建入口](scripts/build_espresso_machine.py)清空场景后依次创建零件、材质、控制对象和摄影棚。可按 [README](README.md) 在独立副本中重建，再用[验收脚本](scripts/verify_gt_product.py)比对集合成员、壁厚、开孔、限位及逐帧姿态。通过[开盖视图](previews/open_interior_cutaway.png)核对承托与管路，通过[分解视图](previews/exploded_assembly.png)核对各总成之间的装配关系。

以上原创性与系列独立性由创作者声明。脚本检验本工程的可复现结构与运动，来源清单和书面授权见 [LICENSE_AND_PROVENANCE.md](LICENSE_AND_PROVENANCE.md)。
