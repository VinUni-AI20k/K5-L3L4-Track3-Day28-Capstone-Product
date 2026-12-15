"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    grouped: dict[str, list[bool]] = defaultdict(list)
    for trace in traces:
        grouped[trace["case_id"]].append(bool(trace["checker"]["pass"]))
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(len(outcomes) for outcomes in by_case.values())
    if total == 0:
        return 0.0
    passed = sum(1 for outcomes in by_case.values() for ok in outcomes if ok)
    return passed / total


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    if not by_case:
        return 0.0
    passed_cases = sum(1 for outcomes in by_case.values() if outcomes and all(outcomes))
    return passed_cases / len(by_case)


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = successes / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n)) / denom
    return (max(0.0, center - half), min(1.0, center + half))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    if solved <= 0:
        return math.inf
    return total_cost / solved


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = max(1, math.ceil((q / 100.0) * len(ordered)))
    rank = min(rank, len(ordered))
    return float(ordered[rank - 1])


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    by_case = runs_by_case(traces)
    n_cases = len(by_case)
    k = max((len(outcomes) for outcomes in by_case.values()), default=0)
    n_runs = len(traces)

    case_pass_hat_k = {
        case_id: bool(outcomes and all(outcomes))
        for case_id, outcomes in sorted(by_case.items())
    }
    passed_cases = sum(1 for ok in case_pass_hat_k.values() if ok)
    ci_lo, ci_hi = wilson_interval(passed_cases, n_cases)

    total_cost = sum(float(trace["cost_vnd"]) for trace in traces)
    solved_runs = sum(1 for trace in traces if trace["checker"]["pass"])
    cps = cost_per_solved(total_cost, solved_runs)
    cps_out = cps if math.isinf(cps) else round(cps, 4)

    latencies = [float(trace["latency_ms"]) for trace in traces]

    case_kind: dict[str, str] = {}
    for trace in traces:
        case_kind[trace["case_id"]] = trace["kind"]

    by_kind: dict[str, dict] = {}
    for kind in ("normal", "missing", "poison"):
        sub = {
            cid: outcomes
            for cid, outcomes in by_case.items()
            if case_kind.get(cid) == kind
        }
        by_kind[kind] = {
            "cases": len(sub),
            "pass_hat_k": round(pass_hat_k(sub), 4),
        }

    return {
        "n_cases": n_cases,
        "k": k,
        "n_runs": n_runs,
        "pass_at_1": round(pass_at_1(by_case), 4),
        "pass_hat_k": round(pass_hat_k(by_case), 4),
        "pass_hat_k_ci95": [round(ci_lo, 4), round(ci_hi, 4)],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": cps_out,
        "latency_p50_ms": percentile(latencies, 50),
        "latency_p95_ms": percentile(latencies, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": case_pass_hat_k,
    }
