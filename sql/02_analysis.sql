-- 1. What does a typical anime look like?
--    Lowest-score votes (10) divided by second-lowest votes (20), averaged
--    over all 500. A natural spread tails off toward the bottom, so a ratio
--    far above this average means more rock-bottom votes than it explains.
SELECT COUNT(*) AS anime_count,
       ROUND(AVG(1.0 * lowest.votes / second_lowest.votes), 2) AS average_ratio,
       ROUND(MAX(1.0 * lowest.votes / second_lowest.votes), 2) AS largest_ratio
FROM score_votes lowest
JOIN score_votes second_lowest ON lowest.anime_id = second_lowest.anime_id
WHERE lowest.score = 10
  AND second_lowest.score = 20;

-- 2. Flag the review bombed anime.
DROP TABLE IF EXISTS vote_ratios;

CREATE TABLE vote_ratios (
    anime_id            INTEGER PRIMARY KEY,
    lowest_votes        INTEGER NOT NULL,
    second_lowest_votes INTEGER NOT NULL,
    low_vote_ratio      REAL NOT NULL,
    is_review_bombed    INTEGER NOT NULL,
    FOREIGN KEY (anime_id) REFERENCES anime (anime_id)
);

INSERT INTO vote_ratios
SELECT lowest.anime_id,
       lowest.votes,
       second_lowest.votes,
       1.0 * lowest.votes / second_lowest.votes,
       0
FROM score_votes lowest
JOIN score_votes second_lowest ON lowest.anime_id = second_lowest.anime_id
WHERE lowest.score = 10
  AND second_lowest.score = 20;

-- Review bombed means a ratio at least twice the average of all 500.
UPDATE vote_ratios
SET is_review_bombed = 1
WHERE low_vote_ratio >= 2 * (SELECT AVG(low_vote_ratio) FROM vote_ratios);

-- 3. Work out a fair score for every anime.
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

-- 4. Rank every anime before and after.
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

-- 5. The final table. A positive rank_change means the anime moved up
--    once the bombing was removed.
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
