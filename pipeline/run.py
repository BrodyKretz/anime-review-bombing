import csv
import sqlite3
from pathlib import Path

import build_workbook
import collect
import load

ANALYSIS_SQL_PATHS = [
    Path("sql/03_detect.sql"),
    Path("sql/04_fair_score.sql"),
    Path("sql/05_rankings.sql"),
]
CSV_PATH = Path("results/anime_rankings.csv")


def run_sql_files(database_path, sql_paths):
    missing = [str(path) for path in sql_paths if not Path(path).exists()]
    if missing:
        raise FileNotFoundError(f"missing sql files: {missing}")
    connection = sqlite3.connect(database_path)
    with connection:
        for path in sql_paths:
            connection.executescript(Path(path).read_text())
    connection.close()


def write_rankings_csv(database_path, csv_path):
    rows = build_workbook.read_rows(database_path, build_workbook.RANKINGS_QUERY)
    csv_path = Path(csv_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(build_workbook.RANKINGS_HEADERS)
        writer.writerows(rows)
    return len(rows)


def main():
    print("1 of 4: collecting from AniList")
    collect.main()
    print("2 of 4: loading into SQLite")
    load.main()
    print("3 of 4: running the analysis SQL")
    run_sql_files(load.DATABASE_PATH, ANALYSIS_SQL_PATHS)
    print("4 of 4: writing the results")
    row_count = write_rankings_csv(load.DATABASE_PATH, CSV_PATH)
    print(f"wrote {row_count} rows to {CSV_PATH}")
    build_workbook.main()


if __name__ == "__main__":
    main()
