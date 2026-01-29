from pathlib import Path

from extract import fetch_data
from transform import clean_data
from loader import load_to_sql
from apply_views import apply_views


def main():
    print("🚀 Starting ETL pipeline...")

    # ✅ Always resolve paths relative to the project root (works on any machine)
    project_root = Path(__file__).resolve().parents[1]
    root_dir = project_root / "data" / "raw"

    # 1) Extract
    raw_df = fetch_data(str(root_dir))
    print("✅ Extract complete:", raw_df.shape)

    # Stop early if nothing was found (prevents confusing downstream errors)
    if raw_df.empty:
        raise ValueError(
            "Extract returned 0 rows. Check that Excel files exist under:\n"
            f"{root_dir}\n"
            "and that filenames include 'generator' and extensions are .xls/.xlsx."
        )

    # 2) Transform
    clean_df = clean_data(raw_df)
    print("✅ Transform complete:", clean_df.shape)
    print("Columns:", clean_df.columns.tolist())

    # 3) Load to DuckDB
    db_path = project_root / "energy.duckdb"
    load_to_sql(clean_df, db_path=str(db_path))
    print("✅ Load complete:", db_path)

    # 4) Apply views
    apply_views(db_path=str(db_path))
    print("✅ Views created/updated")

    print("🎉 Pipeline complete!")


if __name__ == "__main__":
    main()
