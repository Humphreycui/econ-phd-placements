# Data dictionary / 数据字典

The 15 UTF-8 CSV files and the matching SQLite tables use the same column names. Counts describe documented placements. Each table below states its unit. A record can have several kinds of evidence.

15 个 CSV 与 SQLite 中的同名表使用相同字段。统计基于已披露的首职。不同表的统计单位见下表，一条记录可以有多种履历或论文证据。

| Table / 表 | Unit and interpretation | 单位与解释 |
|---|---|---|
| [cohorts](../data/tables/cohorts.csv) | **Cohorts**. Cohort and sample. Select all or panel before summing. The two samples overlap. | **各届去向**。按毕业届别和样本分组。全样本与固定项目样本重叠，加总前先选其一。 |
| [sectors](../data/tables/sectors.csv) | **Destinations**. One mutually exclusive first position per observed record, pooled across five cohorts. | **全部首职**。每条记录只计入一个首职类别，合并统计五届。 |
| [fields](../data/tables/fields.csv) | **Program groups**. Field of the doctoral program. Outcome columns show selected destinations only. | **项目组别**。按博士项目分类。只列主要去向，类别人数之和可能低于记录数。 |
| [field_year](../data/tables/field_year.csv) | **Groups by year**. Annual counts by program group. The observed programs may change each year. | **组别与届别**。各项目组分届统计。每届有记录的项目名单可能不同。 |
| [countries](../data/tables/countries.csv) | **PhD country**. Country of doctoral institution, regardless of the location of the first job. | **毕业国家**。按博士授予院校所在国统计，就业地点涵盖全球。 |
| [paired](../data/tables/paired.csv) | **Matched groups**. Each university and cohort gets one vote. Shares range from 0 to 1. Do not weight again by n. | **同校同届**。在同校同届内分别算比例，再让每个学校与届别组合等权。比例取值为 0 至 1。 |
| [industries](../data/tables/industries.csv) | **Private industries**. Private-sector jobs only. A corporate postdoc is classified as a postdoc. | **企业行业**。只看企业首职。在企业做博士后的记录归入博士后。 |
| [employers](../data/tables/employers.csv) | **Hiring firms**. Ten frequent private employers, each with at least 20 records. Aliases grouped. | **常见雇主**。五届合计最常出现的十家企业，每家至少 20 条记录，合并同一雇主的不同写法。 |
| [publications](../data/tables/publications.csv) | **Publication timing**. Distinct records per time window. Coauthored articles can yield multiple author links. | **论文时间**。同一时期按首职记录去重。同一篇合著文章可对应多位作者。 |
| [evidence](../data/tables/evidence.csv) | **Evidence coverage**. Counts with public matches per first position. Missing evidence is inconclusive. | **履历覆盖**。每种首职中找到相应信息的记录数。未找到资料无法说明没有相关经历。 |
| [experience](../data/tables/experience.csv) | **Earlier experience**. Distinct records per role. Roles overlap. This table groups public and other destinations together. Minimum cell 10. | **过往经历**。同类经历按首职记录去重，不同类别可重叠。此表把公共部门并入其他去向，只列至少 10 条的组合。 |
| [coverage](../data/tables/coverage.csv) | **Field coverage**. Program counts by field. Year columns give program counts, unnamed and inferred count placements. | **覆盖统计**。年份列为该届至少有一条记录的项目数，未具名与推断身份列按首职记录计数。 |
| [programs](../data/tables/programs.csv) | **Program directory**. One program per row. A year flag of 1 indicates at least one observation. A zero may reflect no graduating class or no reported outcome. | **项目目录**。一行一个项目。1 代表该届至少有一条去向。0 可能是当年无毕业生，也可能是缺少公开资料。 |
| [methodology](../data/tables/methodology.csv) | **Study counts**. One row for the study. Leads and external events may overlap. Do not add them to the sample. | **研究口径**。研究整体的核查数字。补充线索和外部登记可能重叠，不要加入主样本。 |
| [faculty](../data/tables/faculty.csv) | **Faculty titles**. Faculty jobs by title category. Rank alone cannot establish contract type. | **教职类型**。高校教职按具体职称和性质分类。单凭职称无法判断是否有终身教职保障。 |

## Columns / 字段

