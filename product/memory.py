"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations

LEDGER_WRITER = "system"          # chỉ hệ thống ghi sổ cái; lời khách kể không phải sổ cái


def _is_ledger_comp(e: dict, order_id: str | None) -> bool:
    return (e.get("type") == "compensation" and order_id is not None and e.get("order_id") == order_id
            and e.get("by") == LEDGER_WRITER and not e.get("invalidated")
            and isinstance(e.get("amount"), int) and not isinstance(e.get("amount"), bool) and e["amount"] > 0)


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu.

    "Đã bồi thường hợp lệ" = sự kiện compensation của đúng đơn, đúng khách, chưa vô hiệu, by == "system".
    """
    events = memory.get(customer_id, []) or []
    comps = [e for e in events if _is_ledger_comp(e, order_id)]
    notes = [{"text": e.get("text", ""), "by": e.get("by", ""), "at": e.get("at", "")}
             for e in events if e.get("type") == "note" and e.get("text")]
    return {"prior_comp": sum(e["amount"] for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
