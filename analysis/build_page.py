"""Builds index.html from results/ and sql/. Usage: python analysis/build_page.py"""
import json, html, pathlib, pandas as pd
root = pathlib.Path(__file__).resolve().parents[1]
R = lambda n: pd.read_csv(root/f"results/{n}.csv")
country = R("spend_and_leads_by_country")
names = {"SP":"Spain","SA":"South Africa","CA":"Canada","AUS":"Australia","IND":"India","GER":"Germany","US":"United States","ME":"Montenegro"}
country["name"] = country.country.map(names)
mar = R("q2a_leads_by_marital_status")
mar = mar[~mar.marital_status.isin(["Absurd","YOLO","Alone"])]
q1b = R("q1b_top_platform_by_country"); q1b = q1b[q1b.total_leads > 0]
q2b = R("q2b_top_platform_by_marital_status"); q2b = q2b[(q2b.total_leads > 0) & ~q2b.marital_status.isin(["Absurd","YOLO","Alone"])]
sql2 = (root/"sql/02_platform_and_product_analysis.sql").read_text()
q1b_sql = sql2[sql2.index("-- Q1b"):sql2.index("-- Q2a")].strip()
sql1 = (root/"sql/01_join_view_and_country_summary.sql").read_text().strip()
def table(df):
    h = "".join(f"<th>{html.escape(str(c))}</th>" for c in df.columns)
    rows = "".join("<tr>"+"".join(f"<td>{html.escape(f'{v:,}' if isinstance(v,(int,)) else str(v))}</td>" for v in r)+"</tr>" for r in df.itertuples(index=False))
    return f"<table><thead><tr>{h}</tr></thead><tbody>{rows}</tbody></table>"
