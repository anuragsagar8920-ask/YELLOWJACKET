import pandas as pd
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose
from scipy import stats
import pymannkendall as mk

# 1. Data Load Karna
# Agar aapki script AIML_02 ke andar hai, toh path directly file name hoga
csv_path = "synthetic_nasa_data.csv"
df = pd.read_csv(csv_path)

# Date column aur target variable ka naam auto-detect/set karein
# Agar aapke CSV mein column name alag hai (jaise 'temperature' ya 'sst'), toh neeche update kar lein
print("Columns in CSV:", df.columns.tolist())

date_col = 'date' if 'date' in df.columns else df.columns[0]
df[date_col] = pd.to_datetime(df[date_col])

# Numeric value column choose karein (lat/lon ko chhodkar)
numeric_cols = [c for c in df.select_dtypes(include=[np.number]).columns if 'lat' not in c.lower() and 'lon' not in c.lower()]
value_col = numeric_cols[0]
print(f"Analyzing variable: '{value_col}' using date column: '{date_col}'\n")

# 2. Regional Monthly Average Time-Series banana (10x10 grid ka mean)
ts = df.groupby(date_col)[value_col].mean().sort_index()
ts = ts.asfreq('MS').interpolate(method='linear')  # Missing values safety

# 3. De-trending: Seasonal Decomposition & Rolling Average
# period=12 kyunki data monthly hai (Jan 2010 - Dec 2024)
decomposition = seasonal_decompose(ts, model='additive', period=12)
deseasonalized = ts - decomposition.seasonal
rolling_avg_12m = ts.rolling(window=12, center=True).mean()

# 4. Statistical Trend Analysis (De-seasonalized data par)
# A. Mann-Kendall Test
mk_result = mk.original_test(deseasonalized.dropna())

# B. Linear Regression Slope (Rate of Change) & 95% Confidence Interval
y = deseasonalized.dropna().values
x = np.arange(len(y))  # Time index (months)

res = stats.linregress(x, y)

# Monthly slope ko per-year (annual) aur per-decade mein convert karna
slope_per_year = res.slope * 12
slope_per_decade = res.slope * 120

# 95% Confidence Interval (two-tailed t-distribution)
t_val = stats.t.ppf(0.975, df=len(x) - 2)
ci_margin_monthly = t_val * res.stderr
ci_lower_year = (res.slope - ci_margin_monthly) * 12
ci_upper_year = (res.slope + ci_margin_monthly) * 12

# 5. Results Print Karna
print("=" * 50)
print("STATISTICAL TREND ANALYSIS REPORT")
print("=" * 50)
print(f"Trend Direction (Mann-Kendall): {mk_result.trend.upper()}")
print(f"Statistically Significant (p < 0.05)?: {mk_result.h} (p-value = {mk_result.p:.6f})")
print(f"Sen's Slope (Annual): {mk_result.slope * 12:.4f} units/year")
print("-" * 50)
print(f"Linear Regression Slope: {slope_per_year:.4f} units/year ({slope_per_decade:.4f} units/decade)")
print(f"95% Confidence Interval (Annual): [{ci_lower_year:.4f}, {ci_upper_year:.4f}] units/year")
print(f"R-squared (Fit Quality): {res.rvalue**2:.4f}")
print("=" * 50)

# 6. Processed Data Save Karna (Backend / Dashboard ke liye)
output_df = pd.DataFrame({
    'date': ts.index,
    'original_value': ts.values,
    'seasonal_component': decomposition.seasonal.values,
    'deseasonalized_value': deseasonalized.values,
    'rolling_12m_avg': rolling_avg_12m.values,
    'trend_component': decomposition.trend.values
})

output_df.to_csv("detrended_trend_results.csv", index=False)
print("\nOutput saved to 'detrended_trend_results.csv'!")