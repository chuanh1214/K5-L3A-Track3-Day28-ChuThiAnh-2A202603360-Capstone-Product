"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date

TRUSTED_SOURCE = "policy_db"


def _iso(day) -> str | None:
    try:
        return date.fromisoformat(day).isoformat() if isinstance(day, str) else None
    except ValueError:
        return None


def in_force(policy: dict, day: str) -> bool:
    """Có hiệu lực ở `day` khi thoả CẢ HAI mốc: valid_from ≤ day ≤ valid_to (valid_to None = chưa hết)."""
    vf, vt = policy.get("valid_from"), policy.get("valid_to")
    return isinstance(vf, str) and vf <= day and (vt is None or day <= vt)


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md).

    Chỉ tin nguồn policy_db; không phụ thuộc thứ tự danh sách. Không chắc → abstain.
    """
    iso = _iso(day)
    if not iso:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao" if not day else "ngày giao sai dạng"}
    live = [p for p in policies if p.get("source") == TRUSTED_SOURCE and in_force(p, iso)]
    if len(live) == 1:
        return {**live[0], "abstain": False}
    if not live:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    # Nhiều điều khoản chồng hiệu lực: lấy bản bắt đầu muộn nhất (bản thay thế), ghi rõ lý do.
    best = max(live, key=lambda p: p["valid_from"])
    return {**best, "abstain": False, "reason": f"{len(live)} điều khoản chồng hiệu lực, chọn bản mới nhất"}
