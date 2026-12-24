
# Imports pandas for reading and validating the combined CSV.
import pandas as pd

# Imports Path to locate the CSV file in the current project folder.
from pathlib import Path

# Defines the path to our combined IPL dataset.
CSV_PATH = Path.cwd() / "ipl_deliveries_2022_2026.csv"

# Reads the combined CSV into a Pandas DataFrame.
df = pd.read_csv(CSV_PATH)

# Converts the match_date column into proper datetime values.
df["match_date"] = pd.to_datetime(df["match_date"], errors="coerce")

# Extracts the year from each match date for season-wise validation.
df["match_year"] = df["match_date"].dt.year

# Prints a heading for the overall dataset summary.
print("\n========== DATASET SUMMARY ==========")

# Displays the total number of delivery records.
print("Total delivery records:", len(df))

# Displays the number of unique matches in the dataset.
print("Unique matches:", df["match_id"].nunique())

# Displays the number of columns in the dataset.
print("Total columns:", len(df.columns))

# Displays the minimum match date found in the dataset.
print("First match date:", df["match_date"].min())

# Displays the maximum match date found in the dataset.
print("Last match date:", df["match_date"].max())

# Prints a heading for the season-wise match counts.
print("\n========== MATCHES BY YEAR ==========")

# Counts unique matches separately for each year.
matches_by_year = df.groupby("match_year")["match_id"].nunique()

# Prints the number of unique matches for each year.
print(matches_by_year)

# Prints a heading for missing-value checks.
print("\n========== MISSING VALUES ==========")

# Counts missing values in every column.
missing_values = df.isna().sum()

# Displays only columns that contain missing values.
print(missing_values[missing_values > 0])

# Prints a message if every column has complete values.
if missing_values.sum() == 0:
    print("No missing values found.")

# Prints a heading for duplicate-delivery checks.
print("\n========== DUPLICATE DELIVERIES ==========")

# Defines the fields that identify a delivery within a match.
delivery_key = [
    "match_id",
    "innings_number",
    "over_number",
    "delivery_sequence"
]

# Counts records that repeat the same delivery key.
duplicate_count = df.duplicated(subset=delivery_key).sum()

# Displays the number of duplicate delivery records.
print("Duplicate delivery records:", duplicate_count)

# Prints a heading for run and wicket totals.
print("\n========== RUNS AND WICKETS ==========")

# Calculates the sum of all recorded delivery runs.
print("Total runs:", df["total_runs"].sum())

# Calculates the sum of batter runs.
print("Batter runs:", df["batter_runs"].sum())

# Calculates the sum of recorded extras.
print("Extra runs:", df["extra_runs"].sum())

# Calculates the total wicket records represented in the dataset.
print("Total recorded wicket events:", df["wicket_count"].sum())

# Prints a heading for the required year-range check.
print("\n========== YEAR RANGE CHECK ==========")

# Checks whether every match date belongs to 2022 through 2026.
valid_years = df["match_year"].between(2022, 2026).all()

# Displays whether the dataset contains only the required years.
print("All match dates within 2022-2026:", valid_years)

# Displays any rows whose dates could not be parsed.
print("Rows with invalid match dates:", df["match_date"].isna().sum())

# Prints a heading for the final validation status.
print("\n========== VALIDATION STATUS ==========")

# Reports whether the basic structural checks have passed.
if valid_years and duplicate_count == 0 and df["match_date"].notna().all():
    print("Basic validation checks passed.")
else:
    print("Review the validation results before proceeding.")

# Reminds us that source-level reconciliation is a separate check.
print("Note: Source JSON reconciliation is still required.")
