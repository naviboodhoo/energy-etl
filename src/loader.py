import duckdb
import pandas as pd

TABLE_COLS = [
    "report_year",
    "utility_id",
    "utility_name",
    "plant_code",
    "plant_name",
    "state",
    "region",
    "county",
    "technology",
    "prime_mover",
    "nameplate_capacity_mw",
    "status",
    "energy_source_1",
    "operating_year",
    "planned_retirement_month",
    "planned_retirement_year",
]


def load_to_sql(df: pd.DataFrame, db_path: str = "energy.duckdb") -> None:
    missing = [c for c in TABLE_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in df: {missing}")

    con = duckdb.connect(db_path)

    # drop/recreate during development so schema always matches
    con.execute("DROP TABLE IF EXISTS fact_generator;")

    con.execute(
        """
        CREATE TABLE fact_generator (
            report_year INTEGER,
            utility_id INTEGER,
            utility_name TEXT,
            plant_code INTEGER,
            plant_name TEXT,
            state TEXT,
            region TEXT,
            county TEXT,
            technology TEXT,
            prime_mover TEXT,
            nameplate_capacity_mw DOUBLE,
            status TEXT,
            energy_source_1 TEXT,
            operating_year INTEGER,
            planned_retirement_month INTEGER,
            planned_retirement_year INTEGER
        );
        """
    )

    con.register("df_view", df)
    cols = ", ".join(TABLE_COLS)
    con.execute(f"INSERT INTO fact_generator ({cols}) SELECT {cols} FROM df_view;")
    con.unregister("df_view")

    con.close()
    print(f"✅ Loaded {len(df):,} rows into {db_path} (fact_generator)")
