# 美国与加拿大经济学博士就业去向

[English](README.md) · **[打开中文交互页](https://humphreycui.github.io/econ-phd-placements/?lang=zh-CN)** · [下载离线版](https://github.com/Humphreycui/econ-phd-placements/releases/download/v4.0.0/econ-phd-placements-v4-public.zip) · [双语数据字典](docs/DICTIONARY.md)

**经济学博士毕业后去了哪里？** 本项目整理了美国和加拿大 162 所大学、259 个博士项目在 2022–2026 届披露的 5,939 条首职去向。范围包括经济学、农业与资源经济学（ARE）、应用经济学，以及有证据参加经济学就业市场的部分金融、公共政策等交叉项目。工作地点覆盖全球。

> **2026 届数据仍不完整。** 259 个项目中，只有 161 个能查到该届去向。以下占比以已披露的首职为分母，无法据此估算全体毕业生的就业率、未上榜人数或获得终身教职轨岗位的概率。

[![双语查询页，按届查看四种首职占比和记录数](docs/preview-zh-CN.png)](https://humphreycui.github.io/econ-phd-placements/?lang=zh-CN)

## 从这里开始

直接在线浏览，或下载上方离线版，解压后双击 `index.html`。可切换中英文，比较全样本与五届都有记录的 125 个固定项目，或按学校和专业查询并导出筛选结果。网页离线可用。请保留解压后的文件夹结构，方便点击下载资料。

| 内容 | 简体中文 | English |
| --- | --- | --- |
| 七页简报 | [PDF](https://humphreycui.github.io/econ-phd-placements/reports/zh-CN/brief.pdf) · [网页版](https://humphreycui.github.io/econ-phd-placements/reports/zh-CN/brief.html) | [PDF](https://humphreycui.github.io/econ-phd-placements/reports/en/brief.pdf) · [HTML](https://humphreycui.github.io/econ-phd-placements/reports/en/brief.html) |
| 图表和 15 张数据表 | [Excel 工作簿](https://humphreycui.github.io/econ-phd-placements/reports/zh-CN/placements.xlsx) | [Excel workbook](https://humphreycui.github.io/econ-phd-placements/reports/en/placements.xlsx) |
| 两种语言共用的数据 | [SQLite 汇总库](https://humphreycui.github.io/econ-phd-placements/data/placements.sqlite) · [15 张 CSV](https://humphreycui.github.io/econ-phd-placements/data/all-tables.zip) | [SQLite](https://humphreycui.github.io/econ-phd-placements/data/placements.sqlite) · [CSV](https://humphreycui.github.io/econ-phd-placements/data/all-tables.zip) |

两个语言版本展示同一批去向，不能相加。校名和项目名称保留原文。目录只标明哪些项目在哪些年份查到了去向，不提供个人检索。

## 三个值得比较的结果

- 有 **1,896 条**高校教职记录（31.9%）、**1,275 条**博士后记录（21.5%）、**1,268 条**企业记录（21.4%）。高校教职包括临时和访问岗位。[查看十类首职](data/tables/sectors.csv)
- 在 **32 所大学的 117 组同校同届对照**中，ARE 与应用经济学博士的博士后首职占比为 **34.0%**，经济学为 **14.2%**。每组权重相同。这个差异不能单独归因于专业选择。[查看同校同届对照](data/tables/paired.csv)
- **1,088 条**记录匹配到了毕业届别前一自然年或更早的期刊文章，**2,892 条**匹配到了简历。各类去向披露的资料详略不同，没查到的经历和论文仍属未知。[查看分组证据](data/tables/evidence.csv)

美国学位基准中的 142 所学校里，前四届有 135 所查到去向，加入 2026 届后为 137 所。美国 2022–2025 届共有 4,588 条已记录去向。IPEDS 同期指定专业统计了 5,797 个研究型博士学位，其中 15 所学校的去向数多于学位数。专业范围与统计年份有差异，两个总数相除不能得到毕业生覆盖率。

## 如何分析和复现

[分表 CSV](data/tables/) 是公开版的输入。SQLite 汇总库包含 15 张表和 5 个视图。下面的查询展示固定项目样本中各届博士后的首职占比，另有[其他 SQL 示例](sql/examples.sql)。

```sql
SELECT year, n, ROUND(100 * postdoc_rate, 1) AS postdoc_pct
FROM cohort_rates
WHERE sample = 'panel'
ORDER BY year;
```

在项目目录内用 Python 3.10 或更新版本运行。核心步骤只用标准库。请在重建前对原始发布包核对文件校验值。

```sh
python project.py checksums
python project.py summary
python project.py build
python project.py verify
python -m unittest discover -s tests
```

[复现指南](docs/REPRODUCING.md) · [研究方法与局限](docs/METHODS.md) · [字段解释](docs/DICTIONARY.md) · [来源与署名](docs/SOURCES.md) · [版本记录](CHANGELOG.md)

公开包可以重建网页、汇总库和分组对比。逐条验证个人匹配需要原研究资料。本仓库省略实名明细、来源网站的完整名单、个人简历链接与推断的身份关联。

## 引用、参与和许可

[第 4.0.0 版](https://github.com/Humphreycui/econ-phd-placements/releases/tag/v4.0.0) · [汇总纠错](https://github.com/Humphreycui/econ-phd-placements/issues/new/choose) · [私下报告信息泄露](https://github.com/Humphreycui/econ-phd-placements/security/advisories/new)

Economics PhD Placements contributors（2026）. *Economics PhD placements in the United States and Canada, 2022–2026*. 公开汇总第 4.0.0 版，研究截点为 2026 年 12 月 17 日。[引用文件](CITATION.cff) · [BibTeX](CITATION.bib)

自编代码采用 [MIT 许可](LICENSE)。原创说明、图表和本项目对汇总表选编享有的权利适用 [CC BY 4.0，范围见此](DATA-LICENSE.md)。第三方材料按原来源条件处理。

如发现汇总错误，请参阅[参与指南](CONTRIBUTING.md)。涉及个人的信息请先阅读[隐私、更正与移除流程](docs/PRIVACY.md)。不要把任何人的履历、姓名或联系方式发到公开讨论区或提交历史中。
