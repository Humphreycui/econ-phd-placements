-- Run each query in data/placements.sqlite. No private input is required.
-- 以下查询在公开版汇总库上运行，不需要个人档案。

-- (1) Trends within the same 125 programs. 固定 125 个项目的五届趋势。
SELECT year, n, round(100*faculty_rate,1) AS faculty_pct,
       round(100*postdoc_rate,1) AS postdoc_pct,
       round(100*private_rate,1) AS private_pct
FROM cohort_rates WHERE sample='panel' ORDER BY year;

-- (2) Percentage-point differences, applied minus economics. 同校同届，应用组减经济学组。
SELECT schools,school_years,round(faculty_pp,1) AS faculty_pp,
       round(postdoc_pp,1) AS postdoc_pp,round(private_pp,1) AS private_pp
FROM matched_difference;

-- (3) Coverage in Canada. 加拿大博士项目中五届均有去向记录的项目。
SELECT school,department,field FROM program_coverage
WHERE country='CA' AND observed_years=5 ORDER BY school,department;

-- (4) A difference in evidence availability matters for interpretation. 各去向的简历及论文资料覆盖率。
SELECT category,n,round(100*cv_rate,1) AS cv_pct,
       round(100*earlier_paper_rate,1) AS prior_publication_pct
FROM evidence_rates ORDER BY n DESC;

-- (5) Industry composition among private-sector jobs. 企业首职各行业占比。
SELECT industry,n,round(100.0*n/(SELECT sum(n) FROM industries),1) AS private_pct
FROM industries ORDER BY n DESC;

-- (6) Program-year coverage. 以有至少一条去向记录的项目与年份组合计算覆盖率。
SELECT field,programs,all_five,y2022+y2023+y2024+y2025+y2026 AS observed,
       round(100.0*(y2022+y2023+y2024+y2025+y2026)/(5*programs),1) AS coverage_pct
FROM coverage ORDER BY programs DESC;

-- (7) Compare the four-year benchmark window with the five-year study.
-- 核对四年与五年能查到去向的美国学校数。不要将去向和学位总数之比当作学生覆盖率。
SELECT count(DISTINCT CASE WHEN y2022+y2023+y2024+y2025>0 THEN school END) AS observed_2022_25,
       count(DISTINCT school) AS observed_2022_26 FROM programs WHERE country='US';
SELECT us_placements_2022_25, us_awards_2022_25, us_above_awards FROM methodology;
