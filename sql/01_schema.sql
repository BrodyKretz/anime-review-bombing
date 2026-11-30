CREATE TABLE anime (
    anime_id      INTEGER PRIMARY KEY,
    title         TEXT NOT NULL,
    format        TEXT,
    season_year   INTEGER,
    popularity    INTEGER NOT NULL,
    anilist_score INTEGER
);

CREATE TABLE score_votes (
    anime_id INTEGER NOT NULL,
    score    INTEGER NOT NULL,
    votes    INTEGER NOT NULL,
    PRIMARY KEY (anime_id, score),
    FOREIGN KEY (anime_id) REFERENCES anime (anime_id)
);

CREATE TABLE genres (
    genre_id INTEGER PRIMARY KEY,
    name     TEXT NOT NULL
);

CREATE TABLE anime_genres (
    anime_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    PRIMARY KEY (anime_id, genre_id),
    FOREIGN KEY (anime_id) REFERENCES anime (anime_id),
    FOREIGN KEY (genre_id) REFERENCES genres (genre_id)
);

CREATE TABLE studios (
    studio_id INTEGER PRIMARY KEY,
    name      TEXT NOT NULL
);

CREATE TABLE anime_studios (
    anime_id  INTEGER NOT NULL,
    studio_id INTEGER NOT NULL,
    PRIMARY KEY (anime_id, studio_id),
    FOREIGN KEY (anime_id) REFERENCES anime (anime_id),
    FOREIGN KEY (studio_id) REFERENCES studios (studio_id)
);
