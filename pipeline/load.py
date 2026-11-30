import json
import sqlite3
from pathlib import Path

from collect import RAW_PATH

SCHEMA_PATH = Path("sql/01_schema.sql")
DATABASE_PATH = Path("data/anime.db")


def check_anime_list(anime_list):
    if not isinstance(anime_list, list) or not anime_list:
        raise ValueError("anime_list must be a non-empty list")


def anime_rows(anime_list):
    check_anime_list(anime_list)
    return [
        (
            anime["id"],
            anime["title"]["english"] or anime["title"]["romaji"],
            anime["format"],
            anime["seasonYear"],
            anime["popularity"],
            anime["meanScore"],
        )
        for anime in anime_list
    ]


def score_vote_rows(anime_list):
    check_anime_list(anime_list)
    return [
        (anime["id"], bucket["score"], bucket["amount"])
        for anime in anime_list
        for bucket in anime["stats"]["scoreDistribution"]
    ]


def genre_rows(anime_list):
    check_anime_list(anime_list)
    names = sorted({name for anime in anime_list for name in anime["genres"]})
    return [(genre_id, name) for genre_id, name in enumerate(names, start=1)]


def anime_genre_rows(anime_list):
    genre_ids = {name: genre_id for genre_id, name in genre_rows(anime_list)}
    return [(anime["id"], genre_ids[name]) for anime in anime_list for name in anime["genres"]]


def studio_rows(anime_list):
    check_anime_list(anime_list)
    studios = {
        studio["id"]: studio["name"]
        for anime in anime_list
        for studio in anime["studios"]["nodes"]
    }
    return sorted(studios.items())


def anime_studio_rows(anime_list):
    check_anime_list(anime_list)
    return [
        (anime["id"], studio["id"])
        for anime in anime_list
        for studio in anime["studios"]["nodes"]
    ]


def build_database(anime_list, database_path, schema_path=SCHEMA_PATH):
    database_path = Path(database_path)
    if database_path.exists():
        database_path.unlink()
    database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    with connection:
        connection.executescript(Path(schema_path).read_text())
        connection.executemany("INSERT INTO anime VALUES (?, ?, ?, ?, ?, ?)", anime_rows(anime_list))
        connection.executemany("INSERT INTO score_votes VALUES (?, ?, ?)", score_vote_rows(anime_list))
        connection.executemany("INSERT INTO genres VALUES (?, ?)", genre_rows(anime_list))
        connection.executemany("INSERT INTO anime_genres VALUES (?, ?)", anime_genre_rows(anime_list))
        connection.executemany("INSERT INTO studios VALUES (?, ?)", studio_rows(anime_list))
        connection.executemany("INSERT INTO anime_studios VALUES (?, ?)", anime_studio_rows(anime_list))
    connection.close()


def main():
    anime_list = json.loads(RAW_PATH.read_text())
    build_database(anime_list, DATABASE_PATH)
    print(f"loaded {len(anime_list)} anime into {DATABASE_PATH}")


if __name__ == "__main__":
    main()
