import os
import json
import pandas as pd
import numpy as np
from sklearn.feature_selection import mutual_info_regression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error

# 1. Data Load Karna
base_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(base_dir, "synthetic_nasa_data.csv")
df = pd.read_csv(csv_path)

# Date se month feature nikalna (seasonality ke liye)
df["date"] = pd.to_datetime(df["date"])
df["month"] = df["date"].dt.month

# 2. Correlation Metrics: Ocean Temperature vs Vegetation Index
pearson_corr = df["ocean_temperature"].corr(df["vegetation_index"], method="pearson")
spearman_corr = df["ocean_temperature"].corr(df["vegetation_index"], method="spearman")

features = ["ocean_temperature", "latitude", "longitude", "month"]
X = df[features]
y = df["vegetation_index"]

# Mutual Information (non-linear dependency)
mi_scores = mutual_info_regression(X, y, random_state=42)
mi_dict = {feat: round(float(score), 4) for feat, score in zip(features, mi_scores)}

# 3. Train/Test Split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 4. Non-Linear Model 1: Polynomial Regression (degree=2 on ocean_temperature)
poly = PolynomialFeatures(degree=2, include_bias=False)
X_train_poly = poly.fit_transform(X_train[["ocean_temperature"]])
X_test_poly = poly.transform(X_test[["ocean_temperature"]])

poly_model = LinearRegression()
poly_model.fit(X_train_poly, y_train)
y_pred_poly = poly_model.predict(X_test_poly)

poly_r2 = r2_score(y_test, y_pred_poly)
poly_rmse = np.sqrt(mean_squared_error(y_test, y_pred_poly))

# 5. Non-Linear Model 2: Random Forest Regressor (All features)
rf_model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1)
rf_model.fit(X_train, y_train)
y_pred_rf = rf_model.predict(X_test)

rf_r2 = r2_score(y_test, y_pred_rf)
rf_rmse = np.sqrt(mean_squared_error(y_test, y_pred_rf))

feat_importance = {
    feat: round(float(imp), 4)
    for feat, imp in zip(features, rf_model.feature_importances_)
}

# 6. Results Summary JSON tayar karna
results = {
    "target_pair": "ocean_temperature vs vegetation_index",
    "linear_vs_rank_correlation": {
        "pearson_r": round(float(pearson_corr), 4),
        "spearman_rho": round(float(spearman_corr), 4),
    },
    "mutual_information_scores": mi_dict,
    "models": {
        "polynomial_regression_deg2": {
            "features_used": ["ocean_temperature"],
            "r2_score": round(float(poly_r2), 4),
            "rmse": round(float(poly_rmse), 4),
        },
        "random_forest_regressor": {
            "features_used": features,
            "r2_score": round(float(rf_r2), 4),
            "rmse": round(float(rf_rmse), 4),
            "feature_importance": feat_importance,
        },
    },
}

out_json = os.path.join(base_dir, "correlation_results.json")
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

# 7. Clean Print Output
print("=== Multi-Variable Correlation & Non-Linear Modeling ===")
print(f"Pearson Correlation (linear):  {results['linear_vs_rank_correlation']['pearson_r']}")
print(f"Spearman Correlation (rank):   {results['linear_vs_rank_correlation']['spearman_rho']}")
print("\nMutual Information Scores (non-linear):")
for k, v in mi_dict.items():
    print(f"  - {k}: {v}")

print(f"\nPolynomial Regression (deg=2) -> R2: {results['models']['polynomial_regression_deg2']['r2_score']}, RMSE: {results['models']['polynomial_regression_deg2']['rmse']}")
print(f"Random Forest Regressor       -> R2: {results['models']['random_forest_regressor']['r2_score']}, RMSE: {results['models']['random_forest_regressor']['rmse']}")
print("\nRandom Forest Feature Importance:")
for k, v in feat_importance.items():
    print(f"  - {k}: {v}")

print(f"\nSaved correlation results to:\n - {out_json}")