import os
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.metrics import silhouette_score

# 1. Data Load Karna (Current AIML_02 folder se)
base_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(base_dir, "synthetic_nasa_data.csv")
df = pd.read_csv(csv_path)

# 2. Har spatial point (lat, lon) ka summary feature profile banana
spatial_df = (
    df.groupby(["latitude", "longitude"])
    .agg(
        avg_temp=("ocean_temperature", "mean"),
        std_temp=("ocean_temperature", "std"),
        avg_veg=("vegetation_index", "mean"),
        std_veg=("vegetation_index", "std"),
    )
    .reset_index()
)

# 3. Features ko normalize karna (clustering ke liye scaling zaroori hai)
feature_cols = ["latitude", "longitude", "avg_temp", "std_temp", "avg_veg", "std_veg"]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(spatial_df[feature_cols])

# 4. K-Means Clustering (k=3 regions)
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
spatial_df["kmeans_cluster"] = kmeans.fit_predict(X_scaled)
kmeans_score = silhouette_score(X_scaled, spatial_df["kmeans_cluster"])

# 5. DBSCAN Clustering (Density-based + outliers detection)
dbscan = DBSCAN(eps=1.1, min_samples=3)
spatial_df["dbscan_cluster"] = dbscan.fit_predict(X_scaled)

# DBSCAN silhouette score sirf tab nikalein jab kam se kam 2 valid clusters ban jayein
unique_db_labels = set(spatial_df["dbscan_cluster"]) - {-1}
if len(unique_db_labels) >= 2:
    valid_mask = spatial_df["dbscan_cluster"] != -1
    dbscan_score = round(
        silhouette_score(X_scaled[valid_mask], spatial_df.loc[valid_mask, "dbscan_cluster"]),
        4,
    )
else:
    dbscan_score = "N/A (less than 2 clusters)"

# 6. Results Summary Print Karna
print("=== Spatial Clustering Results ===")
print(f"Total unique locations analyzed: {len(spatial_df)}")
print(f"\nK-Means (k=3) Silhouette Score: {kmeans_score:.4f}")
print("K-Means Cluster Counts:")
print(spatial_df["kmeans_cluster"].value_counts().sort_index().to_string())

print(f"\nDBSCAN Silhouette Score: {dbscan_score}")
print("DBSCAN Cluster Counts (-1 = Outlier/Noise):")
print(spatial_df["dbscan_cluster"].value_counts().sort_index().to_string())

# 7. Clustered output ko CSV aur JSON me save karna (Backend & Visualization ke liye)
out_csv = os.path.join(base_dir, "spatial_clusters.csv")
out_json = os.path.join(base_dir, "spatial_clusters.json")

spatial_df.to_csv(out_csv, index=False)
spatial_df.to_json(out_json, orient="records", indent=2)

print(f"\nSaved clustered outputs to:\n - {out_csv}\n - {out_json}")