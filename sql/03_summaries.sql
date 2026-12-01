-- 1. Which genres are review bombed most often?
--    LEFT JOIN keeps genres with no flagged anime; HAVING drops genres too
--    small to say anything about.
SELECT g.name AS genre,
       COUNT(ag.anime_id) AS anime_count,
       SUM(r.is_review_bombed) AS bombed_count,
       ROUND(100.0 * SUM(r.is_review_bombed) / COUNT(ag.anime_id), 1) AS bombed_percent
FROM genres g
LEFT JOIN anime_genres ag ON g.genre_id = ag.genre_id
LEFT JOIN vote_ratios r ON ag.anime_id = r.anime_id
GROUP BY g.genre_id
HAVING COUNT(ag.anime_id) >= 10
ORDER BY bombed_percent DESC;

-- 2. Is review bombing more common for newer anime?
SELECT CASE
           WHEN a.season_year < 2010 THEN 'Before 2010'
           WHEN a.season_year < 2020 THEN '2010 to 2019'
           ELSE '2020 and later'
       END AS release_period,
       COUNT(*) AS anime_count,
       SUM(r.is_review_bombed) AS bombed_count,
       ROUND(100.0 * SUM(r.is_review_bombed) / COUNT(*), 1) AS bombed_percent
FROM anime a
JOIN vote_ratios r ON a.anime_id = r.anime_id
GROUP BY release_period
ORDER BY MIN(a.season_year);

-- 3. The ten anime that climbed the most places.
SELECT a.title,
       k.original_rank,
       k.fair_rank,
       k.original_rank - k.fair_rank AS rank_change
FROM anime a
JOIN rankings k ON a.anime_id = k.anime_id
ORDER BY rank_change DESC, k.fair_rank
LIMIT 10;

-- 4. Do higher-scored anime get bombed more?
SELECT CASE
           WHEN f.original_score >= 85 THEN '85 and up'
           WHEN f.original_score >= 75 THEN '75 to 85'
           ELSE 'Below 75'
       END AS original_score_band,
       COUNT(*) AS anime_count,
       SUM(r.is_review_bombed) AS bombed_count
FROM vote_ratios r
JOIN fair_scores f ON r.anime_id = f.anime_id
GROUP BY original_score_band
ORDER BY MIN(f.original_score) DESC;
