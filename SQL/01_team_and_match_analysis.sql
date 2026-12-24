-- ============================================================================
-- 01_team_and_match_analysis.sql
-- Team win rates, season leaders, toss impact, chasing trends, and venues
-- ============================================================================

USE ipl_analytics;

-- 1. Overall Team Win Percentage (2022-2026)
--    Uses UNION ALL to combine team_1 and team_2 appearances, excluding ties/no-results.
WITH team_matches AS (
    SELECT match_id, team_1 AS team, match_winner, match_result
    FROM vw_ipl_match_analysis
    UNION ALL
    SELECT match_id, team_2 AS team, match_winner, match_result
    FROM vw_ipl_match_analysis
)
SELECT
    team,
    COUNT(*) AS matches_played,
    SUM(CASE WHEN team = match_winner THEN 1 ELSE 0 END) AS matches_won,
    SUM(
        CASE
            WHEN match_winner IS NOT NULL
             AND LOWER(TRIM(match_result)) NOT IN ('tie', 'tied', 'no result')
             AND team <> match_winner
            THEN 1 ELSE 0
        END
    ) AS matches_lost,
    ROUND(
        100.0 * SUM(CASE WHEN team = match_winner THEN 1 ELSE 0 END) /
        NULLIF(
            SUM(
                CASE
                    WHEN match_winner IS NOT NULL
                     AND LOWER(TRIM(match_result)) NOT IN ('tie', 'tied', 'no result')
                    THEN 1 ELSE 0
                END
            ),
            0
        ),
        2
    ) AS win_percentage
FROM team_matches
GROUP BY team
ORDER BY win_percentage DESC, matches_won DESC;


-- 2. Best Performing Team in Each Season (Window Function: DENSE_RANK)
WITH team_matches AS (
    SELECT YEAR(match_date) AS season, team_1 AS team, match_winner, match_result
    FROM vw_ipl_match_analysis
    UNION ALL
    SELECT YEAR(match_date) AS season, team_2 AS team, match_winner, match_result
    FROM vw_ipl_match_analysis
),
season_performance AS (
    SELECT
        season,
        team,
        COUNT(*) AS matches_played,
        SUM(CASE WHEN team = match_winner THEN 1 ELSE 0 END) AS matches_won,
        ROUND(
            100.0 * SUM(CASE WHEN team = match_winner THEN 1 ELSE 0 END) /
            NULLIF(
                SUM(
                    CASE
                        WHEN match_winner IS NOT NULL
                         AND LOWER(TRIM(match_result)) NOT IN ('tie', 'tied', 'no result')
                        THEN 1 ELSE 0
                    END
                ),
                0
            ),
            2
        ) AS win_percentage
    FROM team_matches
    GROUP BY season, team
),
ranked_teams AS (
    SELECT
        *,
        DENSE_RANK() OVER (
            PARTITION BY season
            ORDER BY win_percentage DESC, matches_won DESC
        ) AS season_rank
    FROM season_performance
)
SELECT season, team, matches_played, matches_won, win_percentage
FROM ranked_teams
WHERE season_rank = 1
ORDER BY season;


-- 3. Toss Decision vs. Match Outcome
SELECT
    toss_decision,
    COUNT(*) AS total_matches,
    SUM(CASE WHEN match_winner = toss_winner THEN 1 ELSE 0 END) AS toss_winner_won,
    ROUND(
        100.0 * SUM(CASE WHEN match_winner = toss_winner THEN 1 ELSE 0 END) /
        NULLIF(COUNT(*), 0),
        2
    ) AS toss_winner_win_percentage
FROM vw_ipl_match_analysis
WHERE toss_decision IS NOT NULL
GROUP BY toss_decision
ORDER BY toss_winner_win_percentage DESC;


-- 4. Batting First vs. Chasing Wins
SELECT
    CASE
        WHEN LOWER(TRIM(match_result)) LIKE 'won by % runs%' THEN 'Batting First'
        WHEN LOWER(TRIM(match_result)) LIKE 'won by % wickets%' THEN 'Chasing'
        ELSE 'Tie / No Result / Other'
    END AS victory_type,
    COUNT(*) AS total_matches
FROM vw_ipl_match_analysis
WHERE match_result IS NOT NULL
GROUP BY victory_type
ORDER BY total_matches DESC;


-- 5. Average 1st-Innings Score by Venue (Minimum 20 Matches)
WITH first_innings AS (
    SELECT
        match_id,
        SUM(total_runs) AS innings_total
    FROM deliveries_staging
    WHERE innings_number = 1
    GROUP BY match_id
)
SELECT
    m.venue,
    COUNT(*) AS matches_played,
    ROUND(AVG(i.innings_total), 2) AS avg_first_innings_score
FROM first_innings i
JOIN vw_ipl_match_analysis m
    ON i.match_id = m.match_id
WHERE m.venue IS NOT NULL
GROUP BY m.venue
HAVING COUNT(*) >= 20
ORDER BY avg_first_innings_score DESC;


-- 6. Average Powerplay Score by Team (Overs 0-5 = Overs 1-6)
WITH powerplay_totals AS (
    SELECT
        match_id,
        innings_number,
        CASE
            WHEN batting_team LIKE 'Royal Challengers%' THEN 'Royal Challengers Bengaluru'
            ELSE batting_team
        END AS team,
        SUM(total_runs) AS powerplay_runs
    FROM deliveries_staging
    WHERE over_number BETWEEN 0 AND 5
    GROUP BY
        match_id,
        innings_number,
        CASE
            WHEN batting_team LIKE 'Royal Challengers%' THEN 'Royal Challengers Bengaluru'
            ELSE batting_team
        END
)
SELECT
    team,
    COUNT(*) AS innings_played,
    ROUND(AVG(powerplay_runs), 2) AS avg_powerplay_runs
FROM powerplay_totals
GROUP BY team
ORDER BY avg_powerplay_runs DESC;
