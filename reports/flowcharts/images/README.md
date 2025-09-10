# Flowchart Images Folder

This folder contains the generated flowchart images converted from `.mmd` files.

## File Organization

### File Naming Convention
```
1_1.png          # Figure 1.1: System Overview Diagram
1_2.png          # Figure 1.2: Project Architecture Diagram
1_3.png          # Figure 1.3: Research Methodology Flowchart
2_1.png          # Figure 2.1: Power System Network Topology
2_2.png          # Figure 2.2: Smart Grid Analytics Ecosystem
2_3.png          # Figure 2.3: Literature Review Summary
2_4.png          # Figure 2.4: Comparison of Approaches
3_1.png          # Figure 3.1: System Architecture Diagram
3_2.png          # Figure 3.2: Data Flow Diagram
3_3.png          # Figure 3.3: Methodological Framework
3_4.png          # Figure 3.4: Implementation Strategy Overview
5_1.png          # Figure 5.1: Summary Performance Comparison (Data Visualization)
5_2.png          # Figure 5.2: Future Work Roadmap
5_3.png          # Figure 5.3: Impact Assessment Framework
```

## Conversion Guide

### Using Mermaid Live Editor
1. Open https://mermaid.live/
2. Copy the content of the corresponding `.mmd` file to the editor
3. Adjust styles and layout
4. Download as PNG format (recommended 300 DPI)

### Source File Location
All `.mmd` source files are located in: `../` (`.mmd` files in the parent directory)

### Conversion Steps
```bash
# Example: Convert Figure 1.1
cat ../system_overview.mmd | pbcopy
# Then paste to Mermaid Live Editor
# Download as figure_1_1_system_overview.png
# Save to current images folder
```

## Conversion Checklist

- [ ] `figure_1_1_system_overview.png` ← `../system_overview.mmd`
- [ ] `figure_1_2_project_architecture.png` ← `../project_architecture.mmd`
- [ ] `figure_1_3_research_methodology.png` ← `../figure_1_3_research_methodology.mmd`
- [ ] `figure_2_1_power_system_network.png` ← `../figure_2_1_power_system_network.mmd`
- [ ] `figure_2_2_smart_grid_analytics_ecosystem.png` ← `../figure_2_2_smart_grid_analytics_ecosystem.mmd`
- [ ] `figure_2_3_literature_review_summary.png` ← `../figure_2_3_literature_review_summary.mmd`
- [ ] `figure_2_4_comparison_approaches.png` ← `../figure_2_4_comparison_approaches.mmd`
- [ ] `figure_3_1_system_architecture.png` ← `../figure_3_1_system_architecture.mmd`
- [ ] `figure_3_2_data_flow.png` ← `../figure_3_2_data_flow.mmd`
- [ ] `figure_3_3_methodological_framework.png` ← `../figure_3_3_methodological_framework.mmd`
- [ ] `figure_3_4_implementation_strategy.png` ← `../figure_3_4_implementation_strategy.mmd`
- [ ] `figure_5_1_summary_performance_comparison.png` ← `../generate_figure_5_1_performance_comparison.py` (Data Visualization)
- [x] `5_2.png` ← `../figure_5_2_future_work_roadmap.mmd`
- [x] `5_3.png` ← `../figure_5_3_impact_assessment_framework.mmd`

## Quality Requirements

### Image Specifications
- **Format**: PNG (recommended) or SVG
- **Resolution**: 300 DPI (for thesis printing)
- **Size**: Recommended width 800-1200px
- **File size**: Recommended < 2MB

### Style Requirements
- Maintain consistency with overall thesis style
- Ensure text is clear and readable
- Use unified color theme
- Consider adding legends and descriptions

## Update Thesis

After conversion, you need to:
1. Copy images to corresponding positions in the thesis
2. Update image reference paths
3. Remove original ASCII diagrams
4. Ensure image numbering matches the thesis

## Notes

- Backup original `.mmd` files before conversion
- Test with one diagram first to verify results
- Maintain consistent file naming
- Regularly check image quality
