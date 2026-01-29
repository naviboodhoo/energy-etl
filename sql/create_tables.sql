CREATE TABLE IF NOT EXISTS fact_generator (
    utility TEXT,
    utility_name TEXT,
    plant_code INTEGER,
    plant_name TEXT,
    state TEXT,
    county TEXT,
    technology TEXT,
    prime_mover TEXT,
    nameplate_capacity_mw DOUBLE,
    status TEXT,
    energy_source_1 TEXT,
    planned_retirement_month INTEGER,
    planned_retirement_year INTEGER
);
