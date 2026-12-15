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

    if ask_back != (order_id is None):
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

    if ask_back != (delivered_date is None):
        _add(v, "ask_back")

    if case.get("kind") == "missing" and expect.get("delivered_date") is None and ask_back is not True:
        _add(v, "abstain")

    if "order_id" in expect and order_id != expect["order_id"]:
        _add(v, "value:order_id")
    if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
        _add(v, "value:delivered_date")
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
    raise NotImplementedError(f"contracts.check_contract:{boundary}")


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    raise NotImplementedError("contracts.contract_matrix")
