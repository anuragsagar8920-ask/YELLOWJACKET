import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from prophet import Prophet
import json


def load_nasa_data(file_path, date_col='date', value_col='ocean_temperature'):
    """
    Teammate 3 (Data Analyst 1) ke clean CSV ya JSON file ko load karke
    standard time-series DataFrame (ds, y) mein convert karta hai.
    """
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith('.json'):
        df = pd.read_json(file_path)
    else:
        raise ValueError("Unsupported file format! Sirf .csv ya .json use karein.")

    df[date_col] = pd.to_datetime(df[date_col])
    # Regional monthly average nikalna aur missing values fill karna
    ts_df = df.groupby(date_col)[value_col].mean().reset_index()
    ts_df = ts_df.rename(columns={date_col: 'ds', value_col: 'y'})
    ts_df = ts_df.sort_values('ds').reset_index(drop=True)
    ts_df['y'] = ts_df['y'].interpolate(method='linear')
    return ts_df


def detect_anomalies(df, contamination=0.05):
    """
    Isolation Forest use karke extreme events / anomalies ko flag karta hai.
    Output: -1 (Anomaly) ya 1 (Normal)
    """
    result_df = df.copy()
    iso_forest = IsolationForest(contamination=contamination, random_state=42)
    result_df['anomaly_flag'] = iso_forest.fit_predict(result_df[['y']])
    result_df['is_anomaly'] = result_df['anomaly_flag'] == -1
    return result_df


def generate_forecast(df, years=5):
    """
    Prophet model use karke agle 5 se 10 saal ka trend forecast
    (predicted value, lower_bound, upper_bound) generate karta hai.
    """
    model = Prophet(yearly_seasonality=True)
    model.fit(df[['ds', 'y']])

    periods = years * 12  # Monthly data ke liye
    future = model.make_future_dataframe(periods=periods, freq='MS')
    forecast = model.predict(future)

    # Sirf future forecast rows nikalna (historical dates ke baad)
    last_date = df['ds'].max()
    future_forecast = forecast[forecast['ds'] > last_date][
        ['ds', 'yhat', 'yhat_lower', 'yhat_upper']
    ].copy()

    future_forecast = future_forecast.rename(columns={
        'ds': 'date',
        'yhat': 'predicted_value',
        'yhat_lower': 'lower_bound',
        'yhat_upper': 'upper_bound'
    })
    return future_forecast


def run_ml_pipeline(file_path, variable='ocean_temperature', forecast_years=5, contamination=0.05):
    """
    Main Wrapper Function: Backend API ise directly call karega.
    Returns: JSON-ready dictionary (historical + anomalies + forecast).
    """
    ts_df = load_nasa_data(file_path, date_col='date', value_col=variable)
    anomaly_df = detect_anomalies(ts_df, contamination=contamination)
    forecast_df = generate_forecast(ts_df, years=forecast_years)

    # Dates ko string format (YYYY-MM-DD) mein convert karna JSON compatibility ke liye
    anomaly_df['ds'] = anomaly_df['ds'].dt.strftime('%Y-%m-%d')
    forecast_df['date'] = forecast_df['date'].dt.strftime('%Y-%m-%d')

    response = {
        "variable": variable,
        "forecast_years": forecast_years,
        "total_anomalies_detected": int(anomaly_df['is_anomaly'].sum()),
        "historical_data": [
            {
                "date": row['ds'],
                "value": round(float(row['y']), 4),
                "anomaly_flag": int(row['anomaly_flag']),
                "is_anomaly": bool(row['is_anomaly'])
            }
            for _, row in anomaly_df.iterrows()
        ],
        "forecast_data": [
            {
                "date": row['date'],
                "predicted_value": round(float(row['predicted_value']), 4),
                "lower_bound": round(float(row['lower_bound']), 4),
                "upper_bound": round(float(row['upper_bound']), 4)
            }
            for _, row in forecast_df.iterrows()
        ]
    }
    return response


# Local testing ke liye
if __name__ == "__main__":
    sample_file = "synthetic_nasa_data.csv"
    print(f"Running ML Engine on {sample_file}...")
    output = run_ml_pipeline(sample_file, variable='ocean_temperature', forecast_years=5)
    
    # Test output ko JSON mein save karein
    with open("ml_engine_test_output.json", "w") as f:
        json.dump(output, f, indent=2)
    
    print("Done! Anomalies detected:", output["total_anomalies_detected"])
    print("Forecast points generated:", len(output["forecast_data"]))
    print("Output saved to 'ml_engine_test_output.json'")