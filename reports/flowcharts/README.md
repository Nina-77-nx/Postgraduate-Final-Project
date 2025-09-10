# 流程图生成工具说明

本目录包含了将ASCII流程图转换为精致图形的工具和文件。

## 文件说明

- `system_overview.mmd` - 系统概览图 (Figure 1.1, Mermaid格式)
- `project_architecture.mmd` - 项目架构图 (Figure 1.2, Mermaid格式)
- `figure_1_3_research_methodology.mmd` - 研究方法流程图 (Figure 1.3, Mermaid格式)
- `figure_2_1_power_system_network.mmd` - 电力系统网络拓扑图 (Figure 2.1, Mermaid格式)
- `figure_2_2_smart_grid_analytics_ecosystem.mmd` - 智能电网分析生态系统 (Figure 2.2, Mermaid格式)
- `figure_2_3_literature_review_summary.mmd` - 文献综述总结表 (Figure 2.3, Mermaid格式)
- `figure_2_4_comparison_approaches.mmd` - 现有方法比较 (Figure 2.4, Mermaid格式)
- `figure_3_1_system_architecture.mmd` - 系统架构图 (Figure 3.1, Mermaid格式)
- `figure_3_2_data_flow.mmd` - 数据流程图 (Figure 3.2, Mermaid格式)
- `figure_3_3_methodological_framework.mmd` - 方法论框架图 (Figure 3.3, Mermaid格式)
- `figure_3_4_implementation_strategy.mmd` - 实施策略概览 (Figure 3.4, Mermaid格式)
- `generate_figure_5_1_performance_comparison.py` - 总结性能对比图 (Figure 5.1, Python生成) - 数据可视化版本
- `figure_5_2_future_work_roadmap.mmd` - 未来工作路线图 (Figure 5.2, Mermaid格式)
- `figure_5_3_impact_assessment_framework.mmd` - 影响评估框架 (Figure 5.3, Mermaid格式)
- `README.md` - 本说明文件

## 推荐工具

### 1. Mermaid Live Editor (推荐)
**网址**: https://mermaid.live/

**使用步骤**：
1. 打开 https://mermaid.live/
2. 将 `.mmd` 文件内容复制到左侧编辑器
3. 右侧会实时显示生成的图形
4. 点击 "Download PNG" 或 "Download SVG" 下载

**优点**：
- 免费在线工具
- 实时预览
- 支持多种格式导出
- 无需安装软件

### 2. Draw.io (diagrams.net)
**网址**: https://app.diagrams.net/

**使用步骤**：
1. 打开 https://app.diagrams.net/
2. 选择 "Create New Diagram"
3. 选择模板或空白画布
4. 手动绘制流程图

**优点**：
- 功能强大的专业绘图工具
- 丰富的模板和图标
- 支持多种格式

### 3. Lucidchart
**网址**: https://www.lucidchart.com/

**优点**：
- 专业级流程图工具
- 丰富的模板库
- 协作功能

### 4. PlantUML (开发者友好)
**优点**：
- 基于文本的UML图表
- 版本控制友好
- 可编程生成

## 针对论文的建议

### 立即可以使用的方案：
1. **使用 Mermaid Live Editor** - 最快速、最简单
2. **复制 `.mmd` 文件内容到编辑器**
3. **调整样式和布局**
4. **导出为 PNG/SVG 格式**
5. **替换论文中的ASCII图表**

### 专业级方案：
1. **使用 Draw.io** - 创建更专业的图表
2. **使用统一的颜色主题**
3. **添加更多细节和标注**
4. **确保与论文风格一致**

## 需要替换的图表

在 `docs/thesis_draft.md` 中需要替换的ASCII图表：

1. **Figure 1.1**: System Overview Diagram (第386-477行) ✅ 已生成
2. **Figure 1.2**: Project Architecture Diagram (第547行附近) ✅ 已生成
3. **Figure 1.3**: Research Methodology Flowchart (第640行附近) ✅ 已生成
4. **Figure 2.1**: Power System Network Topology Example (第923行附近) ✅ 已生成
5. **Figure 2.2**: Smart Grid Analytics Framework Overview (第991行附近) ✅ 已生成
6. **Figure 2.3**: Literature Review Summary Table (第1064行附近) ✅ 已生成
7. **Figure 2.4**: Comparison of Existing Approaches (第1116行附近) ✅ 已生成
8. **Figure 3.1**: System Architecture Diagram (第1428行附近) ✅ 已生成
9. **Figure 3.2**: Data Flow Diagram (第1524行附近) ✅ 已生成
10. **Figure 3.3**: Methodological Framework Flowchart (第1639行附近) ✅ 已生成
11. **Figure 3.4**: Implementation Strategy Overview (第1722行附近) ✅ 已生成
12. **Figure 5.1**: Summary Performance Comparison (第209行附近) ✅ 已生成
13. **Figure 5.2**: Future Work Roadmap (第210行附近) ✅ 已生成
14. **Figure 5.3**: Impact Assessment Framework (第211行附近) ✅ 已生成

## 快速开始

1. 打开 https://mermaid.live/
2. 复制 `system_overview.mmd` 的内容到编辑器
3. 调整样式和布局
4. 下载PNG格式
5. 保存到 `../figures/flowcharts/` 文件夹
6. 替换论文中的对应图表

## 成品文件夹

转换后的成品流程图应保存到：`images/` (当前目录下的images文件夹)

该文件夹包含：
- 详细的转换指南
- 文件命名规范
- 质量要求说明
- 待转换清单

### 文件夹结构
```
reports/flowcharts/
├── *.mmd                    # Mermaid源文件
├── images/                  # 转换后的PNG图片
│   ├── README.md           # 图片文件夹说明
│   └── *.png              # 成品流程图
└── README.md               # 本说明文件
```

## 提示

- 建议使用 **PNG格式** 用于论文，分辨率至少300 DPI
- 保持颜色主题与论文整体风格一致
- 确保文字清晰可读
- 考虑添加图例和说明
