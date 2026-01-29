import re
import pandas as pd

REGION_BY_STATE = {
    # Northeast
    "CT": "Northeast", "ME": "Northeast", "MA": "Northeast", "NH": "Northeast",
    "RI": "Northeast", "VT": "Northeast", "NJ": "Northeast", "NY": "Northeast", "PA": "Northeast",
    # Midwest
    "IL": "Midwest", "IN": "Midwest", "MI": "Midwest", "OH": "Midwest", "WI": "Midwest",
    "IA": "Midwest", "KS": "Midwest", "MN": "Midwest", "MO": "Midwest", "NE": "Midwest",
    "ND": "Midwest", "SD": "Midwest",
    # South
    "DE": "South", "FL": "South", "GA": "South", "MD": "South", "NC": "South", "SC": "South",
    "VA": "South", "DC": "South", "WV": "South", "AL": "South", "KY": "South", "MS": "South",
    "TN": "South", "AR": "South", "LA": "South", "OK": "South", "TX": "South",
    # West
    "AZ": "West", "CO": "West", "ID": "West", "MT": "West", "NV": "West", "NM": "West",
    "UT": "West", "WY": "West", "AK": "West", "CA": "West", "HI": "West", "OR": "West", "WA": "West",
}

def parse_report_year(source_file: str):
    """Extract year from filename like ...Y2019... or any 4-digit year."""
    if not isinstance(source_file, str):
        return pd.NA

    m = re.search(r"Y(\d{4})", source_file, flags=re.IGNORECASE)
    if m:
        return int(m.group(1))

    m = re.search(r"(19\d{2}|20\d{2})", source_file)
    if m:
        return int(m.group(1))

    return pd.NA


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1) status cleanup
    if "status" in df.columns:
        df["status"] = df["status"].astype("string").str.strip().str.lower()

    # 2) add report_year from __source_file (required for E/F/G/I)
    if "report_year" not in df.columns:
        if "__source_file" in df.columns:
            df["report_year"] = df["__source_file"].apply(parse_report_year)
        else:
            df["report_year"] = pd.NA

    df["report_year"] = pd.to_numeric(df["report_year"], errors="coerce").astype("Int64")

    # 3) standardize state + add region (required for G)
    if "state" in df.columns:
        df["state"] = df["state"].astype("string").str.strip().str.upper()
        df["region"] = df["state"].map(REGION_BY_STATE).fillna("Other")
    else:
        df["region"] = "Other"

    # 4) numeric coercions (prevents NOTE rows breaking loads)
    for c in ["utility_id", "plant_code", "operating_year", "planned_retirement_year", "planned_retirement_month"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")

    if "nameplate_capacity_mw" in df.columns:
        df["nameplate_capacity_mw"] = pd.to_numeric(df["nameplate_capacity_mw"], errors="coerce")

    # 5) drop obvious non-data rows
    if "plant_code" in df.columns:
        df = df[df["plant_code"].notna()]

    return df
