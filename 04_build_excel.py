"""Step 4: Excel report with live SUMIFS formulas over a Data sheet, KPI cards and charts."""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.utils import get_column_letter as L

df = pd.read_csv("data/superstore_clean.csv", parse_dates=["order_date"])
cols = ["order_id","order_date","ship_mode","segment","state","region","category","sub_category",
        "product_name","sales","quantity","discount","profit","year","discount_band"]
d = df[cols]; N = len(d) + 1
F = lambda **k: Font(name="Arial", **k)
HDR = PatternFill("solid", fgColor="1F3A5F"); BAND = PatternFill("solid", fgColor="EEF3F9")
USD, PCT = '$#,##0;($#,##0);-', '0.0%;-0.0%;-'
wb = Workbook()

# ---- Data sheet
ws = wb.active; ws.title = "Data"
ws.append([c.replace("_", " ").title() for c in cols])
for r in d.itertuples(index=False): ws.append([x.to_pydatetime() if hasattr(x, "to_pydatetime") else x for x in r])
for c in ws[1]: c.font, c.fill = F(bold=True, color="FFFFFF"), HDR
for row in ws.iter_rows(min_row=2):
    for c in row: c.font = F()
    row[1].number_format = "yyyy-mm-dd"; row[9].number_format = row[12].number_format = '#,##0.00'
for i, w in enumerate([16,12,14,13,16,10,16,14,42,11,9,9,11,7,16], 1): ws.column_dimensions[L(i)].width = w
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:{L(len(cols))}{N}"
rng = lambda col: f"Data!${col}$2:${col}${N}"
S, P, Q, YR, RG, CT, SC, DB = rng("J"), rng("M"), rng("K"), rng("N"), rng("F"), rng("G"), rng("H"), rng("O")

def table(name, title, key_title, keys, keyrng, note=None):
    t = wb.create_sheet(name); t["A1"] = title; t["A1"].font = F(bold=True, size=14, color="1F3A5F")
    for j, h in enumerate([key_title, "Sales ($)", "Profit ($)", "Profit margin", "Units sold"], 1):
        c = t.cell(3, j, h); c.font, c.fill = F(bold=True, color="FFFFFF"), HDR; c.alignment = Alignment(horizontal="center")
    for i, k in enumerate(keys, 4):
        t.cell(i, 1, k).font = F(bold=True)
        t.cell(i, 2, f"=SUMIFS({S},{keyrng},$A{i})").number_format = USD
        t.cell(i, 3, f"=SUMIFS({P},{keyrng},$A{i})").number_format = USD
        t.cell(i, 4, f"=IFERROR(C{i}/B{i},0)").number_format = PCT
        t.cell(i, 5, f"=SUMIFS({Q},{keyrng},$A{i})").number_format = '#,##0'
        for j in range(2, 6): t.cell(i, j).font = F()
        if i % 2: [setattr(t.cell(i, j), "fill", BAND) for j in range(1, 6)]
    e = 3 + len(keys); tr = e + 1
    t.cell(tr, 1, "Total").font = F(bold=True)
    for j, fmt in ((2, USD), (3, USD), (5, '#,##0')):
        t.cell(tr, j, f"=SUM({L(j)}4:{L(j)}{e})").number_format = fmt; t.cell(tr, j).font = F(bold=True)
    t.cell(tr, 4, f"=IFERROR(C{tr}/B{tr},0)").number_format = PCT; t.cell(tr, 4).font = F(bold=True)
    if note: t.cell(tr + 2, 1, note).font = F(italic=True, color="666666")
    for j, w in enumerate([22,15,15,14,12], 1): t.column_dimensions[L(j)].width = w
    return t, e

def chart(t, e, title, anchor, kind="bar", cols_=(2, 3), horizontal=False, h=7.5, w=15):
    ch = BarChart() if kind == "bar" else LineChart()
    if kind == "bar": ch.type = "bar" if horizontal else "col"
    for c in cols_: ch.add_data(Reference(t, min_col=c, min_row=3, max_row=e), titles_from_data=True)
    ch.set_categories(Reference(t, min_col=1, min_row=4, max_row=e))
    ch.title = title; ch.height, ch.width = h, w; ch.roundedCorners = False
    ch.legend.overlay = False; ch.x_axis.delete = False; ch.y_axis.delete = False
    ch.y_axis.numFmt = '$#,##0'
    t.add_chart(ch, anchor)

ty, ey = table("By Year", "Sales and profit by year", "Year", sorted(d.year.unique()), YR)
tc, ec = table("By Category", "Performance by category", "Category", sorted(d.category.unique()), CT)
tr_, er = table("By Region", "Performance by region", "Region", sorted(d.region.unique()), RG)
subs = d.groupby("sub_category").profit.sum().sort_values().index.tolist()
ts, es = table("By Sub-Category", "Performance by sub-category (sorted by profit, low to high)", "Sub-category", subs, SC,
               "Sort order is a snapshot from the Python analysis; values are live formulas.")
