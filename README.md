# Energy ETL

End-to-end ETL pipeline that ingests EIA generator spreadsheets, cleans/standardizes fields, loads into DuckDB, and creates analytical SQL views to answer business questions
## What this project does
- **Extract**: Recursively scans `data/raw/` for Excel files containing `generator` in the filename and stacks all sheets into a single dataset.
- **Transform**: Standardizes column names & status, coercions for numeric fields, derives:
  - `report_year` (from filename)
  - `region` (from state)
  - cleans note/header rows
- **Load**: Loads into `energy.duckdb` as `fact_generator`
- **Analytics**: Executes `sql/views.sql` to create views answering questions A, C, D, E, F, G, H, I (excluding B)

## Tech stack
- Python (pandas)
- DuckDB
- SQL (views)

## Setup
```bash
git clone <your-repo>
cd energy-etl
python -m venv venv
# Windows:
venv\Scripts\activate
pip install -r requirements.txt
