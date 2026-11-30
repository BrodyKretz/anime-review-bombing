DROP TABLE IF EXISTS rankings;

CREATE TABLE rankings (
    anime_id      INTEGER PRIMARY KEY,
    original_rank INTEGER NOT NULL,
    fair_rank     INTEGER NOT NULL,
    FOREIGN KEY (anime_id) REFERENCES anime (anime_id)
);

INSERT INTO rankings
SELECT anime_id,
       RANK() OVER (ORDER BY original_score DESC),
       RANK() OVER (ORDER BY fair_score DESC)
FROM fair_scores;

-- The final table: every anime with its score and rank before and after.
-- A positive rank_change means the anime moved up once the bombing was removed.
SELECT k.fair_rank,
       a.title,
       ROUND(f.original_score, 2) AS original_score,
       CASE WHEN r.is_review_bombed = 1 THEN 'Review bombed' ELSE 'Normal' END AS status,
       ROUND(f.fair_score, 2) AS fair_score,
       k.original_rank,
       k.original_rank - k.fair_rank AS rank_change
FROM anime a
JOIN vote_ratios r ON a.anime_id = r.anime_id
JOIN fair_scores f ON a.anime_id = f.anime_id
JOIN rankings k ON a.anime_id = k.anime_id
ORDER BY k.fair_rank;

-- How many anime moved up, moved down, or stayed put?
SELECT CASE
           WHEN original_rank > fair_rank THEN 'Moved up'
           WHEN original_rank < fair_rank THEN 'Moved down'
           ELSE 'No change'
       END AS movement,
       COUNT(*) AS anime_count
FROM rankings
GROUP BY movement
ORDER BY anime_count DESC;
