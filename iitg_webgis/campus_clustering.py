
from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

PROJECT_DIR = Path(__file__).resolve().parent
INPUT_FILE = PROJECT_DIR / "campus_amenities.csv"
OUTPUT_FILE = PROJECT_DIR / "campus_clusters.csv"
SUMMARY_FILE = PROJECT_DIR / "cluster_summary.csv"

# Load the dataset using Pandas.
df = pd.read_csv(INPUT_FILE)

# Use projected coordinates in metres.
X = df[["x_utm_m", "y_utm_m"]].to_numpy()

# Compare several possible cluster counts.
results = []

for k in range(2, 9):
    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X)
    score = silhouette_score(X, labels)

    results.append({
        "k": k,
        "silhouette_score": score
    })

scores = pd.DataFrame(results)
print("\n=== CLUSTER MODEL COMPARISON ===")
print(scores.to_string(index=False))

# Select the k with the highest silhouette score.
best_k = int(
    scores.loc[scores["silhouette_score"].idxmax(), "k"]
)

print(f"\nSelected cluster count: {best_k}")

# Train the final model.
final_model = KMeans(
    n_clusters=best_k,
    random_state=42,
    n_init=10
)

df["cluster"] = final_model.fit_predict(X)

# Export each feature with its assigned cluster.
df.to_csv(OUTPUT_FILE, index=False)

# Summarize cluster sizes and geographic centres.
summary = (
    df.groupby("cluster")
    .agg(
        feature_count=("place_id", "count"),
        centre_x_utm_m=("x_utm_m", "mean"),
        centre_y_utm_m=("y_utm_m", "mean")
    )
    .reset_index()
)

summary.to_csv(SUMMARY_FILE, index=False)

print("\n=== CLUSTER SUMMARY ===")
print(summary.to_string(index=False))

print(f"\nClustered dataset saved to: {OUTPUT_FILE}")
print(f"Cluster summary saved to: {SUMMARY_FILE}")
print("\nClustering completed successfully.")
