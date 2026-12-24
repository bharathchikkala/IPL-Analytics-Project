
# Imports Python's JSON module to read Cricsheet match files.
import json

# Imports Path to work with Windows folders and file paths.
from pathlib import Path

# Imports pandas to create and combine tabular data.
import pandas as pd

# Stores the folder containing all your IPL JSON match files.
DATA_FOLDER = Path(r"D:\Sports Project\IPL Data(2008 - 2026)")

# Stores the first year we want to include in our project.
START_YEAR = 2022

# Stores the final year we want to include in our project.
END_YEAR = 2026

# Creates an empty list to collect flattened delivery records.
all_deliveries = []

# Creates a counter for JSON files that match our year range.
selected_matches = 0

# Finds every JSON file in the IPL data folder.
for file_path in DATA_FOLDER.glob("*.json"):

    # Opens the current JSON file using UTF-8 encoding.
    with file_path.open("r", encoding="utf-8") as file:

        # Converts the JSON content into a Python dictionary.
        match_data = json.load(file)

    # Extracts the match information section.
    match_info = match_data["info"]

    # Reads the match date and takes its year.
    match_year = int(match_info["dates"][0][:4])

    # Skips matches outside the required year range.
    if match_year < START_YEAR or match_year > END_YEAR:
        continue

    # Counts this match because it belongs to our selected years.
    selected_matches += 1

    # Extracts the two competing teams.
    teams = match_info["teams"]

    # Stores the first team listed in the match information.
    team_1 = teams[0]

    # Stores the second team listed in the match information.
    team_2 = teams[1]

    # Extracts the match date as a string.
    match_date = match_info["dates"][0]

    # Uses the JSON filename as the match ID.
    match_id = file_path.stem

    # Loops through every innings in the match.
    for innings_number, innings in enumerate(match_data["innings"], start=1):

        # Identifies the team batting in this innings.
        batting_team = innings["team"]

        # Loops through every over in the innings.
        for over in innings["overs"]:

            # Reads the over number from the JSON structure.
            over_number = over["over"]

            # Loops through every recorded delivery in this over.
            for delivery_sequence, delivery in enumerate(over["deliveries"], start=1):

                # Extracts batter runs and defaults to zero if absent.
                batter_runs = delivery["runs"].get("batter", 0)

                # Extracts extras conceded on this delivery.
                extra_runs = delivery["runs"].get("extras", 0)

                # Extracts the total runs scored on this delivery.
                total_runs = delivery["runs"].get("total", 0)

                # Extracts extras details, using an empty dictionary if absent.
                extras = delivery.get("extras", {})

                # Extracts wicket records, using an empty list if absent.
                wickets = delivery.get("wickets", [])

                # Creates one flat record for the current delivery.
                all_deliveries.append({
                    "match_id": match_id,
                    "match_date": match_date,
                    "match_year": match_year,
                    "team_1": team_1,
                    "team_2": team_2,
                    "innings_number": innings_number,
                    "batting_team": batting_team,
                    "over_number": over_number,
                    "delivery_sequence": delivery_sequence,
                    "batter": delivery["batter"],
                    "bowler": delivery["bowler"],
                    "non_striker": delivery["non_striker"],
                    "batter_runs": batter_runs,
                    "extra_runs": extra_runs,
                    "total_runs": total_runs,
                    "byes": extras.get("byes", 0),
                    "legbyes": extras.get("legbyes", 0),
                    "wides": extras.get("wides", 0),
                    "noballs": extras.get("noballs", 0),
                    "penalty": extras.get("penalty", 0),
                    "wicket_count": len(wickets),
                    "dismissal_types": ", ".join(
                        wicket.get("kind", "") for wicket in wickets
                    ),
                    "players_out": ", ".join(
                        wicket.get("player_out", "") for wicket in wickets
                    )
                })

# Converts all collected delivery records into a Pandas DataFrame.
deliveries_df = pd.DataFrame(all_deliveries)

# Converts match dates into Pandas datetime values.
deliveries_df["match_date"] = pd.to_datetime(deliveries_df["match_date"])

# Creates the output CSV path inside the project folder.
output_path = Path.cwd() / "ipl_deliveries_2022_2026.csv"

# Saves the combined delivery data without a Pandas index column.
deliveries_df.to_csv(output_path, index=False)

# Prints how many matches were selected.
print("Selected matches:", selected_matches)

# Prints how many delivery records were extracted.
print("Total delivery records:", len(deliveries_df))

# Prints the number of unique matches in the final dataset.
print("Unique matches:", deliveries_df["match_id"].nunique())

# Prints the output CSV file location.
print("CSV saved to:", output_path)

# Displays the first five delivery records for inspection.
print(deliveries_df.head())
