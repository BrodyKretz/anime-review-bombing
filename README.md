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

## Files

- `pipeline/collect.py` pulls the 500 most popular anime from the AniList API.
- `sql/01_schema.sql` creates the six tables.
- `pipeline/load.py` builds `data/anime.db` from the collected data.
- `data/anime.db` is the SQLite database as collected on November 30, 2026.

## Tables

| Table | One row per | Rows |
|---|---|---|
| `anime` | anime | 500 |
| `score_votes` | anime and score (10 to 100) | 5,000 |
| `genres` | genre | 18 |
| `anime_genres` | anime and genre | 1,960 |
| `studios` | studio | 107 |
| `anime_studios` | anime and main studio | 532 |
