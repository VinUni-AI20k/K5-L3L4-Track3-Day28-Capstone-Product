"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

import math
from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    both_pass = 0
    both_fail = 0
    fixed = 0
    broken = 0
    for case_id in set(before) & set(after):
        b_ok = bool(before[case_id])
        a_ok = bool(after[case_id])
        if b_ok and a_ok:
            both_pass += 1
        elif not b_ok and not a_ok:
            both_fail += 1
        elif not b_ok and a_ok:
            fixed += 1
        else:
            broken += 1
    return {
        "both_pass": both_pass,
        "both_fail": both_fail,
        "fixed": fixed,
        "broken": broken,
    }


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    k = min(fixed, broken)
    tail = sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    b = sha_before.strip()
    a = sha_after.strip()
    f = frozen_sha.strip()
    return bool(f) and b == a == f


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    b_cases = before["case_pass_hat_k"]
    a_cases = after["case_pass_hat_k"]
    paired = paired_table(b_cases, a_cases)
    mcnemar_p = round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6)
    delta_pass_hat_k = round(after["pass_hat_k"] - before["pass_hat_k"], 4)

    b_cost = before["cost_per_solved_vnd"]
    a_cost = after["cost_per_solved_vnd"]
    if math.isinf(b_cost) or math.isinf(a_cost):
        delta_cost = a_cost - b_cost
    else:
        delta_cost = round(a_cost - b_cost, 4)

    regressed_cases = sorted(
        case_id
        for case_id in set(b_cases) & set(a_cases)
        if bool(b_cases[case_id]) and not bool(a_cases[case_id])
    )
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": mcnemar_p,
        "delta_pass_hat_k": delta_pass_hat_k,
        "delta_cost_per_solved_vnd": delta_cost,
        "regressed_cases": regressed_cases,
    }
