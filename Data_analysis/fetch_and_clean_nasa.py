import os
import json
import requests
import pandas as pd

# 1. Configuration: Contrasting Regions (Drought-prone vs High-rainfall)
REGIONS = {
    "Jaisalmer_DroughtProne": {"lat": 26.9157, "lon": 70.9083},
    "Cherrapunji_HighRainfall": {"lat": 25.2702, "lon": 91.7323},
}

START_YEAR = "2004"
END_YEAR = "2024"
PARAMETERS = "TS,PRECTOTCORR,GWETTOP"  # Temp, Rainfall, Soil Moisture
OUTPUT_DIR = "."


def fetch_nasa_power_monthly(lat: float, lon: float, start: str, end: str, params: str) -> pd.DataFrame:
    """NASA POWER API se monthly data fetch karke clean long-format DataFrame return karta hai."""
    url = "https://power.larc.nasa.gov/api/temporal/monthly/point"
    query_params = {
        "parameters": params,
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": start,
        "end": end,
        "format": "JSON",  # JSON format header-parsing errors se bachata hai
    }

    response = requests.get(url, params=query_params, timeout=30)
    response.raise_for_status()
    data = response.json()

    # Extract parameter dictionary
    param_data = data["properties"]["parameter"]
    df = pd.DataFrame(param_data)

    # Index is YYYYMM (note: YYYY13 represents Annual average in NASA POWER, usko drop karenge)
    df.index.name = "YYYYMM"
    df = df.reset_index()
    df = df[~df["YYYYMM"].str.endswith("13")].copy()

    # Convert YYYYMM to proper Datetime
    df["DATE"] = pd.to_datetime(df["YYYYMM"], format="%Y%m")
    df["YEAR"] = df["DATE"].dt.year
    df["MONTH"] = df["DATE"].dt.strftime("%b").str.upper()

    # Replace NASA missing value markers (-999) with NaN
    df = df.replace([-999, -999.0], pd.NA)
    for col in params.split(","):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df.sort_values("DATE").reset_index(drop=True)


def clean_missing_values(df: pd.DataFrame, value_cols: list) -> pd.DataFrame:
    """Missing values (NaN) ko time-series interpolation aur ffill/bfill se clean karta hai."""
    df_clean = df.copy()
    missing_before = df_clean[value_cols].isnull().sum().to_dict()

    for col in value_cols:
        if df_clean[col].isnull().any():
            df_clean[col] = (
                df_clean[col]
                .interpolate(method="linear")
                .ffill()
                .bfill()
            )

    missing_after = df_clean[value_cols].isnull().sum().to_dict()
    print(f"   Missing values before cleaning: {missing_before}")
    print(f"   Missing values after cleaning:  {missing_after}")
    return df_clean


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    param_cols = PARAMETERS.split(",")
    all_regions_data = []

    for region_name, coords in REGIONS.items():
        print(f"\nFetching data for {region_name} (Lat: {coords['lat']}, Lon: {coords['lon']})...")
        raw_df = fetch_nasa_power_monthly(
            lat=coords["lat"],
            lon=coords["lon"],
            start=START_YEAR,
            end=END_YEAR,
            params=PARAMETERS,
        )

        # Clean NaN values
        cleaned_df = clean_missing_values(raw_df, param_cols)
        cleaned_df["LOCATION"] = region_name
        cleaned_df["LAT"] = coords["lat"]
        cleaned_df["LON"] = coords["lon"]

        # Reorder columns
        cols_order = ["LOCATION", "LAT", "LON", "DATE", "YEAR", "MONTH"] + param_cols
        cleaned_df = cleaned_df[cols_order]

        # Format DATE as string for clean CSV/JSON export
        cleaned_df["DATE"] = cleaned_df["DATE"].dt.strftime("%Y-%m-%d")

        all_regions_data.append(cleaned_df)

    # Combine both regions
    final_df = pd.concat(all_regions_data, ignore_index=True)

    csv_path = os.path.join(OUTPUT_DIR, "nasa_contrasting_regions_clean.csv")
    json_path = os.path.join(OUTPUT_DIR, "nasa_contrasting_regions_clean.json")

    final_df.to_csv(csv_path, index=False)
    final_df.to_json(json_path, orient="records", indent=2)

    print("\n--- Pipeline Complete ---")
    print(f"Total Rows: {len(final_df)}")
    print(f"Saved CSV:  {csv_path}")
    print(f"Saved JSON: {json_path}")
    print("\nSample Preview:")
    print(final_df.groupby("LOCATION").head(2).to_string(index=False))


if __name__ == "__main__":
    main()