| Column | English | 中文 | Tables |
|---|---|---|---|
| advisor | Advisor lists | 源于导师名单 | methodology |
| all_five | All five cohorts | 五届均有记录 | coverage |
| article_links | Author-article links | 作者与论文匹配次数 | publications |
| category | Category | 类别 | evidence, faculty |
| continued | Jobs held at graduation | 延续已有工作 | methodology |
| country | PhD country | 毕业国家 | countries, programs |
| cv | CV matched | 匹配到简历 | cohorts, fields, evidence, methodology |
| degree_months | Degree months | 有毕业月份 | methodology |
| department | Department or program | 院系或项目 | programs |
| destination | First destination | 首职类别 | experience |
| earlier_paper | Paper before cohort year | 毕业年份前有发表 | cohorts, fields, evidence |
| early_date_check | Earlier paper with dates | 按月补充后有早期发表 | cohorts, evidence |
| employer | Employer | 雇主 | employers |
| faculty | Faculty titles | 高校教职 | cohorts, fields, field_year, countries |
| faculty_share | Faculty share | 教职占比 | paired |
| field | Program group | 项目组别 | fields, field_year, paired, coverage, programs |
| finance_unverified | Finance subset | 其中金融方向 | methodology |
| industry | Industry | 行业 | industries |
| inferred | Inferred identities | 推断身份记录 | coverage, methodology |
| jobtype | Earlier role | 过往经历类别 | experience |
| later_paper | Paper after cohort year | 毕业年份后有发表 | cohorts, fields, evidence |
| market_unverified | Market unverified | 求职市场待确认 | methodology |
| n | Records | 记录数 | cohorts, sectors, fields, field_year, countries, paired, industries, employers, publications, evidence, experience, faculty |
| no_destination | Destination unconfirmed | 去向待确认 | methodology |
| postdoc | Postdocs | 博士后 | cohorts, fields, field_year, countries |
| postdoc_share | Postdoc share | 博士后占比 | paired |
| postdocs_with_followup | Postdocs with later role or notice | 博士后有后续职位或公告 | methodology |
| prior_work | Earlier work found | 有过往工作记录 | cohorts, fields, evidence |
| private_sector | Private sector | 企业 | cohorts, fields, field_year, countries |
| private_share | Private share | 企业占比 | paired |
| programs | Programs | 项目数 | fields, field_year, countries, coverage, methodology |
| proxy_months | Month proxies | 月份采用代理值 | methodology |
| public_sector | Public sector | 公共部门 | cohorts, fields, field_year, countries |
| public_share | Public share | 公共部门占比 | paired |
| reconstructed | Reconstructed placements | 从学位和任职资料还原 | methodology |
| records | Main records | 主样本记录数 | methodology |
| registry_events | Registry events | 外部登记事件 | methodology |
| reverse_checks | Reverse checks | 反查记录 | methodology |
| same_year_paper | Paper in cohort year | 毕业当年有发表 | cohorts |
| sample | Sample | 样本 | cohorts |
| school | University | 毕业院校 | programs |
| school_years | School-year pairs | 同校同届配对数 | paired |
| schools | Universities | 院校数 | countries, paired, methodology |
| sector | First destination | 首职类别 | sectors |
| tenure_documented | Tenure or track explicit | 明确终身教职或终身轨 | methodology |
| timing | Period | 发表时间 | publications |
| unconfirmed_leads | Reverse-only leads | 只有反查线索 | methodology |
| university_unspecified | University title unknown | 高校职级不详 | cohorts |
| unnamed | Unnamed placements | 未具名记录 | coverage, methodology |
| unspecified_share | Unknown title share | 高校职级不详占比 | paired |
| us_above_awards | Schools with more placements than degrees, 2022–25 | 就业数多于对应学位数的学校，2022–25 年 | methodology |
| us_awards_2022_25 | IPEDS degrees, selected fields, 2022–25 | IPEDS 指定专业学位，2022–25 年 | methodology |
| us_benchmark | US benchmark schools | 美国基准学校数 | methodology |
| us_placements_2022_25 | US placements, 2022–25 | 美国去向数，2022–25 届 | methodology |
| us_seen | US schools observed, 2022–26 | 美国有记录的学校，2022–26 届 | methodology |
| us_seen_2022_25 | US schools observed, 2022–25 | 美国有记录的学校，2022–25 届 | methodology |
| y2022 | 2022 | 2022 届 | coverage, programs |
| y2023 | 2023 | 2023 届 | coverage, programs |
| y2024 | 2024 | 2024 届 | coverage, programs |
| y2025 | 2025 | 2025 届 | coverage, programs |
| y2026 | 2026 | 2026 届 | coverage, programs |
| year | Cohort | 毕业届别 | cohorts, field_year |

## Definitions / 重点口径

- **n** counts distinct placement slots within a row. The publication and experience windows can overlap. A journal article can match more than one coauthor. Zero prior work or publications means no match.
- **n** 为该行对应的去重记录数。论文和经历可跨行重叠。合著论文可能匹配多位作者。零表示未匹配到相应证据。
- **year** uses the recorded degree year when available and otherwise the reported placement cohort. The proxy month uses the end of a PhD listed on a CV. Same-month order is unknown.
- **year** 优先使用学位年，资料不足时使用就业届别。毕业月份代理值取简历里的博士阶段结束月，同月不判断先后。
- **public_sector** combines government, central banks and international organizations. Faculty includes temporary appointments. A postdoc counts as a postdoc even at a company.
- **public_sector** 包括政府、央行及国际组织。教职含临时岗位。任何机构的博士后均单列。
- **sample** uses all for all records, panel for the subset of programs with at least one placement in all five years. All share and rate fields store fractions, except matched_difference, which reports percentage points.
- **sample** 的 all 为全样本，panel 为五届均有记录的项目子集。占比字段为 0 至 1 的小数，matched_difference 使用百分点。
- The 2026 cohort remains preliminary. Calendar and academic years and program definitions differ. The US counts cannot establish student coverage.
- 2026 届资料仍不完整。美国就业和学位统计的时间、专业范围不同，不能据此估算学生覆盖率。

## SQLite views / 查询视图

cohort_rates, field_rates, program_coverage, matched_difference, evidence_rates. See the [view definitions](../sql/views.sql) and [examples](../sql/examples.sql).
