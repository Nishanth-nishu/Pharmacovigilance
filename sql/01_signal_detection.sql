-- Pharmacovigilance Disproportionality Analysis
-- This query computes the Reporting Odds Ratio (ROR) and Proportional Reporting Ratio (PRR)
-- It requires 'demo', 'drug', and 'reac' tables loaded in DuckDB.

WITH target_rx AS (
    -- Get the unique Drug-Adverse Event pairs
    SELECT 
        d.drugname AS drug_name,
        r.pt AS adverse_event,
        COUNT(DISTINCT d.primaryid) AS a -- Reports with Drug AND Event
    FROM drug d
    JOIN reac r ON d.primaryid = r.primaryid
    WHERE d.role_cod = 'PS' -- Primary Suspect drug
    GROUP BY d.drugname, r.pt
),
drug_totals AS (
    -- Total reports for the drug
    SELECT 
        d.drugname AS drug_name,
        COUNT(DISTINCT d.primaryid) AS drug_total
    FROM drug d
    WHERE d.role_cod = 'PS'
    GROUP BY d.drugname
),
event_totals AS (
    -- Total reports for the adverse event
    SELECT 
        r.pt AS adverse_event,
        COUNT(DISTINCT r.primaryid) AS event_total
    FROM reac r
    GROUP BY r.pt
),
grand_total AS (
    -- Total number of unique reports in the entire DB
    SELECT COUNT(DISTINCT primaryid) AS n_total FROM demo
)
SELECT 
    t.drug_name,
    t.adverse_event,
    t.a AS count_drug_event,
    (dt.drug_total - t.a) AS b, -- Reports with Drug but NO Event
    (et.event_total - t.a) AS c, -- Reports with NO Drug but WITH Event
    (gt.n_total - dt.drug_total - et.event_total + t.a) AS d, -- Reports with NO Drug and NO Event
    
    -- Calculate ROR (Reporting Odds Ratio): (a * d) / (b * c)
    CASE 
        WHEN (dt.drug_total - t.a) * (et.event_total - t.a) = 0 THEN NULL
        ELSE CAST(t.a * (gt.n_total - dt.drug_total - et.event_total + t.a) AS FLOAT) / 
             NULLIF(((dt.drug_total - t.a) * (et.event_total - t.a)), 0)
    END AS ROR,
    
    -- Calculate PRR (Proportional Reporting Ratio): (a / (a+b)) / (c / (c+d))
    CASE 
        WHEN dt.drug_total = 0 OR (gt.n_total - dt.drug_total) = 0 THEN NULL
        ELSE (CAST(t.a AS FLOAT) / dt.drug_total) / 
             NULLIF((CAST((et.event_total - t.a) AS FLOAT) / (gt.n_total - dt.drug_total)), 0)
    END AS PRR

FROM target_rx t
JOIN drug_totals dt ON t.drug_name = dt.drug_name
JOIN event_totals et ON t.adverse_event = et.adverse_event
CROSS JOIN grand_total gt
WHERE t.a >= 3 -- Usually, we require at least 3 reports to consider a signal
ORDER BY ROR DESC NULLS LAST
LIMIT 1000;
