# Superstore Sales Analytics: end-to-end data analytics project

**Live dashboard:** _add your GitHub Pages link here after deploying (steps below)_

Analysis of 9,994 real retail order lines (2014-2017) to find where the business makes and loses money. The project covers the full analyst workflow: cleaning, exploration, SQL, Excel reporting, a Power BI model, and a live interactive dashboard.

| Layer | Tools | Files |
|---|---|---|
| Cleaning and features | Python, Pandas, NumPy | `01_clean_data.py` |
| Exploratory analysis | Pandas, Matplotlib, Seaborn | `02_analysis.ipynb` |
| SQL | SQLite, window functions, CTEs | `03_queries.sql`, `03_run_sql.py`, `superstore.db`, `sql_results/` |
| Excel report | openpyxl, 153 live formulas, charts | `excel/Superstore_Sales_Report.xlsx` |
| Power BI | star schema, DAX measures | `powerbi/` (CSVs + build guide) |
| Live dashboard | HTML, JavaScript, Chart.js | `dashboard/index.html` |

## Key findings
- **Discounts are the biggest profit leak.** Lines with no discount never lose money; 90% of lines at 20-40% discount and 100% at 40%+ do. Lines discounted above 20% (13.9% of all lines) lost $135K against $286K total profit.
- **Furniture earns a 2.5% margin** (Tables lose $17.7K), against about 17% for Technology and Office Supplies.
- **Central is the weakest region** (7.9% margin) and gives the highest average discount (24%, against 11% in the West).
- **Texas, Ohio, Pennsylvania and Illinois lose about $71K combined**, with 33-39% average discounts.
- **Sales peak in September, November and December**; 2017 sales grew 20% but at a slightly lower margin.

**Recommendation:** cap discounts at 20% unless approved. It is the largest profit lever in the data.

## Data cleaning highlights
- Two mixed date formats standardized, and validated as month-first using ship-date gaps (0-7 days) and Order ID years.
- Encoding fixed (Latin-1), column names standardized, duplicates and nulls checked (none).
- 1,168 profit outliers flagged but kept, since large orders are real business.

## Run it
```bash
pip install -r requirements.txt
./run_all.sh          # rebuilds everything from data/superstore_raw.csv
```
Then open `dashboard/index.html` in a browser (it needs internet for the Chart.js library).

## Deploy the dashboard free (GitHub Pages)
1. Create a GitHub repo and upload this whole folder.
2. Settings > Pages > Source: **Deploy from a branch**, branch `main`, folder `/ (root)`.
3. Your dashboard will be at `https://<your-username>.github.io/<repo-name>/dashboard/`. Paste that link at the top of this README and on your resume.

## Resume bullets
- Cleaned and analyzed 10K retail orders with Pandas/NumPy, resolving mixed date formats and validating results against SQL and Excel (all totals reconcile to the cent).
- Identified that discounts above 20% caused $135K in losses (equal to 47% of total profit), and recommended a discount cap.
- Wrote 11 SQL queries (CTEs, window functions, NTILE, LAG) and built an interactive web dashboard plus Excel and Power BI reports.

_Data: public Superstore sample dataset._

![Power BI dashboard](powerbi/powerbi_dashboard.png)
