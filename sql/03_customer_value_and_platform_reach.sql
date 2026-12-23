-- 2Market: who spends most per head, and who each ad platform reaches
-- Added December 2026 (portfolio follow-up, not part of the DA101 submission).
-- Scripts 01 and 02 compare Twitter, Instagram and Facebook. These queries add bulk mail and brochures.

-- Q4: Spend per customer by age band (totals hide how many customers are in each band)
SELECT
    CASE WHEN age < 35 THEN '25-34' WHEN age < 45 THEN '35-44' WHEN age < 55 THEN '45-54'
         WHEN age < 65 THEN '55-64' WHEN age < 75 THEN '65-74' ELSE '75+' END AS age_band,
    COUNT(*) AS customers,
    SUM(amtliq + amtvege + amtnonveg + amtpes + amtchocolates + amtcomm) AS total_spend,
    ROUND(AVG(1.0 * (amtliq + amtvege + amtnonveg + amtpes + amtchocolates + amtcomm)), 1) AS avg_spend
FROM marketing_data
GROUP BY age_band
ORDER BY age_band;

-- Q5: Spend and ad conversions by income fifth (1 = lowest income)
WITH tiled AS (
    SELECT id,
           amtliq + amtvege + amtnonveg + amtpes + amtchocolates + amtcomm AS spend,
           NTILE(5) OVER (ORDER BY income, id) AS income_fifth
    FROM marketing_data
)
SELECT
    t.income_fifth,
    COUNT(*) AS customers,
    SUM(t.spend) AS total_spend,
    ROUND(AVG(1.0 * t.spend), 1) AS avg_spend,
    SUM(a.bulkmail_ad)  AS bulkmail_leads,
    SUM(a.twitter_ad)   AS twitter_leads,
    SUM(a.instagram_ad) AS instagram_leads,
    SUM(a.facebook_ad)  AS facebook_leads,
    SUM(a.brochure_ad)  AS brochure_leads
FROM tiled AS t
INNER JOIN ad_data AS a ON t.id = a.id
GROUP BY t.income_fifth
ORDER BY t.income_fifth;

-- Q6: Spend and ad conversions with and without children at home
SELECT
    CASE WHEN m.kidhome + m.teenhome = 0 THEN 'No children at home' ELSE 'Children at home' END AS household,
    COUNT(*) AS customers,
    SUM(m.amtliq + m.amtvege + m.amtnonveg + m.amtpes + m.amtchocolates + m.amtcomm) AS total_spend,
    ROUND(AVG(1.0 * (m.amtliq + m.amtvege + m.amtnonveg + m.amtpes + m.amtchocolates + m.amtcomm)), 1) AS avg_spend,
    SUM(a.bulkmail_ad)  AS bulkmail_leads,
    SUM(a.twitter_ad)   AS twitter_leads,
    SUM(a.instagram_ad) AS instagram_leads,
    SUM(a.facebook_ad)  AS facebook_leads,
    SUM(a.brochure_ad)  AS brochure_leads
FROM marketing_data AS m
INNER JOIN ad_data AS a ON m.id = a.id
GROUP BY household
ORDER BY household DESC;

-- Q7: Top platform per country with all five platforms, and its lead over the runner-up
WITH platform_totals AS (
    SELECT m.country, 'Bulk mail' AS platform, SUM(a.bulkmail_ad) AS leads
    FROM marketing_data AS m INNER JOIN ad_data AS a ON m.id = a.id GROUP BY m.country
    UNION ALL
    SELECT m.country, 'Twitter', SUM(a.twitter_ad)
    FROM marketing_data AS m INNER JOIN ad_data AS a ON m.id = a.id GROUP BY m.country
    UNION ALL
    SELECT m.country, 'Instagram', SUM(a.instagram_ad)
    FROM marketing_data AS m INNER JOIN ad_data AS a ON m.id = a.id GROUP BY m.country
    UNION ALL
    SELECT m.country, 'Facebook', SUM(a.facebook_ad)
    FROM marketing_data AS m INNER JOIN ad_data AS a ON m.id = a.id GROUP BY m.country
    UNION ALL
    SELECT m.country, 'Brochure', SUM(a.brochure_ad)
    FROM marketing_data AS m INNER JOIN ad_data AS a ON m.id = a.id GROUP BY m.country
),
ranked AS (
    SELECT country, platform, leads,
           ROW_NUMBER() OVER (PARTITION BY country ORDER BY leads DESC, platform) AS rn,
           LEAD(platform) OVER (PARTITION BY country ORDER BY leads DESC, platform) AS runner_up,
           LEAD(leads)    OVER (PARTITION BY country ORDER BY leads DESC, platform) AS runner_up_leads
    FROM platform_totals
)
SELECT country, platform AS top_platform, leads AS top_leads, runner_up, runner_up_leads,
       leads - runner_up_leads AS lead_over_runner_up
FROM ranked
WHERE rn = 1
ORDER BY country;
