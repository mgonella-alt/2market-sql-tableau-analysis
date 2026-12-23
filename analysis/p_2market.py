"""Dashboard spec for the 2Market project: every figure is computed here from data/."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from helpers import ch, S, table, n, pct

ROOT = Path(__file__).resolve().parents[1]
CATS = {"AmtLiq": "Alcohol", "AmtNonVeg": "Meat", "AmtComm": "Commodities", "AmtPes": "Fish",
        "AmtChocolates": "Chocolates", "AmtVege": "Vegetables"}
ADS = {"Bulkmail_ad": "Bulk mail", "Twitter_ad": "Twitter", "Instagram_ad": "Instagram",
       "Facebook_ad": "Facebook", "Brochure_ad": "Brochure"}
NAMES = {"SP": "Spain", "SA": "South Africa", "CA": "Canada", "AUS": "Australia", "IND": "India",
         "GER": "Germany", "US": "United States", "ME": "Montenegro"}
BANDS = ["25–34", "35–44", "45–54", "55–64", "65–74", "75+"]
FIFTHS = ["Lowest fifth", "2nd", "3rd", "4th", "Highest fifth"]


def load():
    m = pd.read_csv(ROOT / "data/marketing_data_clean.csv")
    a = pd.read_csv(ROOT / "data/ad_data_clean.csv", encoding="utf-8-sig")
    d = m.merge(a, on="ID", validate="1:1")
    assert len(d) == len(m) == len(a)
    d["spend"] = d[list(CATS)].sum(axis=1)
    d["market"] = d.Country.map(NAMES)
    d["band"] = pd.cut(d.Age, [0, 34, 44, 54, 64, 74, 200], labels=BANDS)
    d["kids"] = (d.Kidhome + d.Teenhome) > 0
    d["converted"] = d[list(ADS)].sum(axis=1) > 0
    # same rule as NTILE(5) OVER (ORDER BY income, id) in sql/03
    d = d.sort_values(["Income", "ID"]).reset_index(drop=True)
    d["fifth"] = np.concatenate([[i] * len(x) for i, x in enumerate(np.array_split(d.index, 5))])
    return d


def top_two(q):
    """Best and second-best platform, with an exact McNemar test (the same customers see every platform)."""
    t = q[list(ADS)].sum().sort_values(ascending=False, kind="stable")
    a, b = t.index[:2]
    x, y = int(((q[a] == 1) & (q[b] == 0)).sum()), int(((q[a] == 0) & (q[b] == 1)).sum())
    return ADS[a], int(t[a]), ADS[b], int(t[b]), stats.binomtest(x, x + y).pvalue


def spec():
    d = load()
    tot = d.spend.sum()
    views = {}
    order = d.groupby("market").spend.sum().sort_values(ascending=False).index
    for key in ["All markets"] + [m for m in order if m != "Montenegro"]:
        allv = key == "All markets"
        q = d if allv else d[d.market == key]
        prod = q[list(CATS)].sum().rename(CATS).sort_values(ascending=False)
        band = q.groupby("band", observed=False).spend
        kid = q.groupby("kids")
        conv = q[list(ADS)].sum().rename(ADS).sort_values(ascending=False)
        rate = kid[list(ADS)].mean().mul(100).rename(columns=ADS)[list(ADS.values())]
        c_prod = ch("hbar", "Spend by product category", f"{prod.index[0]} and {prod.index[1].lower()} are {prod.iloc[:2].sum()/prod.sum()*100:.0f}% of spend",
                    prod.index, [S("Spend", prod.values)], fmt="num")
        c_total = ch("bar", "Total spend by age group", "All customers in each group added up", BANDS, [S("Total spend", band.sum().values)], fmt="num")
        c_rate = ch("bar", "Ad conversions per 100 customers, by household", "Share of each group that converted from each platform",
                    ADS.values(), [S("No children at home", rate.loc[False].values), S("Children at home", rate.loc[True].values)], fmt="dec1")
        if allv:
            ctry = q.groupby("market").spend.sum().sort_values(ascending=False)
            f = q.groupby("fifth")
            fr = f[list(ADS)].mean().mul(100).rename(columns=ADS)
            rows = []
            for m in order.drop("Montenegro"):
                g = d[d.market == m]; r = top_two(g)
                rows.append([m, len(g), f"{r[0]} ({r[1]})", f"{r[2]} ({r[3]})", r[1] - r[3], f"{r[4]:.2f}"])
            r = top_two(d)
            rows.append(["All markets", len(d), f"{r[0]} ({r[1]})", f"{r[2]} ({r[3]})", r[1] - r[3], f"{r[4]:.2f}"])
            charts = [
                ch("hbar", "Spend by country", f"Spain is {ctry['Spain']/tot*100:.0f}% of spend", ctry.index, [S("Spend", ctry.values)], fmt="num"),
                c_prod, c_total,
                ch("bar", "Average spend per customer by age group", "Total spend divided by customers in the group", BANDS, [S("Average spend", band.mean().values, slot=2)], fmt="int"),
                ch("bar", "Average spend per customer by income", "Customers sorted by income and split into five equal groups", FIFTHS, [S("Average spend", f.spend.mean().values, slot=2)], fmt="int"),
                c_rate,
                ch("bar", "Ad conversions per 100 customers by income", "Each platform's conversions as a share of customers in the income group (brochure: 30 conversions in total, not shown)", FIFTHS,
                   [S(p, fr[p].values, slot=i) for i, p in enumerate(["Bulk mail", "Twitter", "Instagram", "Facebook"])], fmt="dec1", span=2),
                table("Is the top ad platform really ahead?", "All five platforms, conversions in brackets. A p-value above 0.05 means the lead could easily be chance (exact McNemar test).",
                      ["Market", "Customers", "Top platform", "Runner-up", "Lead", "p-value"], rows, ["text", "int", "text", "text", "int", "raw"], span=2)]
            top5 = q[q.fifth == 4].spend.sum() / tot * 100
            kp = [["Customers", n(len(q)), "8 countries, half in Spain"], ["Total spend", f"{tot/1e6:.2f}m", f"{tot/len(q):.0f} per customer"],
                  ["Converted by an ad", pct(q.converted.mean() * 100), f"{q.converted.sum()} customers, {int(conv.sum())} conversions"],
                  ["Top income fifth", f"{top5:.0f}% of spend", "from 20% of customers"]]
        else:
            avgk = kid.spend.mean()
            r = top_two(q)
            charts = [c_prod,
                ch("bar", "Average spend per customer, by household", "Children = any kids or teenagers at home", ["No children at home", "Children at home"], [S("Average spend", [avgk[False], avgk[True]], slot=2)], fmt="int"),
                c_total,
                ch("bar", "Customers by age group", "Number of customers", BANDS, [S("Customers", band.size().values)], fmt="int"),
                ch("bar", "Ad conversions by platform", (f"{r[0]} leads by {r[1]-r[3]} (p = {r[4]:.2f}, so not a clear winner)" if r[1] > r[3] else f"{r[0]} and {r[2]} tie on {r[1]}"), conv.index, [S("Conversions", conv.values)], fmt="int"),
                c_rate]
            kp = [["Customers", n(len(q)), f"{len(q)/len(d)*100:.0f}% of all customers"], ["Total spend", n(q.spend.sum()), f"{q.spend.sum()/tot*100:.0f}% of all spend"],
                  ["Average spend", n(q.spend.mean()), f"{tot/len(d):.0f} across all markets"],
                  ["Converted by an ad", pct(q.converted.mean() * 100), f"{q.converted.sum()} customers; {d.converted.mean()*100:.1f}% overall"]]
        views[key] = {"kpis": kp, "charts": charts}

    prod = d[list(CATS)].sum() / tot * 100
    g = d.groupby("fifth"); share = g.spend.sum() / tot * 100
    k = d.groupby("kids").spend
    b = d.groupby("band", observed=False).spend
    assert b.mean().idxmin() == "45–54" and b.sum().idxmax() == "45–54"
    hi = d.fifth >= 3
    ig, fb = d.Instagram_ad.sum(), d.Facebook_ad.sum()
    ps = [top_two(d[d.market == m])[4] for m in order.drop("Montenegro")]
    sp = top_two(d[d.market == "Spain"])
    from scenario import scenario
    sc = scenario(d)
    ins = [
        f"Spain is half the business: {n((d.market=='Spain').sum())} of {n(len(d))} customers and {d[d.market=='Spain'].spend.sum()/tot*100:.0f}% of spend. Alcohol ({prod.AmtLiq:.0f}%) and meat ({prod.AmtNonVeg:.0f}%) make up most of what customers buy.",
        f"Income marks out the big spenders: the top fifth by income spends {n(g.spend.mean()[4])} each and makes up {share[4]:.0f}% of all spend, against {share[0]:.0f}% from the lowest fifth. Customers without children at home spend {n(k.mean()[False])} on average, those with children {n(k.mean()[True])}.",
        f"45–54s bring in the most money ({b.sum()['45–54']/tot*100:.0f}% of spend) only because there are {b.size()['45–54']} of them. Per customer they spend the least of any age group: {n(b.mean()['45–54'])}, against {n(b.mean()['75+'])} for those aged 75 and over.",
        f"Instagram and Facebook work on higher-income customers: {int(d[hi].Instagram_ad.sum())} of {ig} Instagram and {int(d[hi].Facebook_ad.sum())} of {fb} Facebook conversions come from the top 40% by income. Bulk mail converts at every income level.",
        f"No country has a proven best ad platform. In Spain, {sp[0]} beats {sp[2]} by {sp[1]} to {sp[3]}, and in every market the gap is small enough to be chance (p = {min(ps):.2f} or higher). Target by income and household, not by country.",
    ]
    return {
        "slug": "2market-sql-tableau-analysis", "title": "2Market: Customer and Advertising Analysis", "eyebrow": "Marketing analytics · SQL + Tableau",
        "lede": "Which customers spend the most at 2Market, and which advertising platforms bring them in? 2,216 supermarket customers in eight countries, joined to their ad responses in SQL.",
        "source": "2Market dataset (fictional), LSE Data Analytics Career Accelerator", "filterLabel": "Market", "views": views,
        "insights": ins,
        "method": [
            "Customer and ad tables joined one-to-one on ID in SQL (2,216 rows, none lost). The dashboard recomputes the SQL results in pandas, and build.py checks that the two match.",
            "A conversion means a customer bought after responding to that ad. The data does not say who was shown each ad, so rates are per customer, not per ad seen.",
            "Spend is the sum of six product categories. The data dictionary gives no currency or time period for it, so none is shown.",
            "Three birth years (1894–1901) are entry errors, kept in 75+. Montenegro (3 customers) is counted in the totals but has no view of its own.",
        ],
        "deck": {"headline": "Target ads by income and household, not by country"},
        "tools": "SQL, Tableau, Python (pandas), Chart.js",
        "map": [("Average spend per customer by income", 1), ("Average spend per customer by age group", 2),
                ("Ad conversions per 100 customers by income", 3), ("Is the top ad platform really ahead?", 4)],
        "scenario": sc,
    }
