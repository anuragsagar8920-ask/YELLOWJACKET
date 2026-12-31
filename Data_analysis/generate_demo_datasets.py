import os
import requests
import pandas as pd

# 4 Contrasting Climate Regions (Live Demo Backup)
DEMO_REGIONS = {
    "Jaisalmer_Arid_Desert": {"lat": 26.9157, "lon": 70.9083, "climate": "Drought-Prone / Arid"},
    "Cherrapunji_High_Rainfall": {"lat": 25.2702, "lon": 91.7323, "climate": "Extreme Rainfall / Subtropical Highland"},
    "Delhi_Semi_Arid_Urban": {"lat": 28.6139, "lon": 77.2090, "climate": "Semi-Arid / Urban Heat Island"},
    "Kochi_Coastal_Tropical": {"lat": 9.9312, "lon": 76.2673, "climate": "Tropical Monsoon / Coastal"},
}

START_YEAR = "2004"
END_YEAR = "2024"
PARAMETERS = "TS,PRECTOTCORR,GWETTOP"  # Land Temp, Precipitation, Soil Moisture
OUTPUT_DIR = "demo_datasets"


def fetch_and_clean(region_name: str, info: dict) -> pd.DataFrame:
    url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
    params = {
        "parameters": PARAMETERS,
        "community": "AG",
        "longitude": info["lon"],
        "latitude": info["lat"],
        "start": START_YEAR,
        "end": END_YEAR,
        "format": "JSON",
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    param_data = response.json()["properties"]["parameter"]

    df = pd.DataFrame(param_data)
    df.index.name = "YYYYMM"
    df = df.reset_index()
    # Annual summary row (YYYY13) drop karein
    df = df[~df["YYYYMM"].str.endswith("13")].copy()

    df["DATE"] = pd.to_datetime(df["YYYYMM"], format="%Y%m").dt.strftime("%Y-%m-%d")
    df["YEAR"] = df["YYYYMM"].str[:4].astype(int)
    df["MONTH"] = pd.to_datetime(df["YYYYMM"], format="%Y%m").dt.strftime("%b").str.upper()

    # Clean missing markers (-999)
    param_cols = PARAMETERS.split(",")
    df = df.replace([-999, -999.0], pd.NA)
    for col in param_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").interpolate(method="linear").ffill().bfill()

    df["LOCATION"] = region_name
    df["CLIMATE_TYPE"] = info["climate"]
    df["LAT"] = info["lat"]
    df["LON"] = info["lon"]

    cols = ["LOCATION", "CLIMATE_TYPE", "LAT", "LON", "DATE", "YEAR", "MONTH"] + param_cols
    return df[cols].sort_values("DATE").reset_index(drop=True)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    all_dfs = []

    for name, info in DEMO_REGIONS.items():
        print(f"Fetching backup data for {name}...")
        df = fetch_and_clean(name, info)

        # Individual region backups (fast frontend/demo loading ke liye)
        df.to_csv(os.path.join(OUTPUT_DIR, f"{name.lower()}.csv"), index=False)
        df.to_json(os.path.join(OUTPUT_DIR, f"{name.lower()}.json"), orient="records", indent=2)
        all_dfs.append(df)

    # Combined backup dataset
    combined = pd.concat(all_dfs, ignore_index=True)
    combined.to_csv(os.path.join(OUTPUT_DIR, "all_demo_regions.csv"), index=False)
    combined.to_json(os.path.join(OUTPUT_DIR, "all_demo_regions.json"), orient="records", indent=2)

    print(f"\nDone! Saved {len(combined)} total rows in '{OUTPUT_DIR}/'.")
    print("Files created:", os.listdir(OUTPUT_DIR))


if __name__ == "__main__":
    main()