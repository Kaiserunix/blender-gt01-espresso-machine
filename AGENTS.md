# AGENTS.md · Blender GT-01/05｜可拆解双锅炉半自动意式咖啡机原生工程

本仓库为 **Blender GT-01/05（器物 / 产品 / 静物）** 的独立交付工程，与本机其他工程仓库完全隔离。交付目标是一份**纯原生、可编辑、可反向拆题、可自动化验证**的高质量 Blender 工程参考产物（Ground Truth）。

## 1. 核心技术铁律（违背任一条都可能导致验收退回）

1. **锁定原生环境，零付费插件**：
   - 目标版本：**Blender 4.5.18 LTS**，纯原生功能（零第三方付费插件、零商业模型/贴图/字体依赖）；
   - 所有交付校验必须在干净模式 `blender --background --factory-startup --disable-autoexec` 下实跑通过；
   - 若包含任何外部图片/贴图资源，必须同时放入 `assets/` 并 Pack 进 `gt_espresso_machine.blend`，确保换机打开 `missing_files == []`、`bpy.data.libraries == []`。

2. **严格保留原生可编辑结构（严禁破坏性整理）**：
   - **禁止合并为单一静态网格**，禁止以最终渲染图或烘焙网格替代原生对象；
   - **禁止在交付前 Apply 修改器或删除约束**：核心部件必须保留 ≥28 个未 Apply 的原生 Modifier（如 `BEVEL`、`SOLIDIFY`、`ARRAY`、`MIRROR`、`BOOLEAN`）及完整的 `LIMIT_ROTATION` / `LIMIT_LOCATION` 等机械约束与 120 帧机械展示关键帧；
   - 保持真实公制尺度（`1 BU = 1 m`），机身外壳须具真实内外壁厚（`SOLIDIFY` / 真实双层结构）与内部双锅炉/管路结构，拒绝“只有空壳/立方体套修改器”的低复杂度 Demo。

3. **360° 全视角无残缺与独立原创性**：
   - 正面、背面散热槽、左右侧面、顶面、后三四分视角及开盖/剖视状态均须结构封闭、法线朝向正确、无穿模/悬空/单面空洞；
   - 100% 为本单从零独立原创设计，不与同系列其他方向（角色/建筑/物理流水线/廊桥参数化系统）共用底模或换色模板。

4. **可出题、可程序化验证**：
   - 交付自动化校验脚本 `scripts/verify_gt_product.py`（断言失败必须返回非零退出码 `exit 1`）、6 视角检视脚本 `scripts/render_6views.py` 与文档合规审计脚本 `scripts/audit_docs.py`；
   - 在 `GT_SPEC_AND_TASKS.md` 中交付至少 4 条明确、可执行、可通过几何/结构/参数/材质/约束/动画指标自动验证的反向拆解评测题。

5. **合规、隐私与交付纪律**：
   - 严禁在任何代码、文档、`.blend` 元数据或 Git 提交中写入真实生产数据、个人隐私信息、邮箱、凭据、API Key 或本机私密路径；
   - `HANDOFF.md`、`work/`、`logs/` 已加入 `.gitignore`，提交前务必用 `git status --short` 核对，严禁误提交本地草稿或大体积中间缓存；
   - 所有交付说明中的命令输出与验证指标必须来自本机真实执行，严禁编造“预期输出”；
   - **未经用户明确核对与授权，严禁执行 `git push` 或对外提交交付。**

## 2. 仓库标准交付清单

| 路径 | 用途 |
| :--- | :--- |
| `gt_espresso_machine.blend` | Blender 4.5.18 LTS 原生可编辑主工程（5 大集合、≥38 独立部件、≥8 程序化 PBR 材质、≥28 未 Apply 修改器、4 组机械约束 + 120 帧展示动画） |
| `assets/` | 外部资源目录（若纯程序化无外链，则置说明文档并在脚本中实证零缺失） |
| `previews/` | 4 张 1080p 多角度关键截图（正面、背面散热槽、开盖内部水箱剖视、零件分解视图）+ `six_view_audit.png`（6 视角拼图）+ 1 段 120 帧机构开合展示 MP4 预览 |
| `scripts/verify_gt_product.py` | 自动化校验脚本（支持 `--check-integrity` / `--check-editability` / `--check-complexity` / `--check-kinematics` 及全量模式） |
| `scripts/render_6views.py` | 自动从 `front / back / left / right / top / three_quarter_back` 渲染并合成 `previews/six_view_audit.png` |
| `scripts/audit_docs.py` | 校验文档必含字段（来源、授权、版本等）及零隐私/零凭证字符串扫描 |
| `GT_SPEC_AND_TASKS.md` | 工程总览、Blender 版本、结构/材质/修改器/约束/动画清单、来源与授权专节、4 条可反向拆解评测题与验题标准 |
| `LICENSE_AND_PROVENANCE.md` | 原创溯源声明、零第三方资产 BOM、书面授权（覆盖 AI 模型训练、内部评测分析与改编造题） |
| `UNIQUENESS_MANIFEST.md` | 本单独立原创结构声明，与系列其他 GT 无模板复用关系 |
| `README.md` | 项目入口说明、文件清单、干净模式复现命令与预览索引 |

> 注：本机工具路径、工单元数据与施工细化步骤见本地未入库文件 `HANDOFF.md`（已在 `.gitignore` 中排除）。
