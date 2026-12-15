"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md)."""
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    try:
        target = date.fromisoformat(day)
    except (TypeError, ValueError):
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không hợp lệ"}
    for p in policies:
        if p.get("source") != "policy_db":
            continue
        valid_from = date.fromisoformat(p["valid_from"])
        valid_to = date.fromisoformat(p["valid_to"]) if p.get("valid_to") else None
        if valid_from <= target and (valid_to is None or target <= valid_to):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
