-- Offline derivation from the restricted English v4 SQLite schema.
-- Each marker names an allow-listed output. No individual records are exportable.
-- Review text columns and small cells before any new public release.

-- table: cohorts
WITH samples AS (
  SELECT 'all' AS sample, * FROM main_sample
  UNION ALL SELECT 'panel', * FROM panel_sample
)
SELECT sample, year, COUNT(*) AS n,
  SUM(sector='Faculty title') AS faculty, SUM(sector='Postdoc') AS postdoc,
  SUM(sector='Private sector') AS private_sector,
  SUM(sector IN ('Government','Central bank','International organization')) AS public_sector,
  SUM(sector='University, title unknown') AS university_unspecified,
  SUM(has_cv) AS cv, SUM(prior>0) AS prior_work, SUM(pre>0) AS earlier_paper,
  SUM(same_year>0) AS same_year_paper, SUM(post>0) AS later_paper,
  SUM(early_articles>0) AS early_date_check
FROM samples GROUP BY sample,year ORDER BY sample,year;

-- table: sectors
SELECT sector, COUNT(*) AS n FROM main_sample GROUP BY sector ORDER BY n DESC,sector;

-- table: fields
SELECT "group" AS field, COUNT(DISTINCT program) AS programs, COUNT(*) AS n,
  SUM(sector='Faculty title') AS faculty, SUM(sector='Postdoc') AS postdoc,
  SUM(sector='Private sector') AS private_sector,
  SUM(sector IN ('Government','Central bank','International organization')) AS public_sector,
  SUM(has_cv) AS cv, SUM(prior>0) AS prior_work, SUM(pre>0) AS earlier_paper,
  SUM(post>0) AS later_paper
FROM main_sample GROUP BY "group" ORDER BY n DESC;

-- table: field_year
SELECT "group" AS field,year,COUNT(DISTINCT program) AS programs,COUNT(*) AS n,
  SUM(sector='Faculty title') AS faculty,SUM(sector='Postdoc') AS postdoc,
  SUM(sector='Private sector') AS private_sector,
  SUM(sector IN ('Government','Central bank','International organization')) AS public_sector
FROM main_sample GROUP BY "group",year ORDER BY "group",year;

-- table: countries
SELECT country,COUNT(DISTINCT school) AS schools,COUNT(DISTINCT program) AS programs,
  COUNT(*) AS n, SUM(sector='Faculty title') AS faculty,
  SUM(sector='Postdoc') AS postdoc,SUM(sector='Private sector') AS private_sector,
  SUM(sector IN ('Government','Central bank','International organization')) AS public_sector
FROM main_sample GROUP BY country ORDER BY n DESC;

-- table: paired
-- Average shares, not headcounts, within the same 117 matched university-year pairs.
WITH totals AS (
  SELECT school,year,"group" AS field,COUNT(*) AS n,
    AVG(sector='Faculty title') AS faculty,AVG(sector='Postdoc') AS postdoc,
    AVG(sector='Private sector') AS private_sector,
    AVG(sector IN ('Government','Central bank','International organization')) AS public_sector,
    AVG(sector='University, title unknown') AS university_unspecified
  FROM main_sample WHERE "group" IN ('Economics','ARE & applied')
  GROUP BY school,year,"group"
), matched AS (
 SELECT school,year FROM totals GROUP BY school,year HAVING COUNT(*)=2
)
SELECT field,COUNT(DISTINCT school) AS schools,COUNT(*) AS school_years,SUM(n) AS n,
 ROUND(AVG(faculty),10) AS faculty_share, ROUND(AVG(postdoc),10) AS postdoc_share,
 ROUND(AVG(private_sector),10) AS private_share,ROUND(AVG(public_sector),10) AS public_share,
 ROUND(AVG(university_unspecified),10) AS unspecified_share
FROM totals JOIN matched USING(school,year) GROUP BY field ORDER BY n DESC;

-- table: industries
SELECT industry,COUNT(*) AS n FROM main_sample
WHERE sector='Private sector' GROUP BY industry ORDER BY n DESC,industry;

-- table: employers
SELECT org_family AS employer, COUNT(*) AS n FROM main_sample
WHERE sector='Private sector' AND org_family IS NOT NULL GROUP BY org_family
HAVING COUNT(*)>=20 ORDER BY n DESC,employer LIMIT 10;

-- table: publications
SELECT w.timing,COUNT(DISTINCT m.pid) AS n,COUNT(*) AS article_links
FROM main_sample m JOIN works w ON w.pid=m.pid WHERE w.kind='Journal article'
GROUP BY w.timing ORDER BY CASE w.timing WHEN 'Before cohort' THEN 1 WHEN 'Cohort year' THEN 2 ELSE 3 END;

