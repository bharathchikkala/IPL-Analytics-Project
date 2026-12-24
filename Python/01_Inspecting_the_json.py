
import json  # Imports Python's built-in JSON module to read JSON files
from pathlib import Path  # Imports Path to work with file and folder paths
from pprint import pprint

# Stores the path to our first IPL 2022 match JSON file
json_file_path = Path(r"D:\Sports Project\IPL Data(2008 - 2026)\1304047.json")

# Opens the JSON file in read mode using UTF-8 encoding
with json_file_path.open("r", encoding="utf-8") as file:
    # Converts the JSON content into a Python dictionary
    match_data = json.load(file)

# Prints the main sections available in the JSON file
print("Main JSON sections:")
print(match_data.keys())

# Prints the metadata about the match
print("\nMatch metadata:")
print(match_data["meta"])

# Prints the match information
print("\nMatch information:")
print(match_data["info"])

# Prints the number of innings recorded in the match
print("\nNumber of innings:", len(match_data["innings"]))

# Displays the names of the teams involved in the match
print("\nTeams:", match_data["info"]["teams"])

# Displays the match date
print("\nMatch date:", match_data["info"]["dates"])

# Displays the first innings structure for inspection
print("\nFirst innings structure:")
print(match_data["innings"][0].keys())







# Prints a heading for the first over of the first innings
print("\nFirst over structure:")

# Gets the first innings from the match
first_innings = match_data["innings"][0]

# Gets the first over from that innings
first_over = first_innings["overs"][0]

# Displays the keys available inside the first over
print(first_over.keys())

# Prints the delivery records contained in the first over
print("\nDeliveries in the first over:")
pprint(first_over["deliveries"])

# Gets the first delivery from the first over
first_delivery = first_over["deliveries"][0]

# Displays the batter's name for this delivery
print("\nBatter:", first_delivery["batter"])

# Displays the bowler's name for this delivery
print("Bowler:", first_delivery["bowler"])

# Displays the runs scored by the batter, extras, and total runs
print("Run information:")
pprint(first_delivery["runs"])

# Displays extra details if this delivery contains extras
print("\nExtras:")
pprint(first_delivery.get("extras", {}))

# Displays wicket details if a wicket was recorded on this delivery
print("\nWickets:")
pprint(first_delivery.get("wickets", []))





# Prints a heading for the delivery-type inspection
print("\nInspecting delivery types:")

# Creates a counter for the different types of extras found
extra_types = set()

# Creates a flag to record whether we find a wicket
wicket_found = False
# total_wickets = 0

# Loops through every innings in the match
for innings in match_data["innings"]:
    # Loops through every over in the current innings
    for over in innings["overs"]:
        # Loops through every delivery recorded in the over
        for delivery in over["deliveries"]:
            # Collects the names of any extras recorded on this delivery
            extra_types.update(delivery.get("extras", {}).keys())

            # Checks whether the delivery contains a wicket
            if delivery.get("wickets", []):
                # Records that at least one wicket was found
                wicket_found = True
                # total_wickets += 1

# Displays all types of extras found in this match
print("Extra types found:", sorted(extra_types))

# Displays whether any wicket was found in this match
print("Wicket found:", wicket_found)



# Prints a heading for the wicket inspection
print("\nWicket delivery details:")

# Loops through every innings in the match
for innings_number, innings in enumerate(match_data["innings"], start=1):
    # Loops through every over in the current innings
    for over in innings["overs"]:
        # Loops through every delivery in the current over
        for delivery in over["deliveries"]:
            # Checks whether this delivery contains any wicket records
            if delivery.get("wickets", []):
                # Displays the innings number
                print("\nInnings:", innings_number)

                # Displays the over number stored in the JSON
                print("Over:", over["over"])

                # Displays the batter who faced the delivery
                print("Batter:", delivery["batter"])

                # Displays the bowler who delivered the ball
                print("Bowler:", delivery["bowler"])

                # Displays the wicket records, including dismissal types
                print("Wickets:", delivery["wickets"])



# Prints a heading for the delivery field inspection
print("\nFields available in one delivery:")

# Gets the first delivery from the first over of the first innings
sample_delivery = match_data["innings"][0]["overs"][0]["deliveries"][0]

# Displays all top-level field names in that delivery
print(sample_delivery.keys())

# Displays the field names inside the runs dictionary
print("\nRun fields:", sample_delivery["runs"].keys())

# Displays the extra types recorded on this delivery, if any
print("\nExtra fields:", sample_delivery.get("extras", {}).keys())

# Displays the field names inside the first wicket record, if one exists
if sample_delivery.get("wickets", []):
    # Prints the fields available for the first wicket record
    print("\nWicket fields:", sample_delivery["wickets"][0].keys())
else:
    # Explains why wicket fields cannot be displayed for this delivery
    print("\nNo wicket recorded on this sample delivery.")



