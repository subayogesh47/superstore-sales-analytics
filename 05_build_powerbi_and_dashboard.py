"""Step 5: (a) star-schema CSVs for Power BI, (b) compact data cubes injected into the web dashboard."""
import json, pandas as pd
df = pd.read_csv("data/superstore_clean.csv", parse_dates=["order_date", "ship_date"])

# ---------- (a) Power BI star schema ----------
pb = "powerbi/"
dd = pd.DataFrame({"Date": pd.date_range(df.order_date.min().replace(month=1, day=1), df.order_date.max().replace(month=12, day=31))})
dd = dd.assign(Year=dd.Date.dt.year, Quarter="Q" + dd.Date.dt.quarter.astype(str), MonthNum=dd.Date.dt.month,
               Month=dd.Date.dt.strftime("%b"), YearMonth=dd.Date.dt.strftime("%Y-%m"))
dd.to_csv(pb + "dim_date.csv", index=False)
prod = df[["product_id", "product_name", "category", "sub_category"]].drop_duplicates().reset_index(drop=True)
prod.insert(0, "product_key", prod.index + 1)
prod.columns = ["ProductKey", "ProductID", "ProductName", "Category", "SubCategory"]; prod.to_csv(pb + "dim_product.csv", index=False)
cust = df[["customer_id", "customer_name", "segment"]].drop_duplicates("customer_id"); cust.columns = ["CustomerID", "CustomerName", "Segment"]
cust.to_csv(pb + "dim_customer.csv", index=False)
geo = df[["country", "region", "state", "city", "postal_code"]].drop_duplicates().reset_index(drop=True)
geo.insert(0, "GeoKey", geo.index + 1); geo.columns = ["GeoKey", "Country", "Region", "State", "City", "PostalCode"]; geo.to_csv(pb + "dim_geo.csv", index=False)
f = (df.merge(prod.rename(columns={"ProductID": "product_id", "ProductName": "product_name", "Category": "category", "SubCategory": "sub_category"}),
              on=["product_id", "product_name", "category", "sub_category"])
       .merge(geo.rename(columns={"Country": "country", "Region": "region", "State": "state", "City": "city", "PostalCode": "postal_code"}),
              on=["country", "region", "state", "city", "postal_code"]))
fact = f[["order_id", "order_date", "ship_date", "ship_mode", "customer_id", "ProductKey", "GeoKey", "sales", "quantity", "discount", "profit", "ship_days", "discount_band"]]
fact.columns = ["OrderID", "OrderDate", "ShipDate", "ShipMode", "CustomerID", "ProductKey", "GeoKey", "Sales", "Quantity", "Discount", "Profit", "ShipDays", "DiscountBand"]
assert len(fact) == len(df) and abs(fact.Sales.sum() - df.sales.sum()) < 1e-6
fact.to_csv(pb + "fact_sales.csv", index=False); print("Power BI tables:", len(fact), "fact rows")

# ---------- (b) dashboard cubes ----------
Y = sorted(df.year.unique().tolist()); R = sorted(df.region.unique()); C = sorted(df.category.unique())
B = ["No discount", "Low (0-20%)", "Medium (20-40%)", "High (40%+)"]
m = df.groupby(["year", "month", "region", "category"]).agg(s=("sales", "sum"), p=("profit", "sum"), n=("row_id", "size")).reset_index()
cube_m = [[Y.index(a), b, R.index(c), C.index(d), round(s), round(p), n] for a, b, c, d, s, p, n in m.itertuples(index=False)]
b = df.groupby(["year", "region", "category", "discount_band"]).agg(s=("sales", "sum"), p=("profit", "sum")).reset_index()
cube_b = [[Y.index(a), R.index(c), C.index(d), B.index(e), round(s), round(p)] for a, c, d, e, s, p in b.itertuples(index=False)]
data = json.dumps({"Y": Y, "R": R, "C": C, "B": B, "M": cube_m, "D": cube_b}, separators=(",", ":"))
tpl = open("dashboard/template.html", encoding="utf-8").read()
open("dashboard/index.html", "w", encoding="utf-8").write(tpl.replace("/*__DATA__*/null", data))
print(f"dashboard/index.html written ({len(tpl) + len(data):,} bytes)")