data = {
 "countries": country.name.tolist(), "spend": country.total_spend.tolist(),
 "tw": country.twitter_leads.tolist(), "ig": country.instagram_leads.tolist(), "fb": country.facebook_leads.tolist(),
 "mar": mar.marital_status.tolist(), "mtw": mar.twitter_leads.tolist(), "mig": mar.instagram_leads.tolist(), "mfb": mar.facebook_leads.tolist(),
}
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>2Market: Customer and Advertising Analysis (SQL + Tableau)</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js"></script>
<style>
:root{{--bg:#f6f7f9;--card:#fff;--ink:#1a1d23;--mute:#5d6470;--line:#e3e6eb;--a:#2563eb;--b:#f97316;--c:#10b981}}
*{{box-sizing:border-box}}body{{margin:0;font-family:Inter,Segoe UI,system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5}}
.wrap{{max-width:1120px;margin:0 auto;padding:28px 20px 60px}}
.eyebrow{{color:var(--a);font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}}
h1{{font-size:30px;margin:6px 0 8px}}h2{{font-size:20px;margin:36px 0 12px}}p.lede{{color:var(--mute);max-width:760px;margin:0}}
.meta{{color:var(--mute);font-size:13px;margin-top:10px}}.meta a{{color:var(--a)}}
.kpis{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:22px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}}
.kpi .l{{font-size:12px;color:var(--mute)}}.kpi .v{{font-size:26px;font-weight:700}}.kpi .s{{font-size:12px;color:var(--mute)}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.full{{grid-column:1/-1}}
.card h3{{margin:0 0 2px;font-size:15px}}.card .sub{{font-size:12px;color:var(--mute);margin-bottom:8px}}
img.shot{{width:100%;border-radius:8px;border:1px solid var(--line)}}
ul.f{{margin:0;padding-left:18px}}ul.f li{{margin:6px 0}}
details{{margin-top:10px}}summary{{cursor:pointer;color:var(--a);font-weight:600;font-size:14px}}
pre{{background:#0f172a;color:#e2e8f0;padding:14px;border-radius:8px;overflow:auto;font-size:12.5px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}}th{{color:var(--mute);font-weight:600}}
.tag{{display:inline-block;background:#eef2ff;color:#3730a3;border-radius:999px;padding:2px 10px;font-size:12px;margin:2px 4px 2px 0}}
footer{{margin-top:40px;color:var(--mute);font-size:13px}}footer a{{color:var(--a)}}
@media(max-width:760px){{.kpis{{grid-template-columns:1fr 1fr}}.grid{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<div class="eyebrow">Marketing analytics · SQL + Tableau</div>
<h1>2Market: Customer and Advertising Analysis</h1>
<p class="lede">Which customers spend the most at 2Market, and which advertising platform brings in leads in each market? 2,216 supermarket customers joined to their ad responses in SQL, then explored in a Tableau dashboard.</p>
<div class="meta">Michael Gonella · LSE Data Analytics Career Accelerator, Course 1 · <a href="https://github.com/mgonella-alt/2market-sql-tableau-analysis">Repository</a> · <a href="report/2Market_Customer_Purchase_Analysis_Report.pdf">Report (PDF)</a> · <a href="https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1"><b>Interactive Tableau dashboard</b></a> · <a href="tableau/2Market_Customer_Insights.twbx">Tableau workbook</a></div>
<div class="kpis">
<div class="card kpi"><div class="l">Customers</div><div class="v">2,216</div><div class="s">8 countries</div></div>
<div class="card kpi"><div class="l">Spain's share of spend</div><div class="v">49%</div><div class="s">659,557 of 1,345,279</div></div>
<div class="card kpi"><div class="l">Alcohol's share of spend</div><div class="v">50%</div><div class="s">meat is a further 28%</div></div>
<div class="card kpi"><div class="l">Top-spending age group</div><div class="v">45–54</div><div class="s">733 customers · 28% of spend</div></div>
</div>
<h2>Tableau dashboard</h2>
<div class="card"><img class="shot" src="images/tableau_dashboard.png" alt="2Market Customer Insights Tableau dashboard"><div class="sub" style="margin-top:8px">Built in Tableau: spend by age group, sales by country map, product categories by spend, customer count by age group, with age and product filters. <a href="https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1"><b>Open the interactive version on Tableau Public</b></a>.</div></div>
<h2>What the SQL shows</h2>
<div class="grid">
<div class="card full"><h3>Spend by country</h3><div class="sub">From <code>spend_and_leads_by_country</code>: total spend across six product categories</div><canvas id="c1" height="90"></canvas></div>
<div class="card"><h3>Ad conversions by platform and country</h3><div class="sub">Twitter, Instagram and Facebook leads per market</div><canvas id="c2" height="230"></canvas></div>
<div class="card"><h3>Ad conversions by marital status</h3><div class="sub">Q2a, excluding the joke categories (Absurd, YOLO, Alone)</div><canvas id="c3" height="230"></canvas></div>
<div class="card"><h3>Top platform per country (Q1b)</h3><div class="sub">CTE + UNION ALL + RANK() OVER (PARTITION BY country)</div>{table(q1b)}</div>
<div class="card"><h3>Top platform per marital status (Q2b)</h3><div class="sub">Same pattern, partitioned by marital status (joke categories excluded)</div>{table(q2b)}</div>
</div>
<details><summary>Show the Q1b query</summary><pre>{html.escape(q1b_sql)}</pre></details>
<details><summary>Show the join view</summary><pre>{html.escape(sql1)}</pre></details>
<h2>Findings</h2>
<div class="card"><ul class="f">
<li><b>Spain is half the business:</b> 1,093 customers (49%) and 49% of all spend. South Africa is second at 16%.</li>
<li><b>Two categories drive revenue:</b> alcohol is 50% of spend and meat 28%. The other four categories share 22%.</li>
<li><b>Middle age spends most:</b> the 45–64 band is 52% of spend. Under-35s are 61 customers and under 4%.</li>
<li><b>No single best ad platform overall</b> (Twitter 164, bulk mail 163, Instagram 162, Facebook 142, brochure 30 conversions), <b>but it varies by market:</b> Instagram leads in Spain, South Africa and Australia, Twitter in Canada, Germany and India, Facebook only in the US.</li>
<li><b>Recommendation:</b> split the social budget by market rather than using one global mix, and aim alcohol and meat promotions at the 45–64 band.</li>
</ul></div>
<h2>Data quality notes</h2>
<div class="card"><ul class="f">
<li>3 customers have impossible birth years (ages 124–131), almost certainly entry errors.</li>
<li>Marital status includes joke values "Absurd", "YOLO" and "Alone" (7 customers).</li>
<li>Montenegro has only 3 customers, too few to draw conclusions.</li>
<li>Dashboard fix (done): the original customer-count view counted rows after the product pivot (6 per customer). The Tableau Public version uses Count Distinct of ID, e.g. 733 rather than about 4,400 for 45–54.</li>
</ul></div>
<p style="margin-top:18px"><span class="tag">SQL</span><span class="tag">CTEs</span><span class="tag">Window functions</span><span class="tag">Joins & views</span><span class="tag">Tableau</span><span class="tag">Excel cleaning</span></p>
<footer>Data: fictional "2Market" supermarket dataset provided by the LSE Data Analytics Career Accelerator for Course 1 (DA101), received November 2025. Figures computed by running the SQL in <code>sql/</code> against the cleaned CSVs (<code>analysis/run_queries.py</code>).<br>Michael Gonella · <a href="https://github.com/mgonella-alt">GitHub</a> · <a href="https://www.linkedin.com/in/michael-gonella-37326a42">LinkedIn</a></footer>
</div>
<script>
const D={json.dumps(data)};const A='#2563eb',B='#f97316',C='#10b981';
Chart.defaults.font.family='Inter,Segoe UI,system-ui,sans-serif';Chart.defaults.color='#5d6470';
new Chart(c1,{{type:'bar',data:{{labels:D.countries,datasets:[{{label:'Total spend',data:D.spend,backgroundColor:A}}]}},options:{{plugins:{{legend:{{display:false}}}},scales:{{y:{{ticks:{{callback:v=>v.toLocaleString()}}}}}}}}}});
const g=(id,labels,tw,ig,fb)=>new Chart(id,{{type:'bar',data:{{labels,datasets:[{{label:'Twitter',data:tw,backgroundColor:A}},{{label:'Instagram',data:ig,backgroundColor:B}},{{label:'Facebook',data:fb,backgroundColor:C}}]}},options:{{plugins:{{legend:{{position:'bottom'}}}}}}}});
g(c2,D.countries,D.tw,D.ig,D.fb);g(c3,D.mar,D.mtw,D.mig,D.mfb);
</script></body></html>"""
(root/"index.html").write_text(page)
print("index.html", len(page))
