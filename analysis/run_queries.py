"""Load the cleaned 2Market CSVs into SQLite and run the project's SQL files.
Outputs one CSV per query into results/. Usage: python analysis/run_queries.py"""
import re, sqlite3, pathlib, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
con = sqlite3.connect(":memory:")
m = pd.read_csv(root/"data/marketing_data_clean.csv")
a = pd.read_csv(root/"data/ad_data_clean.csv", encoding="utf-8-sig")
m.columns = [c.lower() for c in m.columns]; a.columns = [c.lower() for c in a.columns]
m.to_sql("marketing_data", con, index=False); a.to_sql("ad_data", con, index=False)
names = {"01": ["view_joined_ads", "sample_joined_rows", "spend_and_leads_by_country"],
         "02": ["q1b_top_platform_by_country", "q2a_leads_by_marital_status",
                "q2b_top_platform_by_marital_status", "q3_product_spend_by_country"],
         "03": ["q4_spend_per_customer_by_age", "q5_income_fifths", "q6_children_at_home",
                "q7_top_platform_all_five"]}
out = root/"results"; out.mkdir(exist_ok=True)
for f in sorted((root/"sql").glob("*.sql")):
    stmts = [s.strip() for s in f.read_text().split(";") if re.sub(r"--[^\n]*", "", s).strip()]
    for stmt, name in zip(stmts, names[f.name[:2]]):
        if stmt.lstrip().upper().startswith(("CREATE",)) or re.sub(r"--[^\n]*\n","",stmt).strip().upper().startswith("CREATE"):
            con.execute(stmt); continue
        df = pd.read_sql_query(stmt, con)
        df.to_csv(out/f"{name}.csv", index=False)
        print(f"{name}: {len(df)} rows")
