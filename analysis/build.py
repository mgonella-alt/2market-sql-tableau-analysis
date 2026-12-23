"""Rebuild index.html from data/, sql/ and results/. Run analysis/run_queries.py first if the SQL changed."""
import html, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import dash, p_2market as p
from scenario import sentence

root = p.ROOT
TABLEAU = "https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1"
REPO = "https://github.com/mgonella-alt/2market-sql-tableau-analysis"

# the pandas figures must equal the SQL output
d = p.load()
q5 = pd.read_csv(root / "results/q5_income_fifths.csv")
f = d.groupby("fifth")
assert (f.spend.sum().values == q5.total_spend.values).all() and (f.Instagram_ad.sum().values == q5.instagram_leads.values).all()
q4 = pd.read_csv(root / "results/q4_spend_per_customer_by_age.csv")
assert (d.groupby("band", observed=False).spend.sum().values == q4.total_spend.values).all()
sc = pd.read_csv(root / "results/spend_and_leads_by_country.csv").set_index("country").total_spend
assert (d.groupby("Country").spend.sum().sort_index() == sc.sort_index()).all()

spec = p.spec()
out = root / "index.html"
dash.render(spec, out)
page = out.read_text(encoding="utf-8")
sql = (root / "sql/02_platform_and_product_analysis.sql").read_text()
q1b = sql[sql.index("-- Q1b"):sql.index("-- Q2a")].strip()
links = (f'<p class="lede" style="margin-top:8px;font-size:.9rem"><a href="{TABLEAU}">Interactive Tableau dashboard</a> · <a href="deck/{spec["slug"]}-findings.pdf">Findings deck (PDF)</a> · '
         f'<a href="report/2Market_Customer_Purchase_Analysis_Report.pdf">Coursework report (PDF)</a> · <a href="{REPO}">SQL and code</a></p>')
css = "<style>.lede a,.extra a{color:var(--accent)}.extra{margin-top:14px}.extra img{width:100%;border-radius:8px;border:1px solid var(--ring);margin-top:10px}.extra p{font-size:.9rem;margin-top:6px}.extra summary{cursor:pointer;color:var(--accent);font-weight:600;font-size:.9rem;margin-top:10px}.extra pre{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:8px;overflow:auto;font-size:.78rem;margin-top:8px}</style>\n</head>"
extra = (f'<div class="card extra"><h2>So what</h2><p>{html.escape(sentence(spec["scenario"]))} This assumes past conversions repeat and customers can be targeted by income or a close proxy.</p></div>\n'
         f'<div class="card extra"><h2>The Tableau dashboard</h2><p>My original coursework dashboard, with age and product filters. <a href="{TABLEAU}">Open it on Tableau Public</a>. Two known faults: the map colours Saudi Arabia instead of South Africa, because Tableau reads the code SA that way, and the spend-by-age chart leaves out the 11 customers aged over 80.</p>'
         f'<img src="images/tableau_dashboard_live.png" alt="2Market Customer Insights dashboard in Tableau" loading="lazy">'
         f'<details><summary>Show the SQL: top platform per country</summary><pre>{html.escape(q1b)}</pre></details></div>\n<footer>')
for old, new in [("</head>", css), (html.escape(spec["lede"]) + "</p>", html.escape(spec["lede"]) + "</p>\n  " + links), ("<footer>", extra)]:
    assert page.count(old) == 1, old
    page = page.replace(old, new)
out.write_text(page, encoding="utf-8")
print("Wrote", out)
for x in spec["insights"]:
    print(" -", x)
print("So what:", sentence(spec["scenario"]))
for r in spec["views"]["All markets"]["charts"][-1]["rows"]:
    print("  ", r)
