# 2Market: Customer and Advertising Analysis (SQL + Tableau)

**Which customers spend the most at 2Market, and which advertising platforms bring them in?**

2,216 supermarket customers joined to their advertising responses with SQL, then explored in Tableau and an interactive dashboard. Built for the LSE Data Analytics Career Accelerator (Course 1, Data Analytics for Business) and extended in December 2026.

**[Interactive dashboard](https://mgonella-alt.github.io/2market-sql-tableau-analysis/)** · **[Tableau Public](https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1)** · [Findings deck (PDF)](deck/2market-sql-tableau-analysis-findings.pdf) · [PowerPoint](deck/2market-sql-tableau-analysis-findings.pptx) · [Coursework report (PDF)](report/2Market_Customer_Purchase_Analysis_Report.pdf)

![2Market dashboard](images/dashboard.png)

## My approach

This was my Course 1 project. I joined customers to their ad responses in a SQL view, then ranked the platforms within each country with a window function and found that the leader changed from market to market. A follow-up in December 2026 tested those gaps and found they could be chance. The recommendation now rests on income and household, which separate customers far more clearly.

*SQL scripts 01 and 02, the report and the original Tableau workbook are my own coursework. The web dashboard, deck and December 2026 follow-up were built with AI assistance (Claude). Figures checked against the source data.*

## At a glance

| Customers | Total spend | Converted by an ad | Top income fifth |
|---|---|---|---|
| **2,216** | **1,345,279** | **20.7%** | **46% of spend** |

## Key findings

| | |
|---|---|
| **Spain is half the business** | 1,093 of 2,216 customers (49%) and 659,557 of 1,345,279 total spend (49%). South Africa is second at 16%. |
| **Two categories drive spend** | Alcohol (`AmtLiq`) is 50% of all spend and meat (`AmtNonVeg`) 28%. The other four categories share 22%. |
| **Income marks out the big spenders** | The top fifth by income spends 1,411 each and makes up 46% of all spend. The lowest fifth makes up 2%. Customers without children at home spend 1,105 on average, those with children 408. |
| **45–54s lead on total, not per customer** | They bring in 28% of spend because there are 733 of them. Per customer they spend the least of any age group: 522, against 920 for those aged 75 and over. |
| **Instagram and Facebook work on higher-income customers** | 161 of 162 Instagram and 135 of 142 Facebook conversions come from the top 40% by income. Bulk mail converts at every income level. |
| **No country has a proven best ad platform** | In Spain, Instagram beats Twitter by 89 to 87. In every market the gap between first and second is small enough to be chance (exact McNemar test, p = 0.61 or higher). |

**So what:** showing Instagram and Facebook ads only to the 886 customers in the top 40% by income (about 58,494 and over) would cut the audience by 60% and still keep 296 of 304 conversions (97%). *Assumption: past conversions repeat, and customers can be targeted by income or a close proxy.* Computed in [`analysis/scenario.py`](analysis/scenario.py).

**Recommendation:** target ads by income and household, not by country. Use Instagram and Facebook for higher-income customers without children at home, and bulk mail to reach everyone else.

### What changed in December 2026

An earlier version of this page recommended a different lead platform for each country. Testing that idea showed the country gaps are too small to act on, and that the three-platform comparison left out bulk mail, which comes first in India and the US and ties for first in South Africa. Income and household separate customers far more clearly, so the recommendation now rests on those. The coursework report, SQL scripts 01 and 02 and the Tableau workbook are unchanged.

## The SQL

Scripts 01 and 02 are my coursework, written for the course's SQL environment. Script 03 is the December 2026 follow-up. All three run here against SQLite:

| File | What it does |
|---|---|
| [`sql/01_join_view_and_country_summary.sql`](sql/01_join_view_and_country_summary.sql) | Creates a `joined_ads` **view** with an `INNER JOIN` of customers to ad responses on `id`, and summarises spend and leads by country. |
| [`sql/02_platform_and_product_analysis.sql`](sql/02_platform_and_product_analysis.sql) | Finds the top platform per country and per marital status using **CTEs**, `UNION ALL` to unpivot the platform columns and **`RANK() OVER (PARTITION BY …)`**, then breaks product spend down by country. |
| [`sql/03_customer_value_and_platform_reach.sql`](sql/03_customer_value_and_platform_reach.sql) | Spend per customer by age, income fifths with **`NTILE()`**, households with and without children, and each country's top platform against the runner-up with **`LEAD()`**, across all five platforms. |

Example: the platform with the most conversions in each country, of the three social platforms.

```sql
WITH platform_totals AS (
    SELECT country, 'Twitter'   AS platform, SUM(twitter_ad)   AS total_leads FROM joined_ads GROUP BY country
    UNION ALL
    SELECT country, 'Instagram' AS platform, SUM(instagram_ad) AS total_leads FROM joined_ads GROUP BY country
    UNION ALL
    SELECT country, 'Facebook'  AS platform, SUM(facebook_ad)  AS total_leads FROM joined_ads GROUP BY country
),
ranked AS (
    SELECT country, platform, total_leads,
           RANK() OVER (PARTITION BY country ORDER BY total_leads DESC) AS rnk
    FROM platform_totals
)
SELECT country, platform AS most_effective_platform, total_leads
FROM ranked
WHERE rnk = 1
ORDER BY country;
```

Every query's output is saved in [`results/`](results/). To rerun them all:

```bash
pip install pandas
python analysis/run_queries.py
```

To rebuild the dashboard (it stops if the Python and SQL figures disagree):

```bash
pip install -r analysis/requirements.txt
python analysis/build.py
```

## The Tableau dashboard

![2Market Tableau dashboard](images/tableau_dashboard_live.png)

**Live version: [Tableau Public](https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1).** The packaged workbook [`tableau/2Market_Customer_Insights.twbx`](tableau/2Market_Customer_Insights.twbx) opens in Tableau Desktop or the free Tableau Public app. It has four linked views: total spend by age group, sales by country (map), product categories by spend, and customer count by age group. It also has age-group and product-category filters, and the product columns are pivoted so they can be compared side by side.

## Data quality notes

- **Impossible ages:** 3 customers have birth years of 1894–1901 (ages 124–131), almost certainly entry errors. They fall in the 75+ group.
- **Joke marital statuses:** "Absurd" (2), "YOLO" (2) and "Alone" (3) appear alongside the real categories. They are kept in the SQL results and should be merged or excluded in a production report.
- **Montenegro:** only 3 customers and 3,122 of spend and one ad conversion (bulk mail), too few to draw conclusions.
- **Tableau dashboard fixes:** the published Tableau Public version corrects three faults in the course submission. The `.twbx` in this repo is the original, so it still has them.
  - Customer count by age counted rows after the product pivot, so each customer appeared six times (45–54 showed about 4,400 rather than 733). It now counts distinct `ID`s.
  - The map coloured Saudi Arabia, because Tableau reads the country code `SA` that way. It now shows South Africa.
  - Spend by age only covered ages 20 to 80, leaving out 11 customers and 10,957 of spend. The 75+ bar now shows the full 100,276.
- **Mislabelled category:** `AmtComm` is commodities in the data dictionary. The Q3 query in script 02 labels it "Communication". The totals are correct.
- **Conversions are not response rates:** the data does not record who was shown each ad, so the figures are conversions per customer, not per ad seen.
- **No currency or period:** the data dictionary gives neither for spend, so none is shown.

## Repository layout

```
index.html  interactive dashboard (self-contained, Chart.js) with a market filter
sql/        SQL scripts (01 and 02 coursework, 03 follow-up)
results/    output of every query (CSV)
analysis/   run_queries.py (runs the SQL), build.py (dashboard), scenario.py (so what)
deck/       findings deck (.pptx and .pdf)
tableau/    packaged Tableau workbook (.twbx), as submitted
report/     coursework report (PDF, 8 pages)
data/       raw and cleaned CSVs + the course's data dictionary
images/     dashboard and SQL screenshots
```

## Data source

Fictional "2Market" supermarket dataset (`marketing_data.csv`, `ad_data.csv`) provided by the **LSE Data Analytics Career Accelerator** for Course 1 (DA101), received November 2025. The data dictionary is in [`data/metadata_2Market.txt`](data/metadata_2Market.txt). Cleaning (types, income format, age column) was done in Excel before loading.

---
Michael Gonella · [GitHub](https://github.com/mgonella-alt) · [LinkedIn](https://www.linkedin.com/in/michael-gonella-37326a42)
