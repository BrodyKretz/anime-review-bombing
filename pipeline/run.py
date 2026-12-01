import sqlite3
from pathlib import Path

import build_workbook
import collect
import load

ANALYSIS_SQL_PATH = Path("sql/02_analysis.sql")


def run_sql_file(database_path, sql_path):
    sql_path = Path(sql_path)
    if not sql_path.exists():
        raise FileNotFoundError(f"no sql file at {sql_path}")
    connection = sqlite3.connect(database_path)
    with connection:
        connection.executescript(sql_path.read_text())
    connection.close()


def main():
    print("1 of 4: collecting from AniList")
    collect.main()
    print("2 of 4: loading into SQLite")
    load.main()
    print("3 of 4: running the analysis SQL")
    run_sql_file(load.DATABASE_PATH, ANALYSIS_SQL_PATH)
    print("4 of 4: building the Excel workbook")
    build_workbook.main()


if __name__ == "__main__":
    main()
