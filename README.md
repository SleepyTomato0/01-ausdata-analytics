# AusData Analytics - 澳大利亚数据分析平台

*基于 Python 的澳大利亚公开数据（教育、气候、人口）分析与可视化项目*

本项目分析和可视化了三个澳大利亚核心数据集：大学录取数据、气候数据和人口数据。**新南威尔士大学 (university Sydney)** 是核心分析对象。

---

## 为什么做这个项目

我正在申请 **university 信息技术硕士 (MIT)**，本项目展示了我的：

- **数据素养**: 从原始数据到洞察的完整流程 — 清洗、聚合、统计分析、可视化
- **领域兴趣**: 关注澳大利亚教育、气候和人口系统
- **工程实践**: 模块化设计、单元测试、CLI 接口、完整文档
- **工具掌握**: Python, pandas, numpy, matplotlib, seaborn, pytest

---

## 数据集

| 数据集 | 描述 | 时间跨度 |
|--------|------|---------|
| 大学录取数据 | 16 所澳大利亚大学 — 录取人数、国际生比例、QS排名、专业分布 | 2010–2026 |
| 气候数据 | 8 个主要城市 — 气温趋势、降雨模式、季节性分析 | 2000–2026 |
| 人口数据 | 全部 8 个州/领地 — 人口增长、年龄分布、州际对比 | 2000–2026 |

---

## 快速开始

`ash
# 安装依赖
pip install -r requirements.txt

# 一键运行（生成数据 + 分析 + 图表）
python -m src.cli all

# 或分步运行
python 01-generate-datasets/run.py    # 生成数据集
python 06-visualize-all/run.py        # 生成图表
python -m src.cli summary             # 查看文字摘要

# 运行测试
pytest tests/ -v
`

---

## 核心发现

### 教育
- **university Sydney** 从 QS 排名第 46 位（2010）升至 **第 19 位（2024）**
- 国际学生比例在各大学间为 15%-45%，八校联盟平均超过 30%
- **工程与 IT** 专业国际学生比例最高

### 气候
- 所有主要城市均呈气温上升趋势，约 0.01-0.03°C/年
- 达尔文和珀斯季节性降雨差异最大

### 人口
- 澳大利亚人口从约 1900 万（2000）增长至超过 2700 万（2024）
- 昆士兰州和维多利亚州人口增长最快
- 65 岁以上人口比例从 14% 增至 17%

---

## 项目结构

`
ausdata-analytics/
├── 01-generate-datasets/     生成所有 CSV 数据集
├── 02-process-data/          加载、清洗、验证数据
├── 03-analyze-universities/  大学录取数据分析
├── 04-analyze-climate/       气候趋势分析
├── 05-analyze-population/    人口统计数据分析
├── 06-visualize-all/         生成全部 10 张图表
├── src/                      核心源码
│   ├── cli.py                集成命令行工具
│   └── data/analysis/visualization/
├── tests/                    43 个单元测试
├── data/raw/                 CSV 数据集
├── reports/                  10 张 PNG 图表
└── README.md
`

---

## 生成图表

| 图表 | 文件 |
|------|------|
| 大学录取趋势 | reports/enrollment_trend.png |
| 国际学生比例 | reports/international_ratio.png |
| QS 排名热力图 | reports/qs_rank_heatmap.png |
| 专业分布 | reports/field_distribution.png |
| 气温趋势 | reports/temperature_trend.png |
| 降雨模式 | reports/rainfall_patterns.png |
| 季节温度箱线图 | reports/seasonal_temperature_boxplot.png |
| 人口增长 | reports/population_growth.png |
| NSW 人口金字塔 | reports/age_pyramid_nsw.png |
| 各州人口对比 | reports/state_population_comparison.png |

---

## 环境要求

- Python 3.9+
- 依赖: numpy, pandas, matplotlib, seaborn, pytest, click

---