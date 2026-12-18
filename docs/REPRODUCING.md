# Rebuilding the public edition / 复现公开版

[Overview](../README.md) · [中文说明](../README.zh-CN.md) · [Methods / 研究方法](METHODS.md) · [Data dictionary / 数据字典](DICTIONARY.md)

## No installation needed for reading / 直接阅读

Extract the whole archive. Open [index.html](../index.html) in a current browser with JavaScript enabled. Select a language in the header. The site reads the embedded aggregates and uses no remote scripts, fonts or analytics. The [English](../reports/en/brief.html) and [Chinese](../reports/zh-CN/brief.html) reports are also readable without JavaScript. External source links in the reports leave the project only if opened.

解压整个目录，在启用 JavaScript 的浏览器中打开 [index.html](../index.html)。交互图只读内置汇总数据，支持离线浏览与导出。中英文网页版简报在关闭 JavaScript 时也可以阅读。点击简报里的外部来源链接会访问原网站。

## Rebuild from the public tables / 通过公开表复现

Run the commands in the project root with Python 3.10+ and its standard library. If your Python launcher is `python3` or `py`, substitute that command. Use a working copy for rebuilding.

在项目根目录中用 Python 3.10 以上版本运行。核心流程仅依赖标准库。可将 `python` 换为本机命令 `python3` 或 `py`。建议先校验原包，然后在副本中重建。

```sh
python project.py checksums
python project.py summary
python project.py build
python project.py verify
python -m unittest discover -s tests -v
```

- **checksums** compares bundled files with [SHA256SUMS](../SHA256SUMS). It tests file integrity against the supplied manifest. It cannot establish authorship or verify the underlying claims. Different versions of SQLite, browser fonts or compression libraries may produce different bytes when rebuilt.
- **summary** prints the study counts and same-university, same-year means.
- **build** reads the 15 [CSV tables](../data/tables/), checks the frozen totals, constructs a fresh SQLite database and views, and regenerates the dictionary, CSV ZIP and dashboard. It refreshes the marked headline, chart and experience counts in both HTML reports. PDFs and workbooks are separate artifacts.
- **verify** checks schema, group totals, matched comparisons, coverage, all CSV archive entries, SQLite rows and views, the embedded browser data, the derived brief text and charts, PDF structure and print hashes, and all workbook data tabs. The tests also use fictional examples to exercise rejection and review rules.
- Use the [SQL examples](../sql/examples.sql) with any SQLite reader. Shares in views are fractions. The `matched_difference` view uses percentage points. Filter `sample` to `all` or `panel` before summing.

先用 **checksums** 校验随包文件是否变化。校验值不能证明来源可靠或权属。不同 SQLite、字体或压缩软件版本可能产生不同的文件字节。**summary** 打印研究总数与同校同届对照，**build** 从 15 张 CSV 重建汇总库、视图、数据字典、压缩表和首页，并刷新两份网页版简报中标记的数字与图表。**verify** 比对各表、主要数字、网页内嵌数据、简报图文、PDF 页数、打印文件校验值和所有工作簿数据页。自动检查不替代人工查看新来源或图表。运行[示例查询](../sql/examples.sql)前先选择全样本或固定项目，避免重复加总。

The [derivation SQL](../sql/aggregate.sql) documents the transformations from the restricted research schema. The published inputs allow readers to reproduce the comparisons at their disclosed level. The data cannot reproduce an individual career history, recover original identities or repeat the original source collection.

[汇总 SQL](../sql/aggregate.sql)给出研究库至汇总表的转换。公开包支持在已披露粒度上复算对比。不能用这些公开表复建个人履历、推断身份或重做原始资料采集。

## Optional rendering / 可选渲染

Run `python project.py build` before printing. Page 1 of each brief uses the ten sector counts. The prior-role sentence on page 3 uses the private-sector rows of the experience table. Other prose and tables require editorial review when the snapshot changes. The two Excel workbooks are supplied as prebuilt files. The standard-library verifier compares every data tab with the published CSV values. It also checks that both PDFs match the HTML and PDF fingerprints recorded at print time.

With Node.js, Playwright and Chromium available, run the two commands below. Set `PLAYWRIGHT_CHANNEL=chrome` for a locally installed Chrome or `PYTHON` to select the Python executable. Use fonts that support both languages. The printer checks page fit and writes `reports/print-manifest.json`. Inspect all fourteen pages before releasing a new edition.

打印前先运行 `python project.py build`。简报首页十类去向与第三页的三项企业就业前经历均由 CSV 生成，其余文字和表格在换版时须另行核对。两份 Excel 提供预制成品，标准库校验命令会逐格对照所有数据页，也会核对网页和 PDF 在打印时记录的校验值。

需要重印时，请在有 Node.js、Playwright 和 Chromium 的环境下运行以下两条命令。使用本机 Chrome 时设置 `PLAYWRIGHT_CHANNEL=chrome`。可通过 `PYTHON` 指定 Python 可执行文件。请确保字体支持中英文，发布前查看全部十四页的排版。

```sh
node tools/print.mjs
node tests/browser.mjs
```

## Restricted input, optional / 私用资料的可选处理

Only for someone who already holds compatible English v4 input and has authority to process it. Both commands below read a local database outside this repository. They refuse existing output directories and make no network requests. These examples use fictional relative paths. The input is not shipped.

仅适用于已合法持有兼容英文第四版研究库且有权处理它的使用者。下列路径为示例。输入与新输出目录均在仓库外。工具不联网，不会覆盖现有目录。公开读者无需运行以下命令。

```sh
python project.py aggregate --source ../restricted/source.sqlite --out ../local-check
python project.py review --source ../restricted/source.sqlite --out ../local-review
```

**aggregate** runs fixed queries and writes candidate CSVs outside the project. Check the output against the [privacy process](PRIVACY.md), including free-text fields, small cells, versions and source permissions. Candidate exports are never promoted automatically. **review** creates an independent SQLite comparison with raw and proposed labels, flags, and short original text extracts, plus a summary file. The activities do not alter the input. Never publish review outputs or put them in Git. Review suggestions do not affect published counts unless explicitly adopted in a new, documented edition.

**aggregate** 只按固定查询输出候选 CSV。公开前按[隐私流程](PRIVACY.md)检查文本、稀有组合、版本差异及来源许可。**review** 独立生成带建议、标记、原文字段和摘要的私用对照文件。两者都不改动输入。不应将复核结果加入 Git 或对外发布。只有正式采纳并在新版说明后，调整建议才影响发布数字。
