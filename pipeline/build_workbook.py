import sqlite3
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import IconSetRule
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.table import Table, TableStyleInfo

from load import DATABASE_PATH
from pivot import add_genre_pivot

WORKBOOK_PATH = Path("results/anime_review_bombing.xlsx")

RANKINGS_QUERY = """
SELECT k.original_rank - k.fair_rank AS rank_change,
       k.fair_rank,
       k.original_rank,
       a.title,
       CASE WHEN r.is_review_bombed = 1 THEN 'Review bombed' ELSE 'Normal' END AS status,
       ROUND(f.original_score, 2) AS original_score,
       ROUND(f.fair_score, 2) AS fair_score,
       ROUND(f.fair_score - f.original_score, 2) AS score_gain,
       f.removed_votes,
       f.total_votes,
       a.season_year,
       a.format
FROM anime a
JOIN vote_ratios r ON a.anime_id = r.anime_id
JOIN fair_scores f ON a.anime_id = f.anime_id
JOIN rankings k ON a.anime_id = k.anime_id
ORDER BY k.fair_rank
"""
RANKINGS_HEADERS = [
    "Rank Change", "Fair Rank", "Original Rank", "Title", "Status", "Original Score",
    "Fair Score", "Score Gain", "Removed Votes", "Total Votes", "Year", "Format",
]

GENRES_QUERY = """
SELECT a.title,
       g.name,
       CASE WHEN r.is_review_bombed = 1 THEN 'Review bombed' ELSE 'Normal' END AS status,
       f.removed_votes
FROM anime a
JOIN anime_genres ag ON a.anime_id = ag.anime_id
JOIN genres g ON ag.genre_id = g.genre_id
JOIN vote_ratios r ON a.anime_id = r.anime_id
JOIN fair_scores f ON a.anime_id = f.anime_id
ORDER BY g.name, a.title
"""
GENRES_HEADERS = ["Title", "Genre", "Status", "Removed Votes"]


def read_rows(database_path, query):
    database_path = Path(database_path)
    if not database_path.exists():
        raise FileNotFoundError(f"no database at {database_path}")
    connection = sqlite3.connect(database_path)
    rows = connection.execute(query).fetchall()
    connection.close()
    if not rows:
        raise ValueError("query returned no rows; run the sql files 03 to 05 first")
    return rows


def add_table_sheet(workbook, sheet_name, table_name, headers, rows, column_widths):
    if len(headers) != len(rows[0]) or len(headers) != len(column_widths):
        raise ValueError(f"{sheet_name}: headers, rows and widths must have the same column count")
    sheet = workbook.create_sheet(sheet_name)
    sheet.append(headers)
    for row in rows:
        sheet.append(row)
    last_cell = sheet.cell(row=len(rows) + 1, column=len(headers)).coordinate
    table = Table(displayName=table_name, ref=f"A1:{last_cell}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    sheet.add_table(table)
    for column_cells, width in zip(sheet.columns, column_widths):
        sheet.column_dimensions[column_cells[0].column_letter].width = width
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    sheet.row_dimensions[1].height = 32
    sheet.freeze_panes = "A2"
    return sheet


def build_workbook(database_path, workbook_path):
    rankings = read_rows(database_path, RANKINGS_QUERY)
    genres = read_rows(database_path, GENRES_QUERY)
    workbook = Workbook()
    workbook.remove(workbook.active)

    rankings_sheet = add_table_sheet(
        workbook, "Rankings", "Rankings", RANKINGS_HEADERS, rankings,
        [15, 13, 16, 52, 16, 11, 13, 13, 12, 14, 10, 12],
    )
    last_row = len(rankings) + 1
    # Green up arrow for 1 or more places gained, yellow for no change, red down for places lost.
    rankings_sheet.conditional_formatting.add(
        f"A2:A{last_row}", IconSetRule("3Arrows", "num", [-1000, 0, 1])
    )
    for row in rankings_sheet.iter_rows(min_row=2, max_row=last_row):
        for cell in row:
            if cell.column_letter in "FGH":
                cell.number_format = "0.00"
            elif cell.column_letter in "IJ":
                cell.number_format = "#,##0"
            if cell.column_letter != "D":
                cell.alignment = Alignment(horizontal="center")

    add_table_sheet(workbook, "Genres", "AnimeGenres", GENRES_HEADERS, genres, [52, 16, 16, 12])
    add_genre_pivot(workbook, genres, "Genres")

    workbook_path = Path(workbook_path)
    workbook_path.parent.mkdir(parents=True, exist_ok=True)
    workbook.save(workbook_path)
    return len(rankings), len(genres)


def main():
    ranking_count, genre_count = build_workbook(DATABASE_PATH, WORKBOOK_PATH)
    print(f"wrote {ranking_count} ranking rows and {genre_count} genre rows to {WORKBOOK_PATH}")


if __name__ == "__main__":
    main()
