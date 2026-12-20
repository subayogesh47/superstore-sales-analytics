"""Step 3: load cleaned data into SQLite, run every query in 03_queries.sql, export results to CSV."""
import sqlite3, re, pandas as pd
df = pd.read_csv("data/superstore_clean.csv")
for c in ("order_date", "ship_date"): df[c] = df[c].str[:10]
con = sqlite3.connect("superstore.db")
df.to_sql("orders", con, if_exists="replace", index=False)
for ix in ("year", "region", "category", "sub_category", "discount_band", "state"):
    con.execute(f"CREATE INDEX IF NOT EXISTS ix_{ix} ON orders({ix})")
con.commit()
print(f"Loaded {len(df):,} rows into table 'orders' (superstore.db)")
blocks = re.split(r"^-- name: (\w+)\s*$", open("03_queries.sql").read(), flags=re.M)[1:]
for name, sql in zip(blocks[::2], blocks[1::2]):
    res = pd.read_sql_query(sql, con); res.to_csv(f"sql_results/{name}.csv", index=False)
    print(f"[ok] {name}: {len(res)} rows")
con.close()
