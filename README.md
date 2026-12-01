This project is meant to showcase SQL. The Python that pulls the data from AniList, loads it into SQLite and builds the Excel workbook was generated with AI, since that part is plumbing and not the point of the project.

# Anime Review Bombing: Finding Fair Scores with SQL

INFO 3401 Portfolio Project 2, Brody Kretz.

## Question

Among the 500 most popular anime on AniList, which ones show signs of review bombing, and how much would their scores and rankings change if the suspicious votes were removed?

## Data

AniList's public API reports how many users gave each anime each score from 10 to 100. Honest low ratings tail off toward the bottom of the scale, so an anime with far more votes at the lowest score than at the second-lowest is a candidate for review bombing.

## Method

1. Collect the 500 most popular anime and their vote counts per score.
2. Load them into a SQLite database.
3. Use SQL to flag likely review bombing, recompute a fair score without the excess lowest-score votes, and rank every anime before and after.
4. Summarize the results in an Excel Table and Pivot Table.

The data only shows vote counts, not individual voters, so the fair score is an estimate.

## How review bombing is detected

For each anime, the lowest-score votes (10) are divided by the second-lowest votes (20). Across the 500 anime that ratio averages 1.96. An anime is flagged when its ratio is at least twice that average.

For a flagged anime, the votes removed are the lowest-score votes beyond what an average anime would have for its second-lowest count. The fair score is the score recomputed without them.

## Findings

- 26 of the 500 anime are flagged as review bombed, with 9,874 votes removed in total.
- The scores barely move. The average gain is 0.2 points out of 100 and the largest is 0.43 (Fullmetal Alchemist: Brotherhood, 1,885 votes removed out of 357,549).
- The rankings move a little more because top scores sit close together. 18 anime move up, 34 move down and 448 stay put. The biggest climb is Witch Hat Atelier, from 60th to 54th.
- Review bombing targets the top of the chart. 24 of the 26 flagged anime score 85 or higher, about one in four anime in that band.
- It is more common for recent anime: 10.1% of those from 2020 on are flagged, against 2.4% for 2010 to 2019.
- Sports is the most affected genre, with 5 of its 17 anime flagged (four Haikyu!! seasons and Hajime no Ippo).

## Excel workbook

The Excel Table of all 500 anime, with arrows on the rank change:

![Rankings table](images/rankings.jpg)

The Pivot Table of anime per genre, split by status:

![Genre Pivot Table](images/genre_pivot.jpg)

## Limits

- The data has vote counts, not voters, so removed votes are an estimate and no individual reviewer is identified.
- Highly rated anime get very few honest low votes, which makes their ratio easy to push up. Some of the flagged anime may have a high ratio for that reason alone.
- The cut-off of twice the average is a judgment call. A lower cut-off flags more anime.

## How to run it

One command does everything: pulls the data from AniList, loads it into SQLite, runs the analysis SQL, and builds the Excel workbook.

```
python pipeline/run.py
```

It needs Python with `openpyxl` installed. Each run pulls the current vote counts, so the numbers can shift a little from the findings above.

## Files

- `pipeline/run.py` runs the whole project in one command.
- `pipeline/collect.py` pulls the 500 most popular anime from the AniList API.
- `pipeline/load.py` builds `data/anime.db` from the collected data.
- `pipeline/build_workbook.py` and `pipeline/pivot.py` build the Excel workbook.
- `sql/01_schema.sql` creates the six data tables.
- `sql/02_analysis.sql` flags the review bombed anime, recomputes each score without the excess votes, and ranks every anime before and after.
- `sql/03_summaries.sql` breaks the results down by genre, release period and score, and lists the biggest movers.
- `data/anime.db` is the SQLite database as collected on November 30, 2026.
- `results/anime_review_bombing.xlsx` has three sheets: an Excel Table of all 500 anime with arrows on the rank change, a table of every anime and genre, and a Pivot Table counting anime per genre by status.

To see the output of one SQL file, run it on its own, for example `sqlite3 -header -column data/anime.db < sql/03_summaries.sql`. Run `02_analysis.sql` before `03_summaries.sql`.

## Tables

| Table | One row per | Rows |
|---|---|---|
| `anime` | anime | 500 |
| `score_votes` | anime and score (10 to 100) | 5,000 |
| `genres` | genre | 18 |
| `anime_genres` | anime and genre | 1,960 |
| `studios` | studio | 107 |
| `anime_studios` | anime and main studio | 532 |
| `vote_ratios` | anime, with its low-vote ratio and flag | 500 |
| `fair_scores` | anime, with original and fair score | 500 |
| `rankings` | anime, with rank before and after | 500 |
