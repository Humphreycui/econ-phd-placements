-- Rates are fractions of documented placements, not employment probabilities.
CREATE VIEW cohort_rates AS
SELECT sample,year,n,1.0*faculty/n AS faculty_rate,1.0*postdoc/n AS postdoc_rate,
       1.0*private_sector/n AS private_rate,1.0*public_sector/n AS public_rate,
       1.0*cv/n AS cv_rate,1.0*earlier_paper/n AS earlier_paper_rate
FROM cohorts;

CREATE VIEW field_rates AS
SELECT field,year,n,programs,1.0*faculty/n AS faculty_rate,1.0*postdoc/n AS postdoc_rate,
       1.0*private_sector/n AS private_rate,1.0*public_sector/n AS public_rate
FROM field_year;

CREATE VIEW program_coverage AS
SELECT school,department,country,field,y2022+y2023+y2024+y2025+y2026 AS observed_years,
       y2022,y2023,y2024,y2025,y2026
FROM programs;

CREATE VIEW matched_difference AS
SELECT a.schools,a.school_years,
       (a.faculty_share-e.faculty_share)*100 AS faculty_pp,
       (a.postdoc_share-e.postdoc_share)*100 AS postdoc_pp,
       (a.private_share-e.private_share)*100 AS private_pp,
       (a.public_share-e.public_share)*100 AS public_pp
FROM paired a JOIN paired e ON a.field='ARE & applied' AND e.field='Economics';

CREATE VIEW evidence_rates AS
SELECT category,n,1.0*cv/n AS cv_rate,1.0*prior_work/n AS prior_work_rate,
       1.0*earlier_paper/n AS earlier_paper_rate,
       1.0*early_date_check/n AS early_date_check_rate,
       1.0*later_paper/n AS later_paper_rate
FROM evidence;
