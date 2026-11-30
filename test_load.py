import sqlite3

import pytest

from load import (
    anime_genre_rows,
    anime_rows,
    build_database,
    genre_rows,
    score_vote_rows,
    studio_rows,
)

SAMPLE = [
    {
        "id": 1,
        "title": {"romaji": "Shingeki no Kyojin", "english": "Attack on Titan"},
        "format": "TV",
        "seasonYear": 2013,
        "popularity": 900,
        "meanScore": 85,
        "genres": ["Drama", "Action"],
        "studios": {"nodes": [{"id": 10, "name": "WIT STUDIO"}]},
        "stats": {"scoreDistribution": [{"score": 10, "amount": 30}, {"score": 20, "amount": 10}]},
    },
    {
        "id": 2,
        "title": {"romaji": "Mushishi", "english": None},
        "format": "TV",
        "seasonYear": 2005,
        "popularity": 400,
        "meanScore": 86,
        "genres": ["Drama"],
        "studios": {"nodes": [{"id": 10, "name": "WIT STUDIO"}, {"id": 20, "name": "Artland"}]},
        "stats": {"scoreDistribution": [{"score": 10, "amount": 3}, {"score": 20, "amount": 4}]},
    },
]


def test_title_falls_back_to_romaji():
    assert [row[1] for row in anime_rows(SAMPLE)] == ["Attack on Titan", "Mushishi"]


def test_one_vote_row_per_anime_and_score():
    assert score_vote_rows(SAMPLE) == [(1, 10, 30), (1, 20, 10), (2, 10, 3), (2, 20, 4)]


def test_genres_are_unique_and_linked():
    assert genre_rows(SAMPLE) == [(1, "Action"), (2, "Drama")]
    assert sorted(anime_genre_rows(SAMPLE)) == [(1, 1), (1, 2), (2, 2)]


def test_shared_studio_stored_once():
    assert studio_rows(SAMPLE) == [(10, "WIT STUDIO"), (20, "Artland")]


def test_empty_list_rejected():
    with pytest.raises(ValueError):
        anime_rows([])


def test_build_database_fills_every_table(tmp_path):
    database_path = tmp_path / "anime.db"
    build_database(SAMPLE, database_path)
    build_database(SAMPLE, database_path)
    connection = sqlite3.connect(database_path)
    counts = {
        table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in ["anime", "score_votes", "genres", "anime_genres", "studios", "anime_studios"]
    }
    connection.close()
    assert counts == {
        "anime": 2,
        "score_votes": 4,
        "genres": 2,
        "anime_genres": 3,
        "studios": 2,
        "anime_studios": 3,
    }
