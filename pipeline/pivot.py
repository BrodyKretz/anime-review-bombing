from openpyxl.pivot.cache import CacheDefinition, CacheField, CacheSource, SharedItems, WorksheetSource
from openpyxl.pivot.fields import Index, Number, Text
from openpyxl.pivot.record import Record, RecordList
from openpyxl.pivot.table import (
    DataField,
    FieldItem,
    Location,
    PivotField,
    PivotTableStyle,
    RowColField,
    RowColItem,
    TableDefinition,
)
from openpyxl.styles import Font

PIVOT_SHEET_NAME = "Genre Pivot"
FIRST_PIVOT_ROW = 3


def text_field(name, values):
    return CacheField(name=name, sharedItems=SharedItems(_fields=[Text(v=value) for value in values], count=len(values)))


def axis_field(axis, item_count):
    items = [FieldItem(x=index) for index in range(item_count)] + [FieldItem(t="default")]
    return PivotField(axis=axis, showAll=False, items=items)


def axis_items(item_count):
    return [RowColItem(x=[Index(v=index)]) for index in range(item_count)] + [RowColItem(t="grand", x=[Index()])]


def add_genre_pivot(workbook, genre_rows, source_sheet_name):
    """Add a Pivot Table counting anime by genre (rows) and status (columns).

    genre_rows holds (title, genre, status, removed_votes) in the same order as
    the source sheet, which must have its header in row 1.
    """
    if not genre_rows or len(genre_rows[0]) != 4:
        raise ValueError("genre_rows must be non-empty rows of (title, genre, status, removed_votes)")
    if source_sheet_name not in workbook.sheetnames:
        raise ValueError(f"no sheet named {source_sheet_name}")

    titles = sorted({row[0] for row in genre_rows})
    genres = sorted({row[1] for row in genre_rows})
    statuses = sorted({row[2] for row in genre_rows})
    title_index = {title: index for index, title in enumerate(titles)}
    genre_index = {genre: index for index, genre in enumerate(genres)}
    status_index = {status: index for index, status in enumerate(statuses)}
    removed_votes = [row[3] for row in genre_rows]

    cache = CacheDefinition(
        refreshOnLoad=True,
        refreshedBy="build_workbook",
        createdVersion=6,
        refreshedVersion=6,
        minRefreshableVersion=3,
        recordCount=len(genre_rows),
        cacheSource=CacheSource(
            type="worksheet",
            worksheetSource=WorksheetSource(ref=f"A1:D{len(genre_rows) + 1}", sheet=source_sheet_name),
        ),
        cacheFields=[
            text_field("Title", titles),
            text_field("Genre", genres),
            text_field("Status", statuses),
            CacheField(
                name="Removed Votes",
                sharedItems=SharedItems(
                    containsSemiMixedTypes=False,
                    containsString=False,
                    containsNumber=True,
                    containsInteger=True,
                    minValue=min(removed_votes),
                    maxValue=max(removed_votes),
                ),
            ),
        ],
    )
    cache.records = RecordList(
        count=len(genre_rows),
        r=[
            Record(_fields=[
                Index(v=title_index[title]),
                Index(v=genre_index[genre]),
                Index(v=status_index[status]),
                Number(v=votes),
            ])
            for title, genre, status, votes in genre_rows
        ],
    )

    sheet = workbook.create_sheet(PIVOT_SHEET_NAME)
    header_row = FIRST_PIVOT_ROW + 1
    total_row = header_row + len(genres) + 1
    last_column = chr(ord("A") + len(statuses) + 1)

    pivot = TableDefinition(
        name="GenrePivot",
        cacheId=1,
        dataCaption="Values",
        createdVersion=6,
        updatedVersion=6,
        minRefreshableVersion=3,
        useAutoFormatting=True,
        itemPrintTitles=True,
        indent=0,
        outline=True,
        outlineData=True,
        multipleFieldFilters=False,
        location=Location(
            ref=f"A{FIRST_PIVOT_ROW}:{last_column}{total_row}",
            firstHeaderRow=1,
            firstDataRow=2,
            firstDataCol=1,
        ),
        pivotFields=[
            PivotField(dataField=True, showAll=False),
            axis_field("axisRow", len(genres)),
            axis_field("axisCol", len(statuses)),
            PivotField(showAll=False),
        ],
        rowFields=[RowColField(x=1)],
        rowItems=axis_items(len(genres)),
        colFields=[RowColField(x=2)],
        colItems=axis_items(len(statuses)),
        dataFields=[DataField(name="Count of Title", fld=0, subtotal="count", baseField=0, baseItem=0)],
        pivotTableStyleInfo=PivotTableStyle(
            name="PivotStyleMedium2",
            showRowHeaders=True,
            showColHeaders=True,
            showRowStripes=False,
            showColStripes=False,
            showLastColumn=True,
        ),
    )
    pivot.cache = cache
    sheet.add_pivot(pivot)

    # Excel recalculates the Pivot Table when the file opens. These cells hold
    # the same numbers so the sheet also reads correctly in other viewers.
    counts = {}
    for _, genre, status, _ in genre_rows:
        counts[(genre, status)] = counts.get((genre, status), 0) + 1
    sheet["A1"] = "Anime per genre, by review bombing status"
    sheet["A1"].font = Font(bold=True, size=14)
    sheet.cell(row=FIRST_PIVOT_ROW, column=1, value="Count of Title")
    sheet.cell(row=FIRST_PIVOT_ROW, column=2, value="Column Labels")
    sheet.append(["Row Labels"] + statuses + ["Grand Total"])
    for genre in genres:
        genre_counts = [counts.get((genre, status), 0) for status in statuses]
        sheet.append([genre] + [count or None for count in genre_counts] + [sum(genre_counts)])
    status_totals = [sum(counts.get((genre, status), 0) for genre in genres) for status in statuses]
    sheet.append(["Grand Total"] + status_totals + [sum(status_totals)])
    sheet.column_dimensions["A"].width = 18
    for column_letter in "BCD":
        sheet.column_dimensions[column_letter].width = 16
    return sheet
