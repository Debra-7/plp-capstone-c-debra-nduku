# Data

| Item | Detail |
|---|---|
| Source | World Health Organization (WHO) Global Tuberculosis Programme estimates, extracted with the getTBinR R package and published by TidyTuesday (2025-11-11) |
| Download | https://raw.githubusercontent.com/rfordatascience/tidytuesday/main/data/2025/2025-11-11/who_tb_data.csv |
| WHO data page | https://www.who.int/teams/global-tuberculosis-programme/data |
| Licence / terms | (c) WHO. Use is subject to WHO's data policy and terms and conditions, linked from the WHO data page |
| Date accessed | 10 December 2026 |
| Raw file | `raw/who_tb_data.csv` (5,117 rows, 18 columns, 2000-2023) |

## Tables (built in `tb.db` by the notebooks)
| Table | Grain | Key fields |
|---|---|---|
| `countries` | one row per country or territory (215) | `iso3`, `country`, `iso2`, `who_region` |
| `tb_estimates` | one row per country per year (5,117) | `iso3`, `year`, `report_date`, `population`, `incident_cases`, `incidence_100k`, `coverage_pct`, `missed_cases`, `deaths`, `mortality_100k` |

`report_date` is derived as 31 December of the reporting year. `missed_cases` = `incident_cases` x (1 - min(`coverage_pct`, 100) / 100).

## Ethics and Privacy Statement
- **Personal fields:** none. There are no names, identifiers, ages or patient records.
- **Sensitive subject:** TB is a health topic, and health information about individuals is sensitive personal data under the Kenya Data Protection Act. This project uses only published, national-level aggregate estimates.
- **Removed or pseudonymised:** nothing needed pseudonymising. `iso_numeric` is dropped as redundant.
- **Why outputs cannot identify individuals:** the smallest unit reported is a whole country in a year. Nothing is linked to person-level data.
- **Responsible use:** countries are ranked to direct support, not to blame. Figures are modelled estimates and should be checked with national programmes.
