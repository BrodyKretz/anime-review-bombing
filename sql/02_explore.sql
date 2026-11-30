-- 1. How many votes does each anime have?
SELECT a.title,
       SUM(v.votes) AS total_votes
FROM anime a
JOIN score_votes v ON a.anime_id = v.anime_id
GROUP BY a.anime_id
ORDER BY total_votes DESC
LIMIT 10;

-- 2. Score worked out from the votes, next to the score AniList lists.
SELECT a.title,
       a.anilist_score,
       ROUND(1.0 * SUM(v.score * v.votes) / SUM(v.votes), 2) AS vote_score
FROM anime a
JOIN score_votes v ON a.anime_id = v.anime_id
GROUP BY a.anime_id
ORDER BY a.popularity DESC
LIMIT 10;

-- 3. How are the votes spread across the ten scores overall?
SELECT score,
       SUM(votes) AS total_votes,
       ROUND(100.0 * SUM(votes) / (SELECT SUM(votes) FROM score_votes), 2) AS percent_of_votes
FROM score_votes
GROUP BY score
ORDER BY score;

-- 4. Lowest-score votes compared to second-lowest votes for each anime.
--    A natural spread has fewer votes at 10 than at 20, so a high ratio
--    means more rock-bottom votes than the rest of the spread explains.
SELECT a.title,
       lowest.votes AS lowest_votes,
       second_lowest.votes AS second_lowest_votes,
       ROUND(1.0 * lowest.votes / second_lowest.votes, 2) AS low_vote_ratio
FROM anime a
JOIN score_votes lowest ON a.anime_id = lowest.anime_id
JOIN score_votes second_lowest ON a.anime_id = second_lowest.anime_id
WHERE lowest.score = 10
  AND second_lowest.score = 20
ORDER BY low_vote_ratio DESC
LIMIT 25;

-- 5. What is a typical ratio across all 500 anime?
SELECT COUNT(*) AS anime_count,
       ROUND(AVG(1.0 * lowest.votes / second_lowest.votes), 2) AS average_ratio,
       ROUND(MIN(1.0 * lowest.votes / second_lowest.votes), 2) AS smallest_ratio,
       ROUND(MAX(1.0 * lowest.votes / second_lowest.votes), 2) AS largest_ratio
FROM score_votes lowest
JOIN score_votes second_lowest ON lowest.anime_id = second_lowest.anime_id
WHERE lowest.score = 10
  AND second_lowest.score = 20;

-- 6. Split the 500 into ten equal groups by ratio to see where the tail starts.
SELECT a.title,
       ROUND(1.0 * lowest.votes / second_lowest.votes, 2) AS low_vote_ratio,
       NTILE(10) OVER (ORDER BY 1.0 * lowest.votes / second_lowest.votes) AS ratio_group
FROM anime a
JOIN score_votes lowest ON a.anime_id = lowest.anime_id
JOIN score_votes second_lowest ON a.anime_id = second_lowest.anime_id
WHERE lowest.score = 10
  AND second_lowest.score = 20
ORDER BY low_vote_ratio;

-- 7. How many anime sit at twice the average ratio or higher?
--    This is the cut-off used in 03_detect.sql.
SELECT COUNT(*) AS anime_over_cutoff
FROM score_votes lowest
JOIN score_votes second_lowest ON lowest.anime_id = second_lowest.anime_id
WHERE lowest.score = 10
  AND second_lowest.score = 20
  AND 1.0 * lowest.votes / second_lowest.votes >= 2 * (
      SELECT AVG(1.0 * l.votes / s.votes)
      FROM score_votes l
      JOIN score_votes s ON l.anime_id = s.anime_id
      WHERE l.score = 10
        AND s.score = 20
  );
