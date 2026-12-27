# IPL Match & Player Analytics (2022–2026)

An end-to-end cricket analytics project that turns raw IPL ball-by-ball JSON match files into structured MySQL tables and a 4-page Power BI scouting dashboard.

## Project Overview

Ball-by-ball match records from Cricsheet are stored as nested JSON files, which cannot be queried directly in SQL or Power BI. This project flattens five seasons of IPL data into relational tables, computes phase-wise and player-level metrics in MySQL, and visualizes them for quick match and scouting comparisons.

## Pipeline Workflow

1. **JSON Parsing & Flattening (`Python/`)**
   - Processed **367 Cricsheet JSON files** covering IPL seasons **2022–2026**.
   - Extracted and flattened nested match and delivery records into **367 match rows** and **87,690 ball-by-ball rows**.

2. **Database Modeling & SQL Analysis (`SQL/`)**
   - Loaded the match and ball-by-ball datasets into **MySQL**.
   - Built SQL **Views and CTEs** to summarize player performance and match trends cleanly for reporting.

3. **Power BI Scouting Dashboard (`Dashboard/`)**
   - Built a **4-page interactive Power BI dashboard** connected to the modeled data for player comparison and match analysis.
## Dashboard Preview

![IPL Dashboard Page 1](assets/01_Tournament%20Overview.png)
![IPL Dashboard Page 2](assets/02_Batter%20Scouting.png)
![IPL Dashboard Page 3](assets/03_Bowler%20Scouting.png)
![IPL Dashboard Page 4](assets/04_1vs1%20Matchup.png)

## Tech Stack

- **Data Processing:** Python (JSON parsing)
- **Database & Querying:** MySQL (Views, CTEs)
- **BI & Visualization:** Power BI

## Repository Structure

- `Python/` — Scripts to parse and flatten raw Cricsheet JSON files
- `SQL/` — MySQL schema, Views, CTEs, and analysis queries
- `Dashboard/` — 4-page Power BI `.pbix` scouting report

## How to Run Locally

1. Download the IPL JSON dataset (2022–2026) from Cricsheet and run the scripts in `Python/` to generate the flat match and ball-by-ball tables.
2. Load those tables into MySQL and run the scripts in `SQL/` to create the Views and analysis queries.
3. Open the `.pbix` file inside `Dashboard/` in Power BI Desktop and point the data source to your local MySQL database.
