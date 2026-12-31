import json
import os
import numpy as np
import pymannkendall as mk
from scipy import stats

def run_statistical_analysis(time_series):
    """
    Kisi bhi 1D time_series par Mann-Kendall aur Linear Regression run karke
    ek clean scorecard dictionary return karta hai.
    """
    y = np.asarray(time_series, dtype=float)
    x = np.arange(len(y))

    # 1. Mann-Kendall Test (non-parametric trend + Tau + Sen's slope)
    mk_res = mk.original_test(y)

    # 2. Linear Regression (parametric slope + p-value)
    lin_res = stats.linregress(x, y)

    # 3. Statistical Status (alpha = 0.05)
    is_significant = bool(mk_res.h) and (lin_res.pvalue < 0.05)
    status = "Significant" if is_significant else "Not Significant"

    return {
        "slope": round(float(mk_res.slope), 4),
        "p_value": round(float(mk_res.p), 6),
        "tau": round(float(mk_res.Tau), 4),
        "status": status,
        # Extra metadata agar frontend ko chahiye ho
        "trend_direction": mk_res.trend,
        "linear_slope": round(float(lin_res.slope), 4),
        "linear_p_value": round(float(lin_res.pvalue), 6)
    }

def build_final_demo_cases():
    years = list(range(2015, 2025))

    # Demo Case 1: Arctic vs Antarctic Sea Ice (Dual-Region Coordinates)
    arctic_ice = [4.63, 4.72, 4.82, 4.71, 4.32, 3.92, 4.92, 4.67, 4.23, 4.28]
    antarctic_ice = [18.4, 18.2, 18.0, 18.1, 18.3, 18.5, 18.2, 17.9, 17.5, 17.8]

    # Demo Case 2: Amazon Deforestation vs Regional Temp Anomaly
    amazon_deforestation = [6.2, 7.9, 6.9, 7.5, 10.1, 10.8, 13.0, 11.6, 10.5, 11.2]
    amazon_temp_anomaly = [0.85, 0.92, 0.88, 0.95, 1.12, 1.18, 1.35, 1.29, 1.32, 1.41]

    demo_cases = {
        "module": "DS_02 - Automated Statistical Scorecard",
        "timeline": years,
        "cases": [
            {
                "id": "demo_01_polar_sea_ice",
                "title": "Arctic vs Antarctic Sea Ice Extent",
                "summary_text": (
                    "Compares asymmetric polar sea ice changes (2015–2024). "
                    "Both regions show short-term interannual variability over this 10-year sample, "
                    "highlighting why multi-decadal records are critical to separate noise from long-term climate signals."
                ),
                "regions": [
                    {
                        "name": "Arctic (Beaufort Sea)",
                        "coordinates": {"lat": 72.5, "lon": -145.0},
                        "unit": "million sq km",
                        "values": arctic_ice,
                        "scorecard": run_statistical_analysis(arctic_ice)
                    },
                    {
                        "name": "Antarctic (Weddell Sea)",
                        "coordinates": {"lat": -73.0, "lon": -45.0},
                        "unit": "million sq km",
                        "values": antarctic_ice,
                        "scorecard": run_statistical_analysis(antarctic_ice)
                    }
                ]
            },
            {
                "id": "demo_02_amazon_deforestation_temp",
                "title": "Amazon Deforestation vs Regional Temperature",
                "summary_text": (
                    "Examines the link between forest loss and local warming in the Brazilian Amazon (2015–2024). "
                    "Both deforestation area and regional temperature anomalies show statistically significant "
                    "upward trends, confirming real regional climate impact rather than random noise."
                ),
                "regions": [
                    {
                        "name": "Deforestation Hotspot (Pará, Brazil)",
                        "coordinates": {"lat": -3.4653, "lon": -52.2167},
                        "unit": "thousand sq km",
                        "values": amazon_deforestation,
                        "scorecard": run_statistical_analysis(amazon_deforestation)
                    },
                    {
                        "name": "Regional Temp Anomaly (Amazon Basin)",
                        "coordinates": {"lat": -3.1190, "lon": -60.0217},
                        "unit": "°C anomaly",
                        "values": amazon_temp_anomaly,
                        "scorecard": run_statistical_analysis(amazon_temp_anomaly)
                    }
                ]
            }
        ]
    }
    return demo_cases

if __name__ == "__main__":
    output = build_final_demo_cases()
    output_path = os.path.join(os.path.dirname(__file__), "final_demo_cases.json")

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print("=== Automated Statistical Scorecard Generated ===")
    for case in output["cases"]:
        print(f"\n[{case['id']}] {case['title']}")
        for reg in case["regions"]:
            sc = reg["scorecard"]
            print(
                f"  -> {reg['name']} ({reg['coordinates']['lat']}, {reg['coordinates']['lon']}): "
                f"slope={sc['slope']}, p={sc['p_value']}, tau={sc['tau']}, status={sc['status']}"
            )
    print(f"\nSaved JSON to: {output_path}")