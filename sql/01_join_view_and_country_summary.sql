CREATE VIEW joined_ads AS
SELECT
    m.id,
    m.country,
    m.marital_status,
    m.kidhome,
    m.teenhome,
    m.amtliq,
    m.amtvege,
    m.amtnonveg,
    m.amtpes,
    m.amtchocolates,
    m.amtcomm,
    a.twitter_ad,
    a.instagram_ad,
    a.facebook_ad
FROM marketing_data AS m
INNER JOIN ad_data AS a
    ON m.id = a.id;

SELECT
    id,
    country,
    marital_status,
    amtliq,
    amtnonveg,
    twitter_ad,
    instagram_ad,
    facebook_ad
FROM joined_ads
ORDER BY country, id
LIMIT 20;

SELECT
    m.country,
    SUM(m.amtliq + m.amtvege + m.amtnonveg
        + m.amtpes + m.amtchocolates + m.amtcomm) AS total_spend,
    SUM(a.twitter_ad)   AS twitter_leads,
    SUM(a.instagram_ad) AS instagram_leads,
    SUM(a.facebook_ad)  AS facebook_leads
FROM marketing_data AS m
INNER JOIN ad_data AS a
    ON m.id = a.id
GROUP BY m.country
ORDER BY total_spend DESC;
