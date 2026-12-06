-- 2Market: platform effectiveness and product spend (LSE DA101, week 2)
-- Author: Michael Gonella. Runs against the joined_ads view in 01_join_view_and_country_summary.sql.
-- Note: Q2a had been pasted inside Q1b in the original file. It is restored to its own position here, with no query text changed.

-- Q1b: Most effective platform (highest leads) per country
WITH platform_totals AS (
    SELECT country, 'Twitter'   AS platform, SUM(twitter_ad)   AS total_leads
    FROM joined_ads
    GROUP BY country
    UNION ALL
    SELECT country, 'Instagram' AS platform, SUM(instagram_ad) AS total_leads
    FROM joined_ads
    GROUP BY country
    UNION ALL
    SELECT country, 'Facebook'  AS platform, SUM(facebook_ad)  AS total_leads
    FROM joined_ads
    GROUP BY country
),
ranked AS (
    SELECT
        country,
        platform,
        total_leads,
        RANK() OVER (PARTITION BY country ORDER BY total_leads DESC) AS rnk
    FROM platform_totals
)
SELECT
    country,
    platform AS most_effective_platform,
    total_leads
FROM ranked
WHERE rnk = 1
ORDER BY country;

-- Q2a: Total lead conversions per platform by marital status (wide view)
SELECT
    marital_status,
    SUM(twitter_ad)   AS twitter_leads,
    SUM(instagram_ad) AS instagram_leads,
    SUM(facebook_ad)  AS facebook_leads
FROM joined_ads
GROUP BY marital_status
ORDER BY marital_status;

-- Q2b: Most effective platform (highest leads) by marital status
WITH platform_totals AS (
    SELECT marital_status, 'Twitter'   AS platform, SUM(twitter_ad)   AS total_leads
    FROM joined_ads
    GROUP BY marital_status
    UNION ALL
    SELECT marital_status, 'Instagram' AS platform, SUM(instagram_ad) AS total_leads
    FROM joined_ads
    GROUP BY marital_status
    UNION ALL
    SELECT marital_status, 'Facebook'  AS platform, SUM(facebook_ad)  AS total_leads
    FROM joined_ads
    GROUP BY marital_status
),
ranked AS (
    SELECT
        marital_status,
        platform,
        total_leads,
        RANK() OVER (PARTITION BY marital_status ORDER BY total_leads DESC) AS rnk
    FROM platform_totals
)
SELECT
    marital_status,
    platform AS most_effective_platform,
    total_leads
FROM ranked
WHERE rnk = 1
ORDER BY marital_status;

-- Q3: Product spend per country with ad platform totals
WITH product_spend AS (
    SELECT country, 'Liquor'        AS product_type, amtliq        AS amount,
           twitter_ad, instagram_ad, facebook_ad
    FROM joined_ads
    UNION ALL
    SELECT country, 'Vegetables'    AS product_type, amtvege       AS amount,
           twitter_ad, instagram_ad, facebook_ad
    FROM joined_ads
    UNION ALL
    SELECT country, 'Non_veg'       AS product_type, amtnonveg     AS amount,
           twitter_ad, instagram_ad, facebook_ad
    FROM joined_ads
    UNION ALL
    SELECT country, 'Fish'          AS product_type, amtpes        AS amount,
           twitter_ad, instagram_ad, facebook_ad
    FROM joined_ads
    UNION ALL
    SELECT country, 'Chocolates'    AS product_type, amtchocolates AS amount,
           twitter_ad, instagram_ad, facebook_ad
    FROM joined_ads
    UNION ALL
    SELECT country, 'Communication' AS product_type, amtcomm       AS amount,
           twitter_ad, instagram_ad, facebook_ad
    FROM joined_ads
)
SELECT
    country,
    product_type,
    SUM(amount)        AS total_spent,
    SUM(twitter_ad)    AS twitter_leads,
    SUM(instagram_ad)  AS instagram_leads,
    SUM(facebook_ad)   AS facebook_leads
FROM product_spend
GROUP BY country, product_type
ORDER BY country, total_spent DESC;
