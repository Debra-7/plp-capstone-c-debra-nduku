-- name: q1_africa_missed
-- Q1 (JOIN): Which African countries had the most missed TB cases in 2023?
SELECT c.country, e.incident_cases, e.coverage_pct, e.missed_cases, e.mortality_100k
FROM tb_estimates e
JOIN countries c ON c.iso3 = e.iso3
WHERE c.who_region = 'Africa' AND e.year = 2023
ORDER BY e.missed_cases DESC
LIMIT 10;

-- name: q2_region_coverage
-- Q2 (GROUP BY + HAVING): How does coverage differ by region among regions with over 100,000 cases?
SELECT c.who_region,
       SUM(e.incident_cases) AS incident_cases,
       SUM(e.missed_cases) AS missed_cases,
       ROUND(100.0 * (1 - SUM(e.missed_cases) / SUM(e.incident_cases)), 1) AS weighted_coverage_pct
FROM tb_estimates e
JOIN countries c ON c.iso3 = e.iso3
WHERE e.year = 2023 AND e.missed_cases IS NOT NULL
GROUP BY c.who_region
HAVING SUM(e.incident_cases) > 100000
ORDER BY weighted_coverage_pct;

-- name: q3_rank_in_region
-- Q3 (window RANK): The three countries with most missed cases in each region, 2023.
WITH ranked AS (
    SELECT c.who_region, c.country, e.missed_cases,
           RANK() OVER (PARTITION BY c.who_region ORDER BY e.missed_cases DESC) AS region_rank,
           ROUND(100.0 * e.missed_cases / SUM(e.missed_cases) OVER (PARTITION BY c.who_region), 1) AS pct_of_region
    FROM tb_estimates e
    JOIN countries c ON c.iso3 = e.iso3
    WHERE e.year = 2023 AND e.missed_cases IS NOT NULL
)
SELECT * FROM ranked WHERE region_rank <= 3 ORDER BY who_region, region_rank;

-- name: q4_kenya_trend
-- Q4 (window LAG): How has Kenya's incidence changed year on year since 2015?
SELECT year, incidence_100k, coverage_pct, deaths,
       ROUND(100.0 * (incidence_100k - LAG(incidence_100k) OVER (ORDER BY year))
             / LAG(incidence_100k) OVER (ORDER BY year), 1) AS incidence_yoy_pct
FROM tb_estimates
WHERE iso3 = 'KEN' AND year >= 2015
ORDER BY year;

-- name: q5_progress_since_2015
-- Q5 (self-join): Which high-burden African countries cut incidence least since 2015?
SELECT c.country, a.incidence_100k AS incidence_2015, b.incidence_100k AS incidence_2023,
       ROUND(100.0 * (b.incidence_100k - a.incidence_100k) / a.incidence_100k, 1) AS change_pct
FROM tb_estimates a
JOIN tb_estimates b ON b.iso3 = a.iso3 AND b.year = 2023
JOIN countries c ON c.iso3 = a.iso3
WHERE a.year = 2015 AND c.who_region = 'Africa' AND b.incident_cases >= 20000
ORDER BY change_pct DESC;

-- name: q6_africa_share
-- Q6 (conditional aggregation): What share of the world's TB cases and deaths is in Africa?
SELECT e.year,
       ROUND(100.0 * SUM(CASE WHEN c.who_region = 'Africa' THEN e.incident_cases ELSE 0 END) / SUM(e.incident_cases), 1) AS africa_case_share_pct,
       ROUND(100.0 * SUM(CASE WHEN c.who_region = 'Africa' THEN e.deaths ELSE 0 END) / SUM(e.deaths), 1) AS africa_death_share_pct
FROM tb_estimates e
JOIN countries c ON c.iso3 = e.iso3
GROUP BY e.year
ORDER BY e.year;
