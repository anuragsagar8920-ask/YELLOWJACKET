import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from prophet import Prophet
import json
import warnings

warnings.filterwarnings("ignore")


def load_nasa_data(file_path, date_col='date', value_col='ocean_temperature'):
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith('.json'):
        df = pd.read_json(file_path)
    else:
        raise ValueError("Unsupported file format! Sirf .csv ya .json use karein.")

    df[date_col] = pd.to_datetime(df[date_col])
    ts_df = df.groupby(date_col)[value_col].mean().reset_index()
    ts_df = ts_df.rename(columns={date_col: 'ds', value_col: 'y'})
    ts_df = ts_df.sort_values('ds').reset_index(drop=True)
    ts_df['y'] = ts_df['y'].interpolate(method='linear').bfill().ffill()
    return ts_df


def detect_anomalies(df, contamination=0.05):
    result_df = df.copy()

    if len(result_df) < 12 or result_df['y'].std() == 0 or result_df['y'].isna().all():
        result_df['anomaly_flag'] = 1
        result_df['is_anomaly'] = False
        return result_df

    try:
        iso_forest = IsolationForest(contamination=contamination, random_state=42)
        result_df['anomaly_flag'] = iso_forest.fit_predict(result_df[['y']])
        result_df['is_anomaly'] = result_df['anomaly_flag'] == -1
    except Exception as e:
        print(f"[Warning] IsolationForest fallback triggered: {e}")
        result_df['anomaly_flag'] = 1
        result_df['is_anomaly'] = False

    return result_df


def generate_forecast(df, years=5):
    periods = years * 12
    last_date = df['ds'].max()
    future_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=periods, freq='MS')

    if len(df) < 24 or df['y'].std() == 0:
        last_val = float(df['y'].iloc[-1]) if len(df) > 0 else 0.0
        margin = abs(last_val * 0.05) if last_val != 0 else 0.5
        return pd.DataFrame({
            'date': future_dates,
            'predicted_value': [last_val] * periods,
            'lower_bound': [last_val - margin] * periods,
            'upper_bound': [last_val + margin] * periods,
            'model_used': ['fallback_flat'] * periods
        })

    try:
        model = Prophet(yearly_seasonality=True)
        model.fit(df[['ds', 'y']])
        future = model.make_future_dataframe(periods=periods, freq='MS')
        forecast = model.predict(future)

        future_forecast = forecast[forecast['ds'] > last_date][
            ['ds', 'yhat', 'yhat_lower', 'yhat_upper']
        ].copy()
        future_forecast = future_forecast.rename(columns={
            'ds': 'date',
            'yhat': 'predicted_value',
            'yhat_lower': 'lower_bound',
            'yhat_upper': 'upper_bound'
        })
        future_forecast['model_used'] = 'prophet'
        return future_forecast

    except Exception as e:
        print(f"[Warning] Prophet fallback triggered: {e}")
        mean_val = float(df['y'].mean())
        std_val = float(df['y'].std()) if df['y'].std() > 0 else 0.5
        return pd.DataFrame({
            'date': future_dates,
            'predicted_value': [mean_val] * periods,
            'lower_bound': [mean_val - std_val] * periods,
            'upper_bound': [mean_val + std_val] * periods,
            'model_used': ['fallback_mean'] * periods
        })


def run_ml_pipeline(file_path, variable='ocean_temperature', forecast_years=5, contamination=0.05):
    ts_df = load_nasa_data(file_path, date_col='date', value_col=variable)
    anomaly_df = detect_anomalies(ts_df, contamination=contamination)
    forecast_df = generate_forecast(ts_df, years=forecast_years)

    anomaly_df['ds'] = anomaly_df['ds'].dt.strftime('%Y-%m-%d')
    forecast_df['date'] = forecast_df['date'].dt.strftime('%Y-%m-%d')

    return {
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
                "upper_bound": round(float(row['upper_bound']), 4),
                "model_used": row['model_used']
            }
            for _, row in forecast_df.iterrows()
        ]
    }


if __name__ == "__main__":
    sample_file = "synthetic_nasa_data.csv"
    print(f"Running ML Engine on {sample_file}...")
    output = run_ml_pipeline(sample_file, variable='ocean_temperature', forecast_years=5)

    with open("ml_engine_test_output.json", "w") as f:
        json.dump(output, f, indent=2)

    print("Done! Anomalies detected:", output["total_anomalies_detected"])
    print("Forecast points generated:", len(output["forecast_data"]))
    print("Output saved to 'ml_engine_test_output.json'")