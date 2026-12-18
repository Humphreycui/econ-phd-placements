# Economics PhD placements in the US and Canada

[简体中文](README.zh-CN.md) · **[Explore the dashboard](https://humphreycui.github.io/econ-phd-placements/?lang=en)** · [Download the offline edition](https://github.com/Humphreycui/econ-phd-placements/releases/download/v4.0.0/econ-phd-placements-v4-public.zip) · [Data dictionary](docs/DICTIONARY.md)

**Where did economics PhDs take their first jobs?** This study follows 5,939 documented placements from 259 doctoral programs at 162 universities in the United States and Canada. It covers economics, agricultural and resource economics (ARE), applied economics and selected interdisciplinary graduates on the economics job market. Destinations are worldwide.

> **2026 is preliminary.** Only 161 of 259 programs have a 2026 record. The sample describes disclosed jobs. It cannot tell us the employment rate, how many graduates went unreported or how many secured tenure-track positions.

[![English dashboard with shares of four first destinations and annual cohort sizes](docs/preview-en.png)](https://humphreycui.github.io/econ-phd-placements/?lang=en)

## Start here

Open the dashboard online, or extract the offline edition and open `index.html` in a browser. Switch between English and Chinese, compare the full sample with the same 125 programs across five cohorts, or search a program and export the filtered list. Keep the folders together for downloads.

| What you need | English | 简体中文 |
| --- | --- | --- |
| Seven-page brief | [PDF](https://humphreycui.github.io/econ-phd-placements/reports/en/brief.pdf) · [HTML](https://humphreycui.github.io/econ-phd-placements/reports/en/brief.html) | [PDF](https://humphreycui.github.io/econ-phd-placements/reports/zh-CN/brief.pdf) · [HTML](https://humphreycui.github.io/econ-phd-placements/reports/zh-CN/brief.html) |
| Workbook with charts and 15 data tabs | [Excel](https://humphreycui.github.io/econ-phd-placements/reports/en/placements.xlsx) | [Excel](https://humphreycui.github.io/econ-phd-placements/reports/zh-CN/placements.xlsx) |
| Common research data | [SQLite](https://humphreycui.github.io/econ-phd-placements/data/placements.sqlite) · [15 CSV files](https://humphreycui.github.io/econ-phd-placements/data/all-tables.zip) | [汇总数据库](https://humphreycui.github.io/econ-phd-placements/data/placements.sqlite) · [全部 CSV](https://humphreycui.github.io/econ-phd-placements/data/all-tables.zip) |

Both languages describe a single study. School and program names keep their source spelling. The directory shows whether each program has a recorded placement in each year. It omits the identities and jobs of individuals.

## Three results worth exploring

- **1,896** placements had faculty titles (31.9%), **1,275** began with postdocs (21.5%) and **1,268** entered the private sector (21.4%). Faculty includes short-term and visiting roles. See [all ten destinations](data/tables/sectors.csv).
- **34.0% vs 14.2%** of first jobs were postdocs in ARE and applied economics versus economics when comparing programs in the same university and year. We give each of 117 pairs at 32 universities equal weight. This difference is descriptive. See [matched comparisons](data/tables/paired.csv).
- **1,088** records had evidence of a journal article in an earlier calendar year. **2,892** had matched CVs. Evidence is uneven across job types. Missing matches cannot establish that someone had no experience or paper. See [evidence by destination](data/tables/evidence.csv).

Of 142 US benchmark schools, 135 have an observed placement for 2022–25. Including 2026 raises that count to 137. The US comparison counts 4,588 recorded placements and 5,797 IPEDS research doctorates in selected fields for 2022–25. Placements exceed degrees at 15 schools. Field definitions and reporting years differ. Dividing the two totals cannot measure student coverage.

## Use the data

The [CSV files](data/tables/) are the public inputs. The SQLite database contains 15 tables and five views. Try this query, or open the [SQL examples](sql/examples.sql).

```sql
SELECT year, n, ROUND(100 * postdoc_rate, 1) AS postdoc_pct
FROM cohort_rates
WHERE sample = 'panel'
ORDER BY year;
```

With Python 3.10 or newer, the following commands need no third-party packages. Run checksums on an untouched copy before rebuilding.

```sh
python project.py checksums
python project.py summary
python project.py build
python project.py verify
python -m unittest discover -s tests
```

[Reproduction guide](docs/REPRODUCING.md) · [Methods and limits](docs/METHODS.md) · [Field definitions](docs/DICTIONARY.md) · [Source credits](docs/SOURCES.md) · [Change log](CHANGELOG.md)

The public files reproduce the dashboard, tables, views and derived comparisons. Independent verification of each match requires access to the underlying records. The project does not redistribute personal records, upstream lists, individual CV links or inferred identities.

## Cite, contribute and reuse

[Release 4.0.0](https://github.com/Humphreycui/econ-phd-placements/releases/tag/v4.0.0) · [Aggregate corrections](https://github.com/Humphreycui/econ-phd-placements/issues/new/choose) · [Report a potential disclosure privately](https://github.com/Humphreycui/econ-phd-placements/security/advisories/new)

Economics PhD Placements contributors (2026). *Economics PhD placements in the United States and Canada, 2022–2026*. Public edition 4.0.0, research snapshot 17 December 2026. [Citation file](CITATION.cff) · [BibTeX](CITATION.bib)

Original software uses the [MIT licence](LICENSE). Original documentation and the project's own rights in the selection and arrangement of the aggregate tables use [CC BY 4.0, within the stated scope](DATA-LICENSE.md). Third-party sources retain their own terms.

Please follow the [contribution guide](CONTRIBUTING.md) for aggregate corrections. Read the [privacy and removal process](docs/PRIVACY.md) before contacting the maintainer about a person. Keep personal details out of public issues and commits.
