
import json  # Imports Python's JSON module to read the match file
import pandas as pd  # Imports Pandas to create a tabular DataFrame
from pathlib import Path  # Imports Path to handle file paths safely

# Stores the location of our sample IPL 2022 match JSON file
json_file_path = Path(r"D:\Sports Project\IPL Data(2008 - 2026)\1304047.json")

# Opens the JSON file in read mode using UTF-8 encoding
with json_file_path.open("r", encoding="utf-8") as file:
    # Loads the complete JSON data into a Python dictionary
    match_data = json.load(file)

# Gets the match ID from the JSON filename
match_id = json_file_path.stem

# Gets the match date from the match information
match_date = match_data["info"]["dates"][0]

# Gets the two teams playing in the match
teams = match_data["info"]["teams"]

# Creates an empty list to collect one dictionary per delivery
delivery_records = []

# Loops through every innings in the match
for innings_number, innings in enumerate(match_data["innings"], start=1):
    # Stores the team batting in the current innings
    batting_team = innings["team"]

    # Loops through every over in the current innings
    for over_data in innings["overs"]:
        # Gets the over number stored in the JSON
        over_number = over_data["over"]

        # Loops through every recorded delivery in the over
        for delivery_number, delivery in enumerate(over_data["deliveries"], start=1):
            # Gets the run details, using an empty dictionary if unavailable
            runs = delivery.get("runs", {})

            # Gets the extras dictionary, using an empty dictionary if unavailable
            extras = delivery.get("extras", {})

            # Gets the wicket list, using an empty list if unavailable
            wickets = delivery.get("wickets", [])

            # Creates a dictionary containing the main delivery information
            record = {
                "match_id": match_id,  # Identifies the match using its filename
                "match_date": match_date,  # Stores the date of the match
                "team_1": teams[0],  # Stores the first team listed in match information
                "team_2": teams[1],  # Stores the second team listed in match information
                "innings_number": innings_number,  # Stores the innings number
                "batting_team": batting_team,  # Stores the team currently batting
                "over_number": over_number,  # Stores the over number from the JSON
                "delivery_sequence": delivery_number,  # Stores the delivery's sequence within the over
                "batter": delivery["batter"],  # Stores the batter's name
                "bowler": delivery["bowler"],  # Stores the bowler's name
                "non_striker": delivery["non_striker"],  # Stores the batter at the non-striker's end
                "batter_runs": runs.get("batter", 0),  # Stores runs credited to the batter
                "extra_runs": runs.get("extras", 0),  # Stores runs recorded as extras
                "total_runs": runs.get("total", 0),  # Stores total runs from the delivery
                "byes": extras.get("byes", 0),  # Stores bye extras
                "legbyes": extras.get("legbyes", 0),  # Stores leg-bye extras
                "wides": extras.get("wides", 0),  # Stores wide extras
                "noballs": extras.get("noballs", 0),  # Stores no-ball extras
                "penalty": extras.get("penalty", 0),  # Stores penalty extras if present
                "wicket_count": len(wickets),  # Counts dismissal records on this delivery
                "dismissal_types": ", ".join(wicket.get("kind", "") for wicket in wickets),  # Joins dismissal types into one text field
                "players_out": ", ".join(wicket.get("player_out", "") for wicket in wickets),  # Stores dismissed player names
            }

            # Adds the delivery dictionary to our list
            delivery_records.append(record)

# Converts the list of delivery dictionaries into a Pandas DataFrame
deliveries_df = pd.DataFrame(delivery_records)

# Displays the first five rows of the flattened dataset
print("\nFirst five delivery records:")
print(deliveries_df.head())

# Displays the number of rows and columns in the DataFrame
print("\nDataFrame shape:", deliveries_df.shape)

# Displays the column names in the DataFrame
print("\nColumn names:")
print(deliveries_df.columns.tolist())

# Displays the total runs recorded across all deliveries in this match
print("\nTotal runs in the flattened data:", deliveries_df["total_runs"].sum())

# Displays the total dismissal records in this match
print("\nTotal dismissal records:", deliveries_df["wicket_count"].sum())





# Prints a heading for our basic data-quality checks
print("\nData validation checks:")

# Checks whether any delivery rows contain missing values
print("Missing values per column:")
print(deliveries_df.isnull().sum())

# Checks whether the same match and delivery sequence appears more than once
print("\nDuplicate delivery records:")
print(
    deliveries_df.duplicated(
        subset=["match_id", "innings_number", "over_number", "delivery_sequence"]
    ).sum()
)

# Checks the number of delivery records in each innings
print("\nDeliveries per innings:")
print(deliveries_df.groupby("innings_number").size())

# Checks total runs scored in each innings
print("\nRuns per innings:")
print(deliveries_df.groupby("innings_number")["total_runs"].sum())





# Prints a heading for the source-versus-DataFrame comparison
print("\nSource JSON reconciliation:")

# Calculates the total runs directly from the original JSON
source_total_runs = 0

# Counts dismissal records directly from the original JSON
source_total_wickets = 0

# Loops through every innings in the original match
for innings in match_data["innings"]:
    # Loops through every over in the current innings
    for over in innings["overs"]:
        # Loops through every delivery in the current over
        for delivery in over["deliveries"]:
            # Adds the original delivery's total runs
            source_total_runs += delivery.get("runs", {}).get("total", 0)

            # Adds the number of dismissal records on this delivery
            source_total_wickets += len(delivery.get("wickets", []))

# Displays the total runs recorded in the source JSON
print("Source JSON total runs:", source_total_runs)

# Displays the total runs recorded in the flattened DataFrame
print("Flattened DataFrame total runs:", deliveries_df["total_runs"].sum())

# Displays the total dismissals recorded in the source JSON
print("Source JSON dismissal records:", source_total_wickets)

# Displays the total dismissals recorded in the flattened DataFrame
print("Flattened DataFrame dismissal records:", deliveries_df["wicket_count"].sum())


# print(delivery_records)
# print(deliveries_df)

