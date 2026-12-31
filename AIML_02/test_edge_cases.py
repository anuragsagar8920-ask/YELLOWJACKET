import pandas as pd
import numpy as np
from ml_engine import detect_anomalies, generate_forecast

def run_audit():
    print("--- Running Model Edge-Case Audit ---")

    # Test 1: Short Data (sirf 18 mahine ka data)
    short_df = pd.DataFrame({
        'ds': pd.date_range('2023-01-01', periods=18, freq='MS'),
        'y': np.linspace(20, 22, 18)
    })
    anom_short = detect_anomalies(short_df)
    fc_short = generate_forecast(short_df, years=5)
    print(f"[PASS] Short Data (18m): Forecast model = {fc_short['model_used'].iloc[0]}, Rows = {len(fc_short)}")

    # Test 2: Flat Data (bilkul constant value, zero variance)
    flat_df = pd.DataFrame({
        'ds': pd.date_range('2018-01-01', periods=48, freq='MS'),
        'y': [25.0] * 48
    })
    anom_flat = detect_anomalies(flat_df)
    fc_flat = generate_forecast(flat_df, years=5)
    print(f"[PASS] Flat Data (48m): Anomalies = {anom_flat['is_anomaly'].sum()}, Model = {fc_flat['model_used'].iloc[0]}")

    print("--- Audit Complete: Zero Crashes! ---")

if __name__ == "__main__":
    run_audit()