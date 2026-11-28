
from pathlib import Path
import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
WEBSITE_DIR = PROJECT_DIR.parent / "website"

df = pd.read_csv(PROJECT_DIR / "campus_clusters.csv")

columns = [
    "place_id",
    "name",
    "layer",
    "longitude",
    "latitude",
    "cluster"
]

output = WEBSITE_DIR / "campus_clusters.json"

df[columns].to_json(
    output,
    orient="records",
    indent=2
)

print(f"Exported {len(df)} clustered features.")
print(f"File saved to: {output}")
