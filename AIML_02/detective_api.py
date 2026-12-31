import json
import os
from typing import Dict, List, Optional
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CATALOG_PATH = os.path.join(BASE_DIR, "variable_catalog.json")
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "synthetic_nasa_data.csv")

# Module-level catalog load (fast API calls ke liye)
with open(DEFAULT_CATALOG_PATH, "r", encoding="utf-8") as f:
    _VARIABLE_CATALOG: List[Dict] = json.load(f)["catalog"]


def get_recommended_variables(environment: str, goal: str) -> Dict:
    """
    Frontend Quiz answers (environment, goal) lekar exact NASA variables
    aur unki 1-line simple definitions return karta hai.
    """
    env_query = environment.strip().lower()
    goal_query = goal.strip().lower()
    combined_query = f"{env_query} {goal_query}"

    best_entry = None
    best_score = 0

    for entry in _VARIABLE_CATALOG:
        score = 0

        if entry["environment"] in env_query or env_query in entry["environment"]:
            score += 5
        if entry["goal"] in goal_query or goal_query in entry["goal"]:
            score += 5

        for kw in entry.get("keywords", []):
            if kw in combined_query:
                score += 2

        if score > best_score:
            best_score = score
            best_entry = entry

    if best_entry and best_score >= 2:
        confidence = "high" if best_score >= 7 else "medium"
        return {
            "status": "matched",
            "confidence": confidence,
            "query": {"environment": environment, "goal": goal},
            "matched_environment": best_entry["environment"],
            "matched_goal": best_entry["goal"],
            "variables": [
                {
                    "name": v["name"],
                    "dataset_code": v["dataset_code"],
                    "unit": v["unit"],
                    "definition": v["definition"],
                }
                for v in best_entry["nasa_variables"]
            ],
        }

    # Safe fallback agar direct match na mile
    return {
        "status": "no_exact_match",
        "confidence": "low",
        "query": {"environment": environment, "goal": goal},
        "message": "No exact match found. Showing default starter variables.",
        "variables": [
            {
                "name": v["name"],
                "dataset_code": v["dataset_code"],
                "unit": v["unit"],
                "definition": v["definition"],
            }
            for v in _VARIABLE_CATALOG[0]["nasa_variables"]
        ],
    }


def calculate_correlation(
    var1: str,
    var2: str,
    csv_path: Optional[str] = None,
    method: str = "pearson",
) -> Dict:
    """
    Do selected numeric variables ke beech correlation score (-1 to +1)
    calculate karta hai (default: pearson; option: spearman).
    """
    path = csv_path or DEFAULT_CSV_PATH
    df = pd.read_csv(path)

    # Column validation
    missing_cols = [c for c in (var1, var2) if c not in df.columns]
    if missing_cols:
        return {
            "status": "error",
            "message": f"Columns not found: {missing_cols}",
            "available_columns": df.select_dtypes(include="number").columns.tolist(),
        }

    if method not in ("pearson", "spearman"):
        return {
            "status": "error",
            "message": "Invalid method. Choose 'pearson' or 'spearman'.",
        }

    score = float(df[var1].corr(df[var2], method=method))
    score_rounded = round(score, 4)

    # Human-readable interpretation for Frontend UI
    abs_score = abs(score_rounded)
    if abs_score >= 0.7:
        strength = "strong"
    elif abs_score >= 0.4:
        strength = "moderate"
    else:
        strength = "weak"

    direction = "positive" if score_rounded > 0 else ("negative" if score_rounded < 0 else "none")

    return {
        "status": "success",
        "method": method,
        "variable_1": var1,
        "variable_2": var2,
        "correlation_score": score_rounded,  # Range: -1.0 to +1.0
        "strength": strength,
        "direction": direction,
        "summary": f"{strength.capitalize()} {direction} correlation ({score_rounded}) between {var1} and {var2}.",
    }


if __name__ == "__main__":
    print("=== Test 1: get_recommended_variables() ===")
    quiz_result = get_recommended_variables("Rainforest", "Vegetation Loss")
    print(json.dumps(quiz_result, indent=2))

    print("\n=== Test 2: calculate_correlation() ===")
    corr_result = calculate_correlation("ocean_temperature", "vegetation_index")
    print(json.dumps(corr_result, indent=2))