
import json
import csv
from pathlib import Path
from datetime import date

# Folder containing the original individual IPL JSON files
DATA_FOLDER = Path(r"D:\Sports Project\IPL Data(2008 - 2026)")

# We only need matches from 2022 through 2026
START_YEAR = 2022
END_YEAR = 2026

# Output CSV for match-level metadata
OUTPUT_PATH = Path.cwd() / "match_info_metadata_2022_2026.csv"

# Columns matching our MySQL match_info table
COLUMNS = [
    "match_id",
    "match_date",
    "team_1",
    "team_2",
    "venue",
    "city",
    "toss_winner",
    "toss_decision",
    "match_winner",
    "match_result"
]

match_records = []

# Read each individual JSON file
for file_path in DATA_FOLDER.glob("*.json"):

    with file_path.open("r", encoding="utf-8") as file:
        match_data = json.load(file)

    info = match_data.get("info", {})

    # Extract the match date
    dates = info.get("dates", [])

    if not dates:
        continue

    match_date = str(dates[0])
    match_year = int(match_date[:4])

    # Include only matches from 2022 through 2026
    if not START_YEAR <= match_year <= END_YEAR:
        continue

    # Extract competing teams
    teams = info.get("teams", [])

    if len(teams) != 2:
        print(f"Review teams in file: {file_path.name}")
        continue

    team_1 = teams[0]
    team_2 = teams[1]

    # Extract toss information
    toss = info.get("toss", {})

    toss_winner = toss.get("winner")
    toss_decision = toss.get("decision")

    # Extract match outcome
    outcome = info.get("outcome", {})
    match_winner = outcome.get("winner")
    match_result = outcome.get("result")

    # Describe the winning margin when available
    margin = outcome.get("by", {})

    if match_winner and margin:
        if "runs" in margin:
            match_result = f"Won by {margin['runs']} runs"
        elif "wickets" in margin:
            match_result = f"Won by {margin['wickets']} wickets"

        if outcome.get("method"):
            match_result += f" ({outcome['method']})"

    elif match_winner and outcome.get("super_over"):
        match_result = "Won in Super Over"

    elif match_winner and not match_result:
        match_result = "Winner recorded; margin unavailable"

    # Build one record per match
    match_records.append({
        "match_id": file_path.stem,
        "match_date": match_date,
        "team_1": team_1,
        "team_2": team_2,
        "venue": info.get("venue"),
        "city": info.get("city"),
        "toss_winner": toss_winner,
        "toss_decision": toss_decision,
        "match_winner": match_winner,
        "match_result": match_result
    })

# Save the extracted metadata to a separate CSV
with OUTPUT_PATH.open("w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=COLUMNS)
    writer.writeheader()
    writer.writerows(match_records)

# Print summary
print("Metadata extraction completed.")
print("Total matches extracted:", len(match_records))
print("Unique match IDs:", len({
    row["match_id"] for row in match_records
}))
print("Output saved to:", OUTPUT_PATH)
