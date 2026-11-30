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

-- An anime counts as review bombed when its ratio is at least twice the
-- average ratio of all 500 (see 02_explore.sql for how that was chosen).
UPDATE vote_ratios
SET is_review_bombed = 1
WHERE low_vote_ratio >= 2 * (SELECT AVG(low_vote_ratio) FROM vote_ratios);

-- How many anime were flagged?
SELECT CASE WHEN is_review_bombed = 1 THEN 'Review bombed' ELSE 'Normal' END AS status,
       COUNT(*) AS anime_count,
       ROUND(AVG(low_vote_ratio), 2) AS average_ratio
FROM vote_ratios
GROUP BY is_review_bombed;

-- The flagged anime, worst first.
SELECT a.title,
       a.season_year,
       r.lowest_votes,
       r.second_lowest_votes,
       ROUND(r.low_vote_ratio, 2) AS low_vote_ratio
FROM anime a
JOIN vote_ratios r ON a.anime_id = r.anime_id
WHERE r.is_review_bombed = 1
ORDER BY r.low_vote_ratio DESC;
