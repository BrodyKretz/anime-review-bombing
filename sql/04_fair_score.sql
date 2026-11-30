DROP TABLE IF EXISTS fair_scores;

CREATE TABLE fair_scores (
    anime_id       INTEGER PRIMARY KEY,
    total_votes    INTEGER NOT NULL,
    original_score REAL NOT NULL,
    removed_votes  INTEGER NOT NULL,
    fair_score     REAL,
    FOREIGN KEY (anime_id) REFERENCES anime (anime_id)
);

-- For a review bombed anime, the votes to remove are the lowest-score votes
-- beyond what an average anime would have for its second-lowest count.
INSERT INTO fair_scores
SELECT v.anime_id,
       SUM(v.votes),
       1.0 * SUM(v.score * v.votes) / SUM(v.votes),
       CASE
           WHEN r.is_review_bombed = 1
               THEN ROUND(r.lowest_votes - r.second_lowest_votes * (SELECT AVG(low_vote_ratio) FROM vote_ratios))
           ELSE 0
       END,
       NULL
FROM score_votes v
JOIN vote_ratios r ON v.anime_id = r.anime_id
GROUP BY v.anime_id;

-- Every removed vote was a score of 10, so take 10 points per removed vote
-- out of the total and divide by the votes that are left.
UPDATE fair_scores
SET fair_score = (original_score * total_votes - 10 * removed_votes) / (total_votes - removed_votes);

-- How much did removing those votes move the scores?
SELECT COUNT(*) AS bombed_anime,
       SUM(removed_votes) AS total_removed_votes,
       ROUND(AVG(fair_score - original_score), 3) AS average_score_gain,
       ROUND(MAX(fair_score - original_score), 3) AS largest_score_gain
FROM fair_scores
WHERE removed_votes > 0;

-- Review bombed anime, biggest score gain first.
SELECT a.title,
       f.total_votes,
       f.removed_votes,
       ROUND(f.original_score, 2) AS original_score,
       ROUND(f.fair_score, 2) AS fair_score,
       ROUND(f.fair_score - f.original_score, 3) AS score_gain
FROM anime a
JOIN fair_scores f ON a.anime_id = f.anime_id
WHERE f.removed_votes > 0
ORDER BY score_gain DESC;
