# Privacy and corrections / 隐私与更正

## What travels with the repository

Every publicly distributed table contains either aggregate statistics or institutional coverage indicators. University and program names are included for navigation. Program rows show only country, field and five annual presence flags. No school-level employer, paper, role, CV or individual record is published. The employer list covers the entire five-year sample and requires at least 20 observations per firm. Experience cells require at least 10 observations. These are editorial choices for this release, not universal anonymity thresholds.

The study encountered 245 unnamed placements and 537 inferred identities among the 5,939 main records. Totals reflect the original methodology and may include linkage errors. No individual can be searched here. Data minimization reduces disclosure risk. Auxiliary information and future releases can still change the risk.

## Corrections

For an aggregate error, report the edition, table, field, cohort and an institutional source. For possible exposure of personal data or a re-identification vulnerability, [contact the maintainers privately through GitHub](https://github.com/Humphreycui/econ-phd-placements/security/advisories/new). Reviewers see your GitHub account. You do not need to start a public issue. Describe only the release, file and concern. Do not include CVs, names or private links. GitHub also provides a [private information removal process](https://docs.github.com/en/site-policy/content-removal-policies/github-private-information-removal-policy) for eligible material. A maintainer can suspend the affected file, review the source and publish an aggregate correction with a dated change log. A Git commit can remain in downstream clones after a file is removed.

## Before contributing

1. Keep raw inputs outside this repository, including untracked files, Git history, release attachments, logs and issue screenshots.
2. Review the source's terms, the purpose of reuse and the access method. Respect technical restrictions. A public URL alone does not establish a redistribution licence.
3. Use the schema in [src/data.py](../src/data.py) and generate a new database from the approved tables. Check names, free text, uncommon combinations, differences against earlier releases and possible inferences. Review the rendered pages, PDF links and workbook contents.
4. Avoid adding name lookups, candidate rankings or attempts to reconstruct identities. Do not use these descriptive aggregates for individual applicant decisions.

## 中文

公开项目仅含汇总统计和学校的年度覆盖标记。项目目录保留校名、项目名称、国家、类别和每年是否发现至少一条去向。没有逐校的岗位、雇主、论文或简历明细。公司榜仅含五届合计至少 20 条的企业，过往经历分类至少有 10 条。这些是本版的发布选择，不能保证在任何环境下都无法重新识别。

主样本中有 245 条未具名记录，另有 537 条记录的姓名来自间接匹配。统计保留原始研究口径，可能受误配影响。仓库不提供逐人检索。

发现数据问题时，请提供版本、表名、字段、届别和院系层面的出处。如果发现意外披露或重新识别风险，请[通过 GitHub 私下报告](https://github.com/Humphreycui/econ-phd-placements/security/advisories/new)，无需先开公开问题。处理人员可看到你的 GitHub 账号。请只描述版本、文件及风险。不要附上姓名、简历、截图或个人主页。对符合条件的内容，也可查看 [GitHub 私人信息移除流程](https://docs.github.com/en/site-policy/content-removal-policies/github-private-information-removal-policy)。维护者可先暂停有关资料的分发，核实后发布带日期的汇总更正。删除文件不能召回已被他人复制的旧版。

原始输入、调试文件和逐人材料都应留在仓库外。对新增来源先确认使用条件和采集方式。对新的分类、汇总小组及不同版本间可推算的变化做人工检查。数据库应从已获准的表重新创建。不要把本项目用于识别个人或评价具体申请人。
