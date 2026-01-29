import pandas as pd
from pathlib import Path

KEEP_COLUMNS = [
    "utility_id",
    "utility_name",
    "plant_code",
    "plant_name",
    "state",
    "county",
    "technology",
    "prime_mover",
    "nameplate_capacity_mw",
    "status",
    "energy_source_1",
    "operating_year",             # needed for retirement-age question (H)
    "planned_retirement_month",
    "planned_retirement_year",
]


def fetch_data(root_dir: str) -> pd.DataFrame:
    frames = []
    root = Path(root_dir)

    for file in root.rglob("*"):
        if not file.is_file():
            continue
        if not file.suffix.lower().startswith(".xls"):
            continue
        if "generator" not in file.name.lower():
            continue

        sheets = pd.read_excel(file, sheet_name=None, header=1)

        for sheet_name, df in sheets.items():
            if df is None or df.empty:
                continue

            # normalize headers
            df.columns = (
                df.columns.astype(str)
                .str.strip()
                .str.lower()
                .str.replace(" ", "_")
                .str.replace(r"[()]", "", regex=True)
            )

            # keep only required columns (only those that exist)
            df = df[[c for c in KEEP_COLUMNS if c in df.columns]]
            if df.shape[1] == 0:
                continue

            # metadata
            df["__source_file"] = file.name
            df["__sheet_name"] = sheet_name

            frames.append(df)

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
