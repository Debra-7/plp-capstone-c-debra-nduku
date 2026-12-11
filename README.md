# Closing Africa's tuberculosis detection gap
PLP Data Analytics Capstone, Track C (Public Health)

![Dashboard](reports/dashboard.png)

## Business problem
A regional health programme can fund extra TB case finding in only some countries. Which should come first?

## Key findings (WHO estimates, 2023)
- Africa's treatment coverage rose from 47% (2015) to 74%, but about 666,000 people with TB were missed.
- Nigeria, DR Congo, Angola, South Africa and Ethiopia account for 56% of the missed cases.
- Since 2015 Africa's incidence rate fell 23% and its death rate 52%, short of the 2025 milestones (50% and 75%).
- Median coverage was 72% in African countries and 87% elsewhere (Mann-Whitney U, p = 0.001).

## Tools
Python, pandas, NumPy, SciPy, Matplotlib, Seaborn, SQLite (SQL), Excel (openpyxl), ReportLab, Jupyter.

## Repository structure
```
data/        raw file, data notes, ethics statement
src/         cleaning.py, analysis.py, make_reports.py
notebooks/   01_cleaning, 02_eda, 03_analysis
sql/         queries.sql
reports/     executive summary, dashboard, slides, stakeholder Excel file
docs/        project brief
```

## How to run
```bash
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/01_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_eda.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_analysis.ipynb
python src/make_reports.py
```

## Dashboard
Static one-page report: [reports/dashboard.png](reports/dashboard.png)

Live dashboard: https://datastudio.google.com/s/nLEv88EITqQ

## Data
See [data/README.md](data/README.md) for source, terms and the ethics statement.

## Author
[DEBRA NDUKU] | [ndukudebrah07@gmail.com] | [www.linkedin.com/in/debra-nduku-371a29278]
