# Contributing / 参与方式

We welcome corrections to aggregate totals, translations, methodology, accessibility, offline support and reproducibility. Include the release, the affected field or section, the reason for the change, and a non-personal source when available. Prefer a minimal example with fictional data for software bugs.

Read [privacy and corrections](docs/PRIVACY.md) before reporting an issue. No individual employment records, private evidence, CVs, identity guesses or contact details belong in an issue, branch, commit or uploaded artifact. Only submit work you have authority to share.

Run `python project.py build`, `python project.py verify` and `python -m unittest discover -s tests` for relevant changes. For a new dataset, review all affected totals, update the frozen release tests, reports and provenance, and regenerate the manifest for the new release.

欢迎修正汇总统计、翻译、方法说明、网页可访问性和复现代码。请说明版本、涉及的表或段落、修改理由及不涉及个人的来源。软件问题尽量用虚构数据重现。提交前阅读[隐私与更正说明](docs/PRIVACY.md)。问题区、代码历史及附件均不应出现个人资料。修改后按上述命令运行测试。
