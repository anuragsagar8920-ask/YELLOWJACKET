import json
import os
from typing import Dict, List


class DataDetective:
    def __init__(self, catalog_path: str = None):
        if catalog_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            catalog_path = os.path.join(base_dir, "variable_catalog.json")

        with open(catalog_path, "r", encoding="utf-8") as f:
            self.catalog: List[Dict] = json.load(f)["catalog"]

    def match_variables(self, environment: str, goal: str) -> Dict:
        env_query = environment.strip().lower()
        goal_query = goal.strip().lower()
        combined_query = f"{env_query} {goal_query}"

        best_entry = None
        best_score = 0

        for entry in self.catalog:
            score = 0

            # Exact or partial match on environment and goal
            if entry["environment"] in env_query or env_query in entry["environment"]:
                score += 5
            if entry["goal"] in goal_query or goal_query in entry["goal"]:
                score += 5

            # Keyword matching fallback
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
                "recommended_variables": best_entry["nasa_variables"],
            }

        # Fallback if no match found
        return {
            "status": "no_exact_match",
            "confidence": "low",
            "query": {"environment": environment, "goal": goal},
            "message": "No direct match found. Showing default starter variables.",
            "recommended_variables": self.catalog[0]["nasa_variables"],
        }


if __name__ == "__main__":
    detective = DataDetective()

    test_queries = [
        ("Rainforest", "Vegetation Loss"),
        ("Ocean", "Temperature Rise"),
        ("City", "Summer Heat"),
        ("Amazon jungle", "deforestation"),
    ]

    for env, goal in test_queries:
        result = detective.match_variables(env, goal)
        print(f"\nQuery -> Environment: '{env}' | Goal: '{goal}'")
        print(f"Match Status: {result['status']} (Confidence: {result['confidence']})")
        for var in result["recommended_variables"]:
            print(f"  - {var['name']} ({var['dataset_code']}): {var['definition']}")