import pandas as pd
import hashlib
import json
import zipfile
from pathlib import Path

folder = Path(__file__).resolve().parent

df = pd.read_csv(folder / "incidents.csv").copy()

print("Dataset loaded successfully!")
print("Total incidents:", len(df))

df["incident-date"] = pd.to_datetime(
    df["incident-date"], errors="coerce"
)

df["year"] = df["incident-date"].dt.year

healthcare = df[
    (df["sector"] == "Healthcare") &
    (df["year"].between(2020, 2023))
].copy()

healthcare["hash"] = healthcare["uuid"].apply(
    lambda x: hashlib.sha256(x.encode()).hexdigest()
)

healthcare = healthcare.sort_values(["year", "hash"])

healthcare["hash_position"] = (
    healthcare.groupby("year").cumcount() + 1
)

print("\nTotal healthcare incidents:", len(healthcare))
print(healthcare.groupby("year").size())

# Load the exclusion log
exclusions = pd.read_csv(folder / "exclusion_log.csv")

print("\nExclusions loaded:", len(exclusions))

eligible = healthcare[
    ~healthcare["uuid"].isin(exclusions["uuid"])
].copy()

selected = eligible.groupby("year").head(6).copy()

with zipfile.ZipFile(folder / "incidents.zip") as archive:

    def get_sources(uuid):
        filename = f"incidents/{uuid}.json"

        with archive.open(filename) as file:
            incident = json.load(file)

        urls = [
            source["url"]
            for source in incident.get("sources", [])
            if source.get("url")
        ]

        return " | ".join(dict.fromkeys(urls))

    selected["sources"] = selected["uuid"].apply(get_sources)

columns = [
    "year",
    "hash_position",
    "uuid",
    "victim",
    "incident-date",
    "hash",
    "sources"
]

selected[columns].to_csv(
    folder / "selected_incidents.csv",
    index=False
)

print("\nSelected incidents:")

print(
    selected[
        ["year", "hash_position", "victim"]
    ].to_string(index=False)
)

print("\nTotal selected incidents:", len(selected))

print("\nSelected incidents per year:")
print(selected.groupby("year").size())
