-- ============================================================================
-- 00_schema_setup.sql
-- Database schema and standardized match View for IPL Analytics (2022-2026)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS ipl_analytics;
USE ipl_analytics;

-- 1. Dimension Table: Match-level metadata (367 rows, 1 row per match)
CREATE TABLE IF NOT EXISTS match_info (
    match_id       VARCHAR(20) PRIMARY KEY,
    match_date     DATE,
    team_1         VARCHAR(100),
    team_2         VARCHAR(100),
    venue          VARCHAR(150),
    city           VARCHAR(100),
    toss_winner    VARCHAR(100),
    toss_decision  VARCHAR(20),
    match_winner   VARCHAR(100),
    match_result   VARCHAR(100)
);

-- 2. Fact Table: Ball-by-ball deliveries (87,690 rows, 1 row per ball)
CREATE TABLE IF NOT EXISTS deliveries_staging (
    match_id          VARCHAR(20),
    match_date        DATE,
    match_year        INT,
    team_1            VARCHAR(100),
    team_2            VARCHAR(100),
    innings_number    INT,
    batting_team      VARCHAR(100),
    over_number       INT,
    delivery_sequence INT,
    batter            VARCHAR(100),
    bowler            VARCHAR(100),
    non_striker       VARCHAR(100),
    batter_runs       INT,
    extra_runs        INT,
    total_runs        INT,
    byes              INT,
    legbyes           INT,
    wides             INT,
    noballs           INT,
    penalty           INT,
    wicket_count      INT,
    dismissal_types   VARCHAR(100),
    players_out       VARCHAR(100),
    FOREIGN KEY (match_id) REFERENCES match_info(match_id)
);

-- 3. Reusable View: Standardizes Royal Challengers Bangalore -> Bengaluru
--    without modifying the raw match_info table.
CREATE OR REPLACE VIEW vw_ipl_match_analysis AS
SELECT
    match_id,
    match_date,
    CASE
        WHEN TRIM(team_1) IN ('Royal Challengers Bangalore', 'Royal Challengers Bengaluru')
            THEN 'Royal Challengers Bengaluru'
        ELSE TRIM(team_1)
    END AS team_1,
    CASE
        WHEN TRIM(team_2) IN ('Royal Challengers Bangalore', 'Royal Challengers Bengaluru')
            THEN 'Royal Challengers Bengaluru'
        ELSE TRIM(team_2)
    END AS team_2,
    CASE
        WHEN TRIM(match_winner) IN ('Royal Challengers Bangalore', 'Royal Challengers Bengaluru')
            THEN 'Royal Challengers Bengaluru'
        ELSE NULLIF(TRIM(match_winner), '')
    END AS match_winner,
    match_result,
    venue,
    city,
    CASE
        WHEN TRIM(toss_winner) IN ('Royal Challengers Bangalore', 'Royal Challengers Bengaluru')
            THEN 'Royal Challengers Bengaluru'
        ELSE TRIM(toss_winner)
    END AS toss_winner,
    toss_decision
FROM match_info;
