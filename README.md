# 2Market: Customer and Advertising Analysis (SQL + Tableau)

**Which customers spend the most at 2Market, and which advertising platform brings in leads in each market?**

2,216 supermarket customers joined to their advertising responses with SQL, then explored in an interactive Tableau dashboard. Built for the LSE Data Analytics Career Accelerator (Course 1, Data Analytics for Business).

**[Project page](https://mgonella-alt.github.io/2market-sql-tableau-analysis/)** · **[Interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1)** · [Full report (PDF)](report/2Market_Customer_Purchase_Analysis_Report.pdf)

![2Market Tableau dashboard](images/tableau_dashboard.png)

## Key findings

| | |
|---|---|
| **Spain is half the business** | 1,093 of 2,216 customers (49%) and 659,557 of 1,345,279 total spend (49%). South Africa is second at 16%. |
| **Two categories drive revenue** | Alcohol (`AmtLiq`) is 50% of all spend and meat (`AmtNonVeg`) 28%. Vegetables, fish, chocolates and commodities together make up the other 22%. |
| **45–54 year olds spend the most** | 733 customers in this group spend 382,904, 28% of the total. Spend falls away sharply below 35 (61 customers, 49,445). |
| **No single "best" ad platform** | Across all customers, Twitter (164 conversions), bulk mail (163) and Instagram (162) are almost level. Facebook has 142 and brochures 30. |
| **But it varies by market** | Instagram leads in Spain (89), South Africa (21) and Australia (12). Twitter leads in Canada (24), Germany (11) and India (10). Facebook leads only in the US (7). |
| **And by household** | Instagram wins for married (66) and "together" (44) customers. Twitter wins for single (32), divorced (18) and widowed (10) customers. |

**Recommendation:** split the social budget by market instead of running one global mix. Lead with Instagram in Spain, the largest market, and Twitter in Canada and Germany. Build alcohol and meat promotions around the 45–64 age band, which is 52% of spend.

## The SQL

Two scripts, written by me and run here against SQLite (they were written for the course's SQL environment and use standard SQL):

| File | What it does |
|---|---|
| [`sql/01_join_view_and_country_summary.sql`](sql/01_join_view_and_country_summary.sql) | Creates a `joined_ads` **view** with an `INNER JOIN` of customers to ad responses on `id`, and summarises spend and leads by country. |
| [`sql/02_platform_and_product_analysis.sql`](sql/02_platform_and_product_analysis.sql) | Finds the top platform per country and per marital status using **CTEs**, `UNION ALL` to unpivot the platform columns and **`RANK() OVER (PARTITION BY …)`**, then breaks product spend down by country. |

Example: the most effective platform in each country.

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

## The Tableau dashboard

**Live version: [Tableau Public](https://public.tableau.com/app/profile/michael.gonella/viz/2MarketCustomerInsightsDashboard/Dashboard1).** The packaged workbook [`tableau/2Market_Customer_Insights.twbx`](tableau/2Market_Customer_Insights.twbx) opens in Tableau Desktop or the free Tableau Public app. It has four linked views: total spend by age group, sales by country (map), product categories by spend, and customer count by age group. It also has age-group and product-category filters, and the product columns are pivoted so they can be compared side by side.

## Data quality notes

- **Impossible ages:** 3 customers have birth years of 1894–1901 (ages 124–131), almost certainly entry errors. They fall in the 75+ group.
- **Joke marital statuses:** "Absurd" (2), "YOLO" (2) and "Alone" (3) appear alongside the real categories. They are kept in the SQL results and should be merged or excluded in a production report.
- **Montenegro:** only 3 customers and 3,122 of spend with zero ad conversions, too few to draw conclusions.
- **Dashboard fix (done):** the original "Customer Count by Age Group" view counted rows after the product pivot, so each customer appeared six times (45–54 showed about 4,400 rather than the true 733). The published Tableau Public version uses Count Distinct of `ID`. The `.twbx` in this repo is the original course submission. The spend views were never affected.

## Repository layout

```
sql/        my SQL scripts
results/    output of every query (CSV)
analysis/   run_queries.py: loads the CSVs into SQLite and runs the SQL
tableau/    packaged Tableau workbook (.twbx)
report/     final written report (PDF, 8 pages)
data/       raw and cleaned CSVs + the course's data dictionary
images/     dashboard and SQL screenshots
```

## Data source

Fictional "2Market" supermarket dataset (`marketing_data.csv`, `ad_data.csv`) provided by the **LSE Data Analytics Career Accelerator** for Course 1 (DA101), received November 2025. The data dictionary is in [`data/metadata_2Market.txt`](data/metadata_2Market.txt). Cleaning (types, income format, age column) was done in Excel before loading.

---
Michael Gonella · [GitHub](https://github.com/mgonella-alt) · [LinkedIn](https://www.linkedin.com/in/michael-gonella-37326a42)
