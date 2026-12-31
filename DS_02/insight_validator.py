import json
import os
import numpy as np
from scipy import stats

def generate_plain_english_insight(region_name, unit, scorecard, variable_label="trend"):
    """
    Raw statistical metrics ko clean, dashboard-ready Plain-English summary me convert karta hai.
    """
    slope = scorecard["slope"]
    p_val = scorecard["p_value"]
    status = scorecard["status"]
    direction = "warming/upward" if slope > 0 else "cooling/downward" if slope < 0 else "flat"
    sign = "+" if slope > 0 else ""

    if status == "Significant":
        return (
            f"{region_name} shows a statistically significant {direction} {variable_label} "
            f"of {sign}{slope:.4f} {unit}/year (p = {p_val:.4f}, non-random signal)."
        )
    else:
        return (
            f"{region_name} shows no statistically significant {variable_label} over this period "
            f"(estimated change: {sign}{slope:.4f} {unit}/year, p = {p_val:.4f}; likely interannual noise)."
        )

def verify_detrending(raw_values):
    """
    Raw vs. De-trended values ki mathematical accuracy verify karta hai:
    1. y_detrended = y_raw - (m*x + c)
    2. Check residual mean ≈ 0
    3. Check residual slope ≈ 0
    4. Check reconstruction error max(|y_raw - (y_trend + y_detrended)|) ≈ 0
    """
    y_raw = np.asarray(raw_values, dtype=float)
    x = np.arange(len(y_raw), dtype=float)

    # Linear fit on raw data
    reg = stats.linregress(x, y_raw)
    y_trend = reg.slope * x + reg.intercept
    y_detrended = y_raw - y_trend

    # Verification checks
    residual_mean = float(np.mean(y_detrended))
    residual_slope = float(stats.linregress(x, y_detrended).slope)
    max_reconstruction_error = float(np.max(np.abs(y_raw - (y_trend + y_detrended))))

    is_accurate = (
        abs(residual_mean) < 1e-9
        and abs(residual_slope) < 1e-9
        and max_reconstruction_error < 1e-9
    )

    return {
        "detrended_values": [round(float(v), 4) for v in y_detrended],
        "residual_mean": round(residual_mean, 12),
        "residual_slope": round(residual_slope, 12),
        "max_reconstruction_error": round(max_reconstruction_error, 12),
        "mathematically_verified": bool(is_accurate)
    }

def process_insights_and_validation():
    base_dir = os.path.dirname(__file__)
    input_path = os.path.join(base_dir, "final_demo_cases.json")
    output_path = os.path.join(base_dir, "validated_insights.json")

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    results = {
        "module": "DS_02 - Scientific Validation & Plain-English Insights",
        "timeline": data["timeline"],
        "cases": []
    }

    for case in data["cases"]:
        case_entry = {
            "id": case["id"],
            "title": case["title"],
            "regions": []
        }

        for reg in case["regions"]:
            insight_text = generate_plain_english_insight(
                region_name=reg["name"],
                unit=reg["unit"],
                scorecard=reg["scorecard"]
            )
            detrend_check = verify_detrending(reg["values"])

            case_entry["regions"].append({
                "name": reg["name"],
                "coordinates": reg["coordinates"],
                "plain_english_summary": insight_text,
                "scorecard": reg["scorecard"],
                "detrend_verification": detrend_check
            })

        results["cases"].append(case_entry)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    return results, output_path

if __name__ == "__main__":
    results, out_path = process_insights_and_validation()

    print("=== Scientific Validation & Plain-English Insights ===")
    for case in results["cases"]:
        print(f"\n[{case['id']}] {case['title']}")
        for reg in case["regions"]:
            dv = reg["detrend_verification"]
            print(f"  -> {reg['name']}")
            print(f"     Insight : {reg['plain_english_summary']}")
            print(
                f"     De-trend: verified={dv['mathematically_verified']} "
                f"(mean={dv['residual_mean']}, slope={dv['residual_slope']}, max_err={dv['max_reconstruction_error']})"
            )

    print(f"\nSaved validated insights JSON to: {out_path}")