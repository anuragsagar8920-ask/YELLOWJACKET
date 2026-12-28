import os
import json
import time
import joblib
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline

# 1. Paths Setup
base_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(base_dir, "synthetic_nasa_data.csv")
models_dir = os.path.join(base_dir, "models")
os.makedirs(models_dir, exist_ok=True)

df = pd.read_csv(csv_path)

# ---------------------------------------------------------
# 2. Train & Export Spatial Clustering Pipeline (Scaler + KMeans)
# ---------------------------------------------------------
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

cluster_features = ["latitude", "longitude", "avg_temp", "std_temp", "avg_veg", "std_veg"]
X_cluster = spatial_df[cluster_features]

clustering_pipeline = Pipeline([
    ("scaler", StandardScaler()),
    ("kmeans", KMeans(n_clusters=3, random_state=42, n_init=10)),
])
clustering_pipeline.fit(X_cluster)

cluster_model_path = os.path.join(models_dir, "spatial_kmeans_pipeline.joblib")
joblib.dump(clustering_pipeline, cluster_model_path, compress=3)

# ---------------------------------------------------------
# 3. Train & Export Non-Linear Vegetation Predictor (Poly deg=2)
# ---------------------------------------------------------
X_temp = df[["ocean_temperature"]]
y_veg = df["vegetation_index"]

veg_pipeline = Pipeline([
    ("poly", PolynomialFeatures(degree=2, include_bias=False)),
    ("regressor", LinearRegression()),
])
veg_pipeline.fit(X_temp, y_veg)

veg_model_path = os.path.join(models_dir, "vegetation_poly_model.joblib")
joblib.dump(veg_pipeline, veg_model_path, compress=3)

# ---------------------------------------------------------
# 4. Benchmark File Size & Inference Latency (for Backend)
# ---------------------------------------------------------
# Clustering inference test
sample_cluster = X_cluster.iloc[:1]
t0 = time.perf_counter()
for _ in range(100):
    _ = clustering_pipeline.predict(sample_cluster)
cluster_latency_ms = ((time.perf_counter() - t0) / 100) * 1000

# Vegetation prediction inference test
sample_temp = pd.DataFrame({"ocean_temperature": [27.5]})
t0 = time.perf_counter()
for _ in range(100):
    _ = veg_pipeline.predict(sample_temp)
veg_latency_ms = ((time.perf_counter() - t0) / 100) * 1000

# 5. Export Model Manifest JSON for Backend Team
manifest = {
    "models": [
        {
            "name": "spatial_kmeans_pipeline",
            "file": "models/spatial_kmeans_pipeline.joblib",
            "format": "joblib (compressed level 3)",
            "size_kb": round(os.path.getsize(cluster_model_path) / 1024, 2),
            "avg_inference_latency_ms": round(cluster_latency_ms, 3),
            "input_features": cluster_features,
            "output": "cluster_id (0, 1, or 2)",
        },
        {
            "name": "vegetation_poly_model",
            "file": "models/vegetation_poly_model.joblib",
            "format": "joblib (compressed level 3)",
            "size_kb": round(os.path.getsize(veg_model_path) / 1024, 2),
            "avg_inference_latency_ms": round(veg_latency_ms, 3),
            "input_features": ["ocean_temperature"],
            "output": "predicted vegetation_index (NDVI scale)",
        },
    ]
}

manifest_path = os.path.join(models_dir, "model_manifest.json")
with open(manifest_path, "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

# 6. Print Summary
print("=== Model Optimization & Export Complete ===")
for m in manifest["models"]:
    print(f"\nModel: {m['name']}")
    print(f"  - Size:    {m['size_kb']} KB")
    print(f"  - Latency: {m['avg_inference_latency_ms']} ms per prediction")
    print(f"  - File:    {m['file']}")

print(f"\nBackend manifest saved to: {manifest_path}")