import pandas as pd
import hashlib
from pathlib import Path

folder = Path(__file__).resolve().parent

df = pd.read_csv(folder / "incidents.csv").copy()

print("Dataset loaded successfully!")
print("Total incidents:", len(df))
print("Column names:", df.columns.tolist())

# Convert incident dates to datetime
df["incident-date"] = pd.to_datetime(
    df["incident-date"], errors="coerce"
)

# Extract the year
df["year"] = df["incident-date"].dt.year

# Filter healthcare incidents from 2020-2023
healthcare = df[
    (df["sector"] == "Healthcare") &
    (df["year"].between(2020, 2023))
].copy()

# Generate SHA-256 hashes
healthcare["hash"] = healthcare["uuid"].apply(
    lambda x: hashlib.sha256(x.encode()).hexdigest()
)

# Sort incidents by year and hash
healthcare = healthcare.sort_values(["year", "hash"])

# Assign a hash position within each year
healthcare["hash_position"] = (
    healthcare.groupby("year").cumcount() + 1
)

# Display the results
print("Total healthcare incidents:", len(healthcare))
print(healthcare.groupby("year").size())

# Columns needed for incident selection
columns = [
    "year",
    "hash_position",
    "uuid",
    "victim",
    "incident-date",
    "hash"
]

# Export ranked healthcare incidents
healthcare[columns].to_csv(
    folder / "ranked_incidents.csv",
    index=False
)

print("Ranked incidents exported successfully!")
exclusions = pd.read_csv(folder / "exclusion_log.csv")
print("Exclusions loaded:", len(exclusions))

print("Matching UUIDs:",
      healthcare["uuid"].isin(exclusions["uuid"]).sum())

# Remove excluded incidents
eligible = healthcare[
    ~healthcare["uuid"].isin(exclusions["uuid"])
].copy()

# Select the first six eligible incidents per year
selected = eligible.groupby("year").head(6)

# Display selection results
print("\nSelected incidents per year:")
print(selected.groupby("year").size())
print("Total selected incidents:", len(selected))

# Display selected organizations
print(selected[["year", "hash_position", "victim"]]
      .to_string(index=False))

# Export final selected incidents
selected[columns].to_csv(
    folder / "selected_incidents.csv",
    index=False
)

print("Selected incidents exported successfully!")