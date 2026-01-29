


CREATE OR REPLACE VIEW vw_base AS
SELECT
  report_year,
  utility_id,
  utility_name,
  plant_code,
  plant_name,
  UPPER(state) AS state,
  region,
  county,
  technology,
  prime_mover,
  nameplate_capacity_mw,
  LOWER(TRIM(status)) AS status,
  energy_source_1,
  operating_year,
  planned_retirement_month,
  planned_retirement_year,

  CASE
    WHEN LOWER(technology) LIKE '%solar%' OR energy_source_1 = 'SUN' THEN 'solar'
    WHEN LOWER(technology) LIKE '%wind%'  OR energy_source_1 = 'WND' THEN 'wind'
    WHEN LOWER(technology) LIKE '%battery%' OR LOWER(technology) LIKE '%storage%' THEN 'battery'
    WHEN LOWER(technology) LIKE '%biomass%' OR energy_source_1 = 'BM' THEN 'biomass'
    ELSE 'other'
  END AS facility_type

FROM fact_generator;



-- A) How many biomass generators are currently operable?


CREATE OR REPLACE VIEW vw_a_operable_biomass_generators AS
SELECT *
FROM vw_base
WHERE status = 'operable'
  AND facility_type = 'biomass';

CREATE OR REPLACE VIEW vw_a_operable_biomass_summary AS
SELECT
  COUNT(*) AS operable_biomass_generator_count,
  SUM(nameplate_capacity_mw) AS operable_biomass_total_mw
FROM vw_a_operable_biomass_generators;



-- C) How many facilities of each type exist within each state?


CREATE OR REPLACE VIEW vw_c_facilities_by_state_type AS
SELECT
  state,
  facility_type,
  COUNT(*) AS facility_count,
  SUM(nameplate_capacity_mw) AS total_mw
FROM vw_base
GROUP BY state, facility_type;



-- D) What percentage of utilities maintain solar facilities in multiple states?


CREATE OR REPLACE VIEW vw_d_utility_solar_state_counts AS
SELECT
  utility_id,
  utility_name,
  COUNT(DISTINCT state) AS solar_states
FROM vw_base
WHERE status = 'operable'
  AND facility_type = 'solar'
GROUP BY utility_id, utility_name;

CREATE OR REPLACE VIEW vw_d_pct_utilities_solar_multistate AS
SELECT
  100.0 * SUM(CASE WHEN solar_states >= 2 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0)
    AS pct_utilities_with_solar_in_multiple_states,
  COUNT(*) AS utilities_with_solar,
  SUM(CASE WHEN solar_states >= 2 THEN 1 ELSE 0 END) AS utilities_with_solar_multistate
FROM vw_d_utility_solar_state_counts;



-- E) What was the median battery capacity per year?


CREATE OR REPLACE VIEW vw_e_median_battery_capacity_by_year AS
SELECT
  report_year,
  MEDIAN(nameplate_capacity_mw) AS median_battery_mw
FROM vw_base
WHERE facility_type = 'battery'
GROUP BY report_year
ORDER BY report_year;



-- F) YoY increase in nameplate capacity for wind and solar per utility


CREATE OR REPLACE VIEW vw_f_yoy_wind_solar_capacity_by_utility AS
WITH agg AS (
  SELECT
    utility_id,
    utility_name,
    facility_type,
    report_year,
    SUM(nameplate_capacity_mw) AS total_mw
  FROM vw_base
  WHERE facility_type IN ('wind', 'solar')
  GROUP BY utility_id, utility_name, facility_type, report_year
)
SELECT
  utility_id,
  utility_name,
  facility_type,
  report_year,
  total_mw,
  total_mw - LAG(total_mw) OVER (PARTITION BY utility_id, facility_type ORDER BY report_year) AS yoy_mw_change
FROM agg
ORDER BY utility_name, facility_type, report_year;



-- G) Current capacity mix by fuel type across a given region,
--    and how has it evolved over the past 5 years?


CREATE OR REPLACE VIEW vw_g_capacity_mix_by_region_year_last5 AS
WITH maxy AS (
  SELECT MAX(report_year) AS max_year FROM vw_base
)
SELECT
  region,
  report_year,
  facility_type,
  SUM(nameplate_capacity_mw) AS total_mw
FROM vw_base
WHERE report_year >= (SELECT max_year - 4 FROM maxy)
GROUP BY region, report_year, facility_type
ORDER BY region, report_year, facility_type;

-- current-year mix only
CREATE OR REPLACE VIEW vw_g_capacity_mix_by_region_current_year AS
WITH maxy AS (
  SELECT MAX(report_year) AS max_year FROM vw_base
)
SELECT
  region,
  facility_type,
  SUM(nameplate_capacity_mw) AS total_mw
FROM vw_base
WHERE report_year = (SELECT max_year FROM maxy)
GROUP BY region, facility_type
ORDER BY region, total_mw DESC;



-- H) Which generators are approaching retirement age (>40 years old), and what is the potential gap in capacity their retirement would leave?


CREATE OR REPLACE VIEW vw_h_generators_older_than_40 AS
SELECT
  *,
  (EXTRACT(YEAR FROM CURRENT_DATE) - operating_year) AS age_years
FROM vw_base
WHERE operating_year IS NOT NULL
  AND (EXTRACT(YEAR FROM CURRENT_DATE) - operating_year) > 40
ORDER BY age_years DESC;

CREATE OR REPLACE VIEW vw_h_capacity_gap_older_than_40 AS
SELECT
  SUM(nameplate_capacity_mw) AS mw_older_than_40
FROM vw_h_generators_older_than_40;



-- I) Renewable (solar/wind) + battery storage penetration changing, and where are geographic locations where increase is greatest?


CREATE OR REPLACE VIEW vw_i_penetration_by_state_year AS
WITH totals AS (
  SELECT
    state,
    report_year,
    SUM(nameplate_capacity_mw) AS total_mw
  FROM vw_base
  GROUP BY state, report_year
),
ren AS (
  SELECT
    state,
    report_year,
    SUM(CASE WHEN facility_type IN ('solar','wind','battery') THEN nameplate_capacity_mw ELSE 0 END) AS ren_storage_mw
  FROM vw_base
  GROUP BY state, report_year
)
SELECT
  r.state,
  r.report_year,
  r.ren_storage_mw,
  t.total_mw,
  100.0 * r.ren_storage_mw / NULLIF(t.total_mw, 0) AS pct_penetration
FROM ren r
JOIN totals t USING (state, report_year)
ORDER BY state, report_year;

CREATE OR REPLACE VIEW vw_i_yoy_penetration_change_by_state AS
SELECT
  state,
  report_year,
  pct_penetration,
  pct_penetration - LAG(pct_penetration) OVER (PARTITION BY state ORDER BY report_year) AS yoy_pct_change
FROM vw_i_penetration_by_state_year
ORDER BY yoy_pct_change DESC NULLS LAST;

