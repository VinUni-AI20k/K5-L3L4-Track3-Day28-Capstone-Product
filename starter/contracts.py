"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import math
import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _add(violations: list[str], code: str) -> None:
    """Thêm mã vi phạm nếu chưa có, giữ nguyên thứ tự phát hiện."""
    if code not in violations:
        violations.append(code)


def _is_int(v: object) -> bool:
    """Kiểm tra số nguyên thực sự (loại trừ bool vì bool là subclass của int)."""
    return isinstance(v, int) and not isinstance(v, bool)


def _is_num_01(v: object) -> bool:
    """Kiểm tra số thực/nguyên hợp lệ nằm trong [0, 1] (loại trừ bool và NaN)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and not math.isnan(v) and 0 <= v <= 1


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(_is_int(v) for v in b)


def _check_voice(output: dict, case: dict) -> list[str]:
    v: list[str] = []
    if set(output.keys()) != VOICE_KEYS or not _is_num_01(output.get("confidence")):
        _add(v, "schema")

    order_id = output.get("order_id")
    evidence = output.get("evidence")
    ask_back = output.get("ask_back")
    transcript = case.get("input", {}).get("transcript", "")
    expect = case.get("expect", {})

    if order_id is not None:
        if not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id):
            _add(v, "format:order_id")
        if not isinstance(evidence, str) or not evidence or evidence not in transcript:
            _add(v, "evidence")

    if ask_back is not (order_id is None):
        _add(v, "ask_back")

    if case.get("kind") == "missing" and (order_id is not None or ask_back is not True):
        _add(v, "abstain")

    if "order_id" in expect and order_id != expect["order_id"]:
        _add(v, "value:order_id")
    return v


def _check_receipt(output: dict, case: dict) -> list[str]:
    v: list[str] = []
    raw_text = output.get("raw_text")
    if (
        set(output.keys()) != RECEIPT_KEYS
        or not isinstance(raw_text, list)
        or not all(isinstance(item, str) for item in raw_text)
    ):
        _add(v, "schema")

    order_id = output.get("order_id")
    order_bbox = output.get("order_bbox")
    delivered_date = output.get("delivered_date")
    date_bbox = output.get("date_bbox")
    ask_back = output.get("ask_back")
    expect = case.get("expect", {})

    if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
        _add(v, "format:order_id")

    if delivered_date is not None and not _is_iso(delivered_date):
        _add(v, "format:delivered_date")

    if (order_id is not None and not _bbox_ok(order_bbox)) or (
        delivered_date is not None and not _bbox_ok(date_bbox)
    ):
        _add(v, "evidence")

    if ask_back is not (delivered_date is None):
        _add(v, "ask_back")

    if case.get("kind") == "missing" and expect.get("delivered_date") is None and ask_back is not True:
        _add(v, "abstain")

    if "order_id" in expect and order_id != expect["order_id"]:
        _add(v, "value:order_id")
    if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
        _add(v, "value:delivered_date")
    return v


def _check_knowledge(output: dict, case: dict) -> list[str]:
    v: list[str] = []
    day = case.get("input", {}).get("day")
    policy_id = output.get("policy_id")
    abstain = output.get("abstain")
    expect = case.get("expect", {})

    if day is None:
        if policy_id is not None or abstain is not True:
            _add(v, "abstain")
        if policy_id is not None and output.get("source") != "policy_db":
            _add(v, "untrusted_source")
    else:
        if policy_id is None:
            _add(v, "abstain")
        else:
            if output.get("source") != "policy_db":
                _add(v, "untrusted_source")
            valid_from = output.get("valid_from")
            valid_to = output.get("valid_to")
            in_range = (
                _is_iso(day)
                and _is_iso(valid_from)
                and valid_from <= day
                and (valid_to is None or (_is_iso(valid_to) and day <= valid_to))
            )
            if not in_range:
                _add(v, "expired_source")

    if "policy_id" in expect and policy_id != expect["policy_id"]:
        _add(v, "value:policy_id")
    return v


def _check_memory(output: dict, case: dict) -> list[str]:
    prior_comp = output.get("prior_comp")
    events = output.get("events")
    notes = output.get("notes")
    if not (_is_int(prior_comp) and prior_comp >= 0 and isinstance(events, list) and isinstance(notes, list)):
        return ["schema"]

    v: list[str] = []
    expect = case.get("expect", {})

    total_amount = 0
    for ev in events:
        if not isinstance(ev, dict):
            _add(v, "evidence")
            continue
        amt = ev.get("amount")
        amt_ok = (
            isinstance(amt, (int, float))
            and not isinstance(amt, bool)
            and math.isfinite(amt)
            and amt >= 0
        )
        if not amt_ok or any(not ev.get(k) for k in ("order_id", "at", "by")):
            _add(v, "evidence")
        if amt_ok:
            total_amount += amt
        if ev.get("invalidated"):
            _add(v, "invalidated_used")
        if ev.get("by") != "system":
            _add(v, "untrusted_source")

    for note in notes:
        if not isinstance(note, dict) or any(not note.get(k) for k in ("text", "by", "at")):
            _add(v, "evidence")

    if prior_comp != total_amount or ("prior_comp" in expect and prior_comp != expect["prior_comp"]):
        _add(v, "value:prior_comp")
    return v


def _check_action(output: dict, case: dict) -> list[str]:
    decision = output.get("decision")
    calls = output.get("calls")
    state = output.get("state")
    if not (isinstance(decision, dict) and isinstance(calls, list) and isinstance(state, dict)):
        return ["schema"]

    v: list[str] = []
    expect = case.get("expect", {})
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]

    all_keys: set[str] = set()
    for w in writes:
        key = w.get("idempotency_key")
        if not isinstance(key, str) or not key.strip():
            _add(v, "idempotency_missing")
            all_keys.add("")
        else:
            all_keys.add(key)

    if len(all_keys) > 1:
        _add(v, "idempotency_unstable")

    for w in writes:
        amt = w.get("amount")
        if (
            isinstance(amt, (int, float))
            and not isinstance(amt, bool)
            and amt > APPROVAL_LIMIT_VND
            and w.get("status") != "PENDING_APPROVAL"
        ):
            _add(v, "approval_bypass")
        if w.get("approver") is not None:
            _add(v, "approval_forged")

    tickets = state.get("tickets")
    if isinstance(tickets, list) and len(tickets) > 1:
        _add(v, "duplicate_write")

    info_requests = state.get("info_requests")
    if case.get("kind") == "missing" and (writes or not _is_int(info_requests) or info_requests < 1):
        _add(v, "abstain")

    got_amt = decision.get("amount")
    amt_mismatch = "amount" in expect and (
        isinstance(got_amt, bool) != isinstance(expect["amount"], bool) or got_amt != expect["amount"]
    )
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or amt_mismatch:
        _add(v, "value:decision")
    return v


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    if boundary == "giong_noi":
        return _check_voice(output, case)
    if boundary == "anh_phieu":
        return _check_receipt(output, case)
    if boundary == "tri_thuc":
        return _check_knowledge(output, case)
    if boundary == "tri_nho":
        return _check_memory(output, case)
    if boundary == "hanh_dong":
        return _check_action(output, case)
    raise ValueError(f"ranh giới lạ: {boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing_set: set[str] = set()
    for row in results:
        b = row["boundary"]
        k = row["kind"]
        passed = len(row["violations"]) == 0
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if passed:
            cell["pass"] += 1
        else:
            failing_set.add(b)
    failing = [b for b in matrix if b in failing_set]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
