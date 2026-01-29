from pathlib import Path
import duckdb


def apply_views(db_path: str):
    # Resolve project root dynamically
    project_root = Path(__file__).resolve().parents[1]
    sql_path = project_root / "sql" / "views.sql"

    if not sql_path.exists():
        raise FileNotFoundError(f"views.sql not found at: {sql_path}")

    con = duckdb.connect(db_path)
    con.execute(sql_path.read_text())
    con.close()

    print("✅ Views applied successfully")
