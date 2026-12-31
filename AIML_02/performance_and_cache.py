import json
import os
import time
from typing import Dict, List

from detective_api import get_recommended_variables, calculate_correlation

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(BASE_DIR, "demo_cache.json")
BENCHMARK_PATH = os.path.join(BASE_DIR, "performance_report.json")

# Common demo case studies for judges (pre-computed for zero loading time)
DEMO_CASES: List[Dict] = [
    {
        "case_id": "rainforest_veg_loss",
        "title": "Amazon Rainforest Vegetation Loss",
        "environment": "Rainforest",
        "goal": "Vegetation Loss",
        "var1": "ocean_temperature",
        "var2": "vegetation_index",
        "method": "pearson",
    },
    {
        "case_id": "ocean_warming",
        "title": "Ocean Warming & Coastal Health",
        "environment": "Ocean",
        "goal": "Temperature Rise",
        "var1": "ocean_temperature",
        "var2": "vegetation_index",
        "method": "spearman",
    },
    {
        "case_id": "urban_heat_island",
        "title": "Urban Heat Island Effect",
        "environment": "Urban",
        "goal": "Heat Island",
        "var1": "ocean_temperature",
        "var2": "vegetation_index",
        "method": "pearson",
    },
    {
        "case_id": "farmland_drought",
        "title": "Agricultural Drought Monitoring",
        "environment": "Farmland",
        "goal": "Drought",
        "var1": "ocean_temperature",
        "var2": "vegetation_index",
        "method": "pearson",
    },
    {
        "case_id": "glacier_ice_melt",
        "title": "Glacier & Polar Ice Melt",
        "environment": "Glacier",
        "goal": "Ice Melt",
        "var1": "ocean_temperature",
        "var2": "vegetation_index",
        "method": "spearman",
    },
]


def benchmark_endpoints(iterations: int = 20) -> Dict:
    """Benchmarks recommendation and correlation engines against the <1s (1000ms) SLA."""
    # 1. Benchmark /recommend-variables logic
    rec_times = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        _ = get_recommended_variables("Rainforest", "Vegetation Loss")
        rec_times.append((time.perf_counter() - t0) * 1000)

    # 2. Benchmark correlation engine
    corr_times = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        _ = calculate_correlation("ocean_temperature", "vegetation_index", method="pearson")
        corr_times.append((time.perf_counter() - t0) * 1000)

    avg_rec_ms = round(sum(rec_times) / len(rec_times), 3)
    max_rec_ms = round(max(rec_times), 3)

    avg_corr_ms = round(sum(corr_times) / len(corr_times), 3)
    max_corr_ms = round(max(corr_times), 3)

    return {
        "sla_target_ms": 1000.0,
        "iterations": iterations,
        "recommend_variables": {
            "avg_ms": avg_rec_ms,
            "max_ms": max_rec_ms,
            "under_1_second": max_rec_ms < 1000.0,
        },
        "correlation_engine": {
            "avg_ms": avg_corr_ms,
            "max_ms": max_corr_ms,
            "under_1_second": max_corr_ms < 1000.0,
        },
    }


def build_demo_cache() -> Dict:
    """Pre-computes ML outputs for all demo case studies for instant UI loading."""
    cache = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_cases": len(DEMO_CASES),
        "cases": {},
    }

    for case in DEMO_CASES:
        rec_output = get_recommended_variables(case["environment"], case["goal"])
        corr_output = calculate_correlation(
            case["var1"], case["var2"], method=case["method"]
        )

        cache["cases"][case["case_id"]] = {
            "title": case["title"],
            "input": {
                "environment": case["environment"],
                "goal": case["goal"],
                "variables_compared": [case["var1"], case["var2"]],
            },
            "recommendations": rec_output,
            "correlation": corr_output,
        }

    return cache


if __name__ == "__main__":
    print("=== 1. Running Latency Benchmarks (Target: < 1000 ms) ===")
    report = benchmark_endpoints(iterations=20)
    with open(BENCHMARK_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(
        f"/recommend-variables -> Avg: {report['recommend_variables']['avg_ms']} ms | "
        f"Max: {report['recommend_variables']['max_ms']} ms | "
        f"Under 1s: {report['recommend_variables']['under_1_second']}"
    )
    print(
        f"correlation_engine   -> Avg: {report['correlation_engine']['avg_ms']} ms | "
        f"Max: {report['correlation_engine']['max_ms']} ms | "
        f"Under 1s: {report['correlation_engine']['under_1_second']}"
    )

    print("\n=== 2. Generating Pre-Computed Demo Cache ===")
    demo_cache = build_demo_cache()
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(demo_cache, f, indent=2, ensure_ascii=False)

    cache_size_kb = round(os.path.getsize(CACHE_PATH) / 1024, 2)
    print(f"Cached {demo_cache['total_cases']} demo case studies into: {CACHE_PATH}")
    print(f"Cache file size: {cache_size_kb} KB")
    print(f"Benchmark report saved to: {BENCHMARK_PATH}")