-- table: evidence
WITH buckets AS (
  SELECT *, CASE WHEN sector IN ('Government','Central bank','International organization')
      THEN 'Public institutions' WHEN sector IN ('Faculty title','Postdoc','Private sector')
      THEN sector ELSE 'Other destinations' END AS category FROM main_sample
)
SELECT category,COUNT(*) AS n,SUM(has_cv) AS cv,SUM(prior>0) AS prior_work,
  SUM(pre>0) AS earlier_paper,SUM(early_articles>0) AS early_date_check,
  SUM(post>0) AS later_paper
FROM buckets GROUP BY category ORDER BY CASE category WHEN 'Faculty title' THEN 1
WHEN 'Postdoc' THEN 2 WHEN 'Private sector' THEN 3 WHEN 'Public institutions' THEN 4 ELSE 5 END;

-- table: experience
-- Distinct placements in each category. One person may appear in multiple categories.
WITH job AS (
 SELECT DISTINCT m.pid,e.jobtype,CASE WHEN m.sector IN ('Faculty title','Postdoc','Private sector')
 THEN m.sector ELSE 'Other destinations' END AS destination
 FROM main_sample m JOIN experience e USING(pid)
)
SELECT destination, jobtype, COUNT(*) AS n FROM job
GROUP BY destination,jobtype HAVING COUNT(*)>=10 ORDER BY destination,n DESC,jobtype;

-- table: coverage
SELECT "group" AS field,COUNT(*) AS programs,SUM(panel) AS all_five,
 SUM(n2022>0) AS y2022,SUM(n2023>0) AS y2023,SUM(n2024>0) AS y2024,
 SUM(n2025>0) AS y2025,SUM(n2026>0) AS y2026,SUM(n-named) AS unnamed,
 SUM(inferred) AS inferred FROM programs GROUP BY "group" ORDER BY SUM(n) DESC;

-- table: programs
-- Institutional coverage only. No precise school headcounts, jobs or links.
SELECT school,dept AS department,country,"group" AS field,
  n2022>0 AS y2022,n2023>0 AS y2023,n2024>0 AS y2024,n2025>0 AS y2025,n2026>0 AS y2026
FROM programs ORDER BY school,dept,"group";

-- table: methodology
SELECT COUNT(*) AS records, COUNT(DISTINCT school) AS schools,COUNT(DISTINCT program) AS programs,
 SUM(is_inferred) AS inferred, SUM(name IS NULL) AS unnamed, SUM(has_cv) AS cv,
 SUM(evidence_route='Degree and appointment records') AS reconstructed,
 SUM(evidence_route='Advisor placement list') AS advisor,
 SUM(outcome_basis='Role continued at graduation') AS continued,
 SUM(degree_month IS NOT NULL) AS degree_months,
 SUM(month_basis='Doctoral end month in CV (proxy)') AS proxy_months,
 SUM(sector='Postdoc' AND later IS NOT NULL) AS postdocs_with_followup,
 SUM(sector='Faculty title' AND tenure='Tenure track or tenure stated') AS tenure_documented,
 (SELECT COUNT(*) FROM reverse_lookup) AS reverse_checks,
 (SELECT COUNT(*) FROM mapinator) AS registry_events,
 (SELECT COUNT(*) FROM placements WHERE scope='No destination') AS no_destination,
 (SELECT COUNT(*) FROM placements WHERE scope='Reverse lookup only') AS unconfirmed_leads,
 (SELECT COUNT(*) FROM placements WHERE scope='Market unverified') AS market_unverified,
 (SELECT COUNT(*) FROM placements WHERE scope='Market unverified'
        AND "group"='Finance, market unverified') AS finance_unverified,
 (SELECT COUNT(*) FROM us_coverage) AS us_benchmark,
 (SELECT COUNT(*) FROM us_coverage WHERE "any"=1) AS us_seen,
 (SELECT COUNT(*) FROM us_coverage WHERE n2022+n2023+n2024+n2025>0) AS us_seen_2022_25,
 SUM(country='US' AND year BETWEEN 2022 AND 2025) AS us_placements_2022_25,
 (SELECT SUM(total) FROM us_coverage) AS us_awards_2022_25,
 (SELECT COUNT(*) FROM us_coverage WHERE n2022+n2023+n2024+n2025>total) AS us_above_awards
FROM main_sample;

-- table: faculty
SELECT CASE appointment
  WHEN 'Visiting, adjunct or term professor' THEN 'Visiting, adjunct or term'
  WHEN 'Teaching, practice, clinical or extension professor' THEN 'Teaching, practice, clinical or extension'
  WHEN 'Research professor or tenure-track fellow' THEN 'Research professor or tenure-track fellow'
  ELSE 'Other faculty titles' END AS category, COUNT(*) AS n
FROM main_sample WHERE sector='Faculty title' GROUP BY category ORDER BY n DESC;