bands = ["No discount", "Low (0-20%)", "Medium (20-40%)", "High (40%+)"]
td, ed = table("Discount Impact", "Discounts vs profit", "Discount band", bands, DB,
               "Key finding: profit turns negative above 20% discount.")
chart(ty, ey, "Sales and profit by year", "G3"); chart(tc, ec, "Profit by category", "G3", cols_=(3,))
chart(tr_, er, "Sales and profit by region", "G3"); chart(ts, es, "Profit by sub-category", "G3", cols_=(3,), horizontal=True, h=11)
chart(td, ed, "Profit by discount band", "G3", cols_=(3,))

# ---- Top / bottom products (values from SQL queries q04 / q05)
tp = wb.create_sheet("Top & Bottom Products"); tp["A1"] = "Best and worst products by total profit"
tp["A1"].font = F(bold=True, size=14, color="1F3A5F")
tp["A2"] = "Source: SQL queries q04 and q05 (03_queries.sql) run on superstore.db; values, not formulas."; tp["A2"].font = F(italic=True, color="666666")
r = 4
for lbl, f in (("Top 10 by profit", "sql_results/q04_top10_products_by_profit.csv"), ("Bottom 10 (loss-making)", "sql_results/q05_bottom10_loss_making_products.csv")):
    tp.cell(r, 1, lbl).font = F(bold=True, size=12); r += 1
    q = pd.read_csv(f)[["product_name", "category", "sales", "profit"]]
    for j, h in enumerate(["Product", "Category", "Sales ($)", "Profit ($)"], 1):
        c = tp.cell(r, j, h); c.font, c.fill = F(bold=True, color="FFFFFF"), HDR
    for row in q.itertuples(index=False):
        r += 1
        for j, v in enumerate(row, 1):
            c = tp.cell(r, j, v); c.font = F(); c.number_format = USD if j > 2 else "General"
    r += 3
for j, w in enumerate([62, 18, 14, 14], 1): tp.column_dimensions[L(j)].width = w

# ---- Dashboard (first sheet)
db = wb.create_sheet("Dashboard", 0); db.sheet_view.showGridLines = False
db["B2"] = "Superstore Sales Dashboard, 2014-2017"; db["B2"].font = F(bold=True, size=18, color="1F3A5F")
db["B3"] = "All figures are live formulas over the Data sheet."; db["B3"].font = F(italic=True, color="666666")
kp = [("Total sales", f"=SUM({S})", USD), ("Total profit", f"=SUM({P})", USD),
      ("Profit margin", "=IFERROR(D6/B6,0)", PCT),
      ("Order lines", f"=COUNTA({rng('A')})", '#,##0'),
      ("Loss-making lines", f'=COUNTIF({P},"<0")/H6', PCT)]
# layout: labels row 5, values row 6
for i, (lab, f, nf) in enumerate(kp):
    col = 2 + i * 2
    lc = db.cell(5, col, lab); lc.font = F(bold=True, color="FFFFFF"); lc.fill = HDR; lc.alignment = Alignment(horizontal="center")
    db.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col + 1)
    vc = db.cell(6, col, f); vc.number_format = nf; vc.font = F(bold=True, size=16); vc.alignment = Alignment(horizontal="center")
    db.merge_cells(start_row=6, start_column=col, end_row=6, end_column=col + 1)
    db.cell(5, col + 1).fill = HDR
for c in ("B","C","D","E","F","G","H","I","J","K"): db.column_dimensions[c].width = 13
db["B8"] = "Key insights"; db["B8"].font = F(bold=True, size=12, color="1F3A5F")
ins = ["Discounts above 20% turn profit negative: no-discount lines never lose money, 100% of 40%+ lines do (see Discount Impact).",
       "Furniture earns a 2.5% margin and Tables lose money (see By Category and By Sub-Category).",
       "Central has the lowest margin of the four regions, driven by the highest average discount (see By Region).",
       "Insights come from the Python notebook (02_analysis.ipynb) and SQL queries (03_queries.sql)."]
for i, t_ in enumerate(ins): db.cell(9 + i, 2, "- " + t_).font = F()
c1 = BarChart(); c1.type = "col"
for c in (2, 3): c1.add_data(Reference(ty, min_col=c, min_row=3, max_row=ey), titles_from_data=True)
c1.set_categories(Reference(ty, min_col=1, min_row=4, max_row=ey)); c1.title = "Sales and profit by year"
c2 = BarChart(); c2.type = "col"; c2.add_data(Reference(td, min_col=3, min_row=3, max_row=ed), titles_from_data=True)
c2.set_categories(Reference(td, min_col=1, min_row=4, max_row=ed)); c2.title = "Profit by discount band"
for ch, anc in ((c1, "B14"), (c2, "G14")):
    ch.height, ch.width = 8, 12; ch.roundedCorners = False; ch.legend.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False; ch.y_axis.numFmt = '$#,##0'; db.add_chart(ch, anc)
wb.save("excel/Superstore_Sales_Report.xlsx"); print("saved")
