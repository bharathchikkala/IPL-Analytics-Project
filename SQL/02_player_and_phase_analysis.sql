-- ============================================================================
-- 02_player_and_phase_analysis.sql
-- Cricket domain metrics: Strike Rate, Credited Wickets, Economy, Partnerships
-- ============================================================================

USE ipl_analytics;

-- 1. Top 10 Run Scorers (2022-2026)
SELECT
    batter,
    COUNT(DISTINCT match_id) AS matches_batted,
    SUM(batter_runs) AS total_runs,
    SUM(CASE WHEN batter_runs = 4 THEN 1 ELSE 0 END) AS fours,
    SUM(CASE WHEN batter_runs = 6 THEN 1 ELSE 0 END) AS sixes
FROM deliveries_staging
GROUP BY batter
ORDER BY total_runs DESC
LIMIT 10;


-- 2. Top 10 Batters by Strike Rate (Excludes Wides; Minimum 500 Balls Faced)
SELECT
    batter,
    SUM(batter_runs) AS total_runs,
    SUM(CASE WHEN COALESCE(wides, 0) = 0 THEN 1 ELSE 0 END) AS balls_faced,
    ROUND(
        100.0 * SUM(batter_runs) /
        NULLIF(SUM(CASE WHEN COALESCE(wides, 0) = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS strike_rate
FROM deliveries_staging
GROUP BY batter
HAVING balls_faced >= 500
ORDER BY strike_rate DESC
LIMIT 10;


-- 3. Top 10 Bowlers by Credited Wickets (Excludes Run-Outs & Retired Dismissals)
SELECT
    bowler,
    COUNT(DISTINCT match_id) AS matches_bowled,
    SUM(
        CASE
            WHEN dismissal_types IS NOT NULL
             AND TRIM(dismissal_types) <> ''
             AND LOWER(dismissal_types) NOT IN (
                 'run out', 'retired hurt', 'retired out', 'obstructing the field'
             )
            THEN wicket_count
            ELSE 0
        END
    ) AS credited_wickets
FROM deliveries_staging
GROUP BY bowler
ORDER BY credited_wickets DESC
LIMIT 10;


-- 4. Top 10 Bowlers by Economy Rate (Excludes Byes/Leg-Byes/Penalty; Min 300 Legal Balls)
SELECT
    bowler,
    COUNT(DISTINCT match_id) AS matches_bowled,
    SUM(total_runs - COALESCE(byes, 0) - COALESCE(legbyes, 0) - COALESCE(penalty, 0)) AS runs_conceded,
    SUM(CASE WHEN COALESCE(wides, 0) = 0 AND COALESCE(noballs, 0) = 0 THEN 1 ELSE 0 END) AS legal_balls,
    ROUND(
        6.0 * SUM(total_runs - COALESCE(byes, 0) - COALESCE(legbyes, 0) - COALESCE(penalty, 0)) /
        NULLIF(SUM(CASE WHEN COALESCE(wides, 0) = 0 AND COALESCE(noballs, 0) = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS economy_rate
FROM deliveries_staging
GROUP BY bowler
HAVING legal_balls >= 300
ORDER BY economy_rate ASC
LIMIT 10;


-- 5. Top 5 Run Scorers Per Season (Window Function: DENSE_RANK)
WITH player_season_runs AS (
    SELECT
        YEAR(match_date) AS season,
        batter,
        SUM(batter_runs) AS total_runs,
        COUNT(DISTINCT match_id) AS matches_played
    FROM deliveries_staging
    GROUP BY YEAR(match_date), batter
),
ranked_players AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY season
            ORDER BY total_runs DESC
        ) AS player_rank
    FROM player_season_runs
)
SELECT season, player_rank, batter, matches_played, total_runs
FROM ranked_players
WHERE season BETWEEN 2022 AND 2026
  AND player_rank <= 5
ORDER BY season, player_rank;


-- 6. Top 10 Batting Partnerships (LEAST/GREATEST merges both strike orders)
SELECT
    match_id,
    innings_number,
    LEAST(batter, non_striker) AS batter_1,
    GREATEST(batter, non_striker) AS batter_2,
    COUNT(*) AS balls_recorded,
    SUM(total_runs) AS partnership_runs
FROM deliveries_staging
WHERE batter IS NOT NULL
  AND non_striker IS NOT NULL
GROUP BY
    match_id,
    innings_number,
    LEAST(batter, non_striker),
    GREATEST(batter, non_striker)
ORDER BY partnership_runs DESC
LIMIT 10;


-- 7. Team Death-Over Run Rate & Boundary % (Overs 15-19 = Overs 16-20)
SELECT
    CASE
        WHEN batting_team LIKE '%Royal Challengers%' THEN 'Royal Challengers Bengaluru'
        ELSE batting_team
    END AS team,
    SUM(total_runs) AS death_over_runs,
    ROUND(
        6.0 * SUM(total_runs) /
        NULLIF(SUM(CASE WHEN COALESCE(wides, 0) = 0 AND COALESCE(noballs, 0) = 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS death_over_run_rate,
    ROUND(
        100.0 * SUM(CASE WHEN batter_runs IN (4, 6) THEN batter_runs ELSE 0 END) /
        NULLIF(SUM(total_runs), 0),
        2
    ) AS boundary_run_percentage
FROM deliveries_staging
WHERE over_number BETWEEN 15 AND 19
GROUP BY
    CASE
        WHEN batting_team LIKE '%Royal Challengers%' THEN 'Royal Challengers Bengaluru'
        ELSE batting_team
    END
ORDER BY death_over_run_rate DESC;
