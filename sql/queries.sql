-- Queries for the OCC operator and well database (SQLite).
-- Tables: operators (one row per operator number), wells (one row per well record).
-- notebooks/05_sql.ipynb runs each block below by its name.
--
-- 157 operator names (after cleaning) are shared by more than one operator number, so joining wells
-- straight to operators would count some wells twice. The queries that join
-- first reduce operators to one row per name_key.

-- name: entity_counts
SELECT entity_type,
       COUNT(*) AS operators,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM operators), 1) AS pct
FROM operators
GROUP BY entity_type
ORDER BY operators DESC;

-- name: top_states
SELECT Office_State AS state,
       COUNT(*) AS operators,
       SUM(entity_type = 'company') AS companies,
       SUM(entity_type = 'individual') AS individuals
FROM operators
WHERE Office_State IS NOT NULL
GROUP BY Office_State
ORDER BY operators DESC
LIMIT 5;

-- name: missing_contact_fields
SELECT Operator_Status AS status,
       COUNT(*) AS operators,
       SUM(Contact_Name IS NULL) AS no_contact_name,
       SUM(Operator_Phone IS NULL) AS no_usable_phone,
       SUM(Office_Street IS NULL AND Alt_Street IS NULL AND POBox IS NULL) AS no_address
FROM operators
WHERE Operator_Status IS NOT NULL
GROUP BY Operator_Status;

-- name: wells_per_operator
WITH names AS (
    SELECT name_key, MIN(Company_Name) AS operator, MIN(entity_type) AS entity_type
    FROM operators
    GROUP BY name_key
)
SELECT names.operator,
       COUNT(*) AS wells,
       SUM(wells.WELLSTATUS = 'AC') AS active_wells
FROM wells
JOIN names ON names.name_key = wells.name_key
WHERE names.entity_type = 'company'
GROUP BY names.name_key
ORDER BY active_wells DESC
LIMIT 10;

-- name: top_counties
SELECT COUNTY AS county, COUNT(*) AS active_wells
FROM wells
WHERE WELLSTATUS = 'AC' AND COUNTY IS NOT NULL
GROUP BY COUNTY
ORDER BY active_wells DESC
LIMIT 10;

-- name: operator_link_check
WITH names AS (SELECT DISTINCT name_key FROM operators)
SELECT CASE
           WHEN wells.OPERATOR = 'OTC/OCC NOT ASSIGNED' THEN 'placeholder: not assigned'
           WHEN wells.OPERATOR = 'STATE FUND PLUGGING' THEN 'placeholder: state fund plugging'
           WHEN names.name_key IS NULL THEN 'operator not in operator list'
           ELSE 'operator found'
       END AS link_status,
       COUNT(*) AS wells,
       SUM(wells.WELLSTATUS = 'AC') AS active_wells
FROM wells
LEFT JOIN names ON names.name_key = wells.name_key
GROUP BY link_status
ORDER BY wells DESC;

-- name: missing_operator_names
WITH names AS (SELECT DISTINCT name_key FROM operators)
SELECT wells.OPERATOR AS operator, COUNT(*) AS wells
FROM wells
LEFT JOIN names ON names.name_key = wells.name_key
WHERE names.name_key IS NULL
  AND wells.OPERATOR NOT IN ('OTC/OCC NOT ASSIGNED', 'STATE FUND PLUGGING')
  AND wells.operator_type = 'company'
GROUP BY wells.name_key
ORDER BY wells DESC
LIMIT 10;

-- name: active_wells_closed_operators
WITH names AS (
    SELECT name_key, MAX(Operator_Status = 'OPEN') AS has_open_record
    FROM operators
    GROUP BY name_key
)
SELECT COUNT(*) AS active_wells, COUNT(DISTINCT wells.name_key) AS closed_operators
FROM wells
JOIN names ON names.name_key = wells.name_key
WHERE wells.WELLSTATUS = 'AC' AND names.has_open_record = 0;

-- name: duplicate_api
SELECT API, COUNT(*) AS records, COUNT(DISTINCT OPERATOR) AS operators
FROM wells
GROUP BY API
HAVING COUNT(*) > 1;
