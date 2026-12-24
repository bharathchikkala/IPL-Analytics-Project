
# Imports json to read the original Cricsheet files.
import json

# Imports Path to work with Windows file paths.
from pathlib import Path

# Imports pandas to read and compare the flattened CSV.
import pandas as pd

# Defines the folder containing the original IPL JSON files.
DATA_FOLDER = Path(r"D:\Sports Project\IPL Data(2008 - 2026)")

# Defines the path to our combined delivery dataset.
CSV_PATH = Path.cwd() / "ipl_deliveries_2022_2026.csv"

# Loads the combined delivery records into a DataFrame.
df = pd.read_csv(CSV_PATH)

# Creates an empty list to store reconciliation results.
reconciliation_results = []

# Finds every JSON file directly inside the source folder.
for file_path in DATA_FOLDER.glob("*.json"):

    # Opens the current source JSON file.
    with file_path.open("r", encoding="utf-8") as file:

        # Converts the JSON content into a Python dictionary.
        match_data = json.load(file)

    # Extracts the match information section.
    match_info = match_data["info"]

    # Reads the year from the match date.
    match_year = int(match_info["dates"][0][:4])

    # Skips source matches outside the selected years.
    if match_year < 2022 or match_year > 2026:
        continue

    # Uses the filename without its extension as the match ID.
    match_id = file_path.stem

    # Initializes the source delivery counter.
    source_deliveries = 0

    # Initializes the source total-runs counter.
    source_runs = 0

    # Initializes the source wicket-event counter.
    source_wickets = 0

    # Loops through every innings in the source match.
    for innings in match_data["innings"]:

        # Loops through every over in the innings.
        for over in innings["overs"]:

            # Loops through every recorded delivery in the over.
            for delivery in over["deliveries"]:

                # Counts this recorded delivery, including extras.
                source_deliveries += 1

                # Adds the total runs recorded for this delivery.
                source_runs += delivery["runs"].get("total", 0)

                # Counts the wicket records on this delivery.
                source_wickets += len(delivery.get("wickets", []))

    # Filters the flattened dataset to the current match.
    match_rows = df[df["match_id"].astype(str) == match_id]

    # Counts the extracted delivery records for this match.
    csv_deliveries = len(match_rows)

    # Sums the extracted total runs for this match.
    csv_runs = match_rows["total_runs"].sum()

    # Sums the extracted wicket events for this match.
    csv_wickets = match_rows["wicket_count"].sum()

    # Checks whether the source and CSV values agree.
    deliveries_match = source_deliveries == csv_deliveries

    # Checks whether the source and CSV run totals agree.
    runs_match = source_runs == csv_runs

    # Checks whether the source and CSV wicket counts agree.
    wickets_match = source_wickets == csv_wickets

    # Stores the comparison results for this match.
    reconciliation_results.append({
        "match_id": match_id,
        "match_year": match_year,
        "source_deliveries": source_deliveries,
        "csv_deliveries": csv_deliveries,
        "source_runs": source_runs,
        "csv_runs": csv_runs,
        "source_wickets": source_wickets,
        "csv_wickets": csv_wickets,
        "deliveries_match": deliveries_match,
        "runs_match": runs_match,
        "wickets_match": wickets_match
    })

# Converts all match-level comparisons into a DataFrame.
results_df = pd.DataFrame(reconciliation_results)

# Identifies matches with at least one failed comparison.
failed_matches = results_df[
    (~results_df["deliveries_match"])
    | (~results_df["runs_match"])
    | (~results_df["wickets_match"])
]

# Prints the number of source matches examined.
print("Source matches checked:", len(results_df))

# Prints how many matches passed every comparison.
print("Matches fully reconciled:", len(results_df) - len(failed_matches))

# Prints how many matches have at least one mismatch.
print("Matches with mismatches:", len(failed_matches))

# Prints the total source delivery count.
print("Source deliveries:", results_df["source_deliveries"].sum())

# Prints the total CSV delivery count for matched source files.
print("CSV deliveries:", results_df["csv_deliveries"].sum())

# Displays details of mismatched matches, if any exist.
if not failed_matches.empty:
    print("\nMatches requiring investigation:")
    print(failed_matches.to_string(index=False))
else:
    # Confirms that all checked source matches agree with the CSV.
    print("All checked matches reconcile successfully.")

# Groups the reconciliation results by season.
print("\nMatches checked by year:")
print(results_df.groupby("match_year")["match_id"].count())

# Saves the full reconciliation report for future auditing.
results_df.to_csv(
    Path.cwd() / "ipl_reconciliation_report.csv",
    index=False
)

# Confirms where the reconciliation report was saved.
print("\nReport saved: ipl_reconciliation_report.csv")
