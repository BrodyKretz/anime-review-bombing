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


def run_sql_files(database_path, sql_paths):
    missing = [str(path) for path in sql_paths if not Path(path).exists()]
    if missing:
        raise FileNotFoundError(f"missing sql files: {missing}")
    connection = sqlite3.connect(database_path)
    with connection:
        for path in sql_paths:
            connection.executescript(Path(path).read_text())
    connection.close()


def main():
    print("1 of 4: collecting from AniList")
    collect.main()
    print("2 of 4: loading into SQLite")
    load.main()
    print("3 of 4: running the analysis SQL")
    run_sql_files(load.DATABASE_PATH, ANALYSIS_SQL_PATHS)
    print("4 of 4: building the Excel workbook")
    build_workbook.main()


if __name__ == "__main__":
    main()
