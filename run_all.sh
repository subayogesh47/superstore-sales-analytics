#!/usr/bin/env bash
# Rebuilds every deliverable from data/superstore_raw.csv
set -e
python 01_clean_data.py                    # clean + feature engineering -> data/superstore_clean.csv
python 03_run_sql.py                       # SQLite database + query results -> sql_results/
python 04_build_excel.py                   # Excel report -> excel/
python 05_build_powerbi_and_dashboard.py   # Power BI tables + web dashboard -> powerbi/, dashboard/index.html
jupyter nbconvert --to notebook --execute 02_analysis.ipynb --output 02_analysis.ipynb   # re-run notebook
echo "Done. Open dashboard/index.html in a browser."
