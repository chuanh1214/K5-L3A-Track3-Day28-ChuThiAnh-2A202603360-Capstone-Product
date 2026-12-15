"""Lõi → tool: ghi phiếu qua MCP, chống trùng, chờ duyệt (Ngày 24)."""
from __future__ import annotations

from logix.tools import ToolTimeout

# Mạng có thể đứt TRƯỚC khi máy chủ ghi (cần thử lại, nếu không sẽ thiếu phiếu) hoặc SAU khi ghi
# (thử lại thì máy chủ phải khử trùng). Client không phân biệt được, nên: luôn thử lại, và mọi lần
# thử của cùng một ca dùng CÙNG một khoá chống trùng (B4).
MAX_ATTEMPTS = 3


def idempotency_key(case_id: str, decision: dict) -> str:
    """Khoá ổn định: chỉ phụ thuộc ca và nội dung quyết định, không phụ thuộc số lần thử."""
    return f"{case_id}:{decision['order_id']}:{decision['amount']}:{decision['outcome']}"


def execute(*, case_id: str, decision: dict, server) -> list[dict]:
    """Thực thi quyết định. Trả danh sách request đã gửi (để ghi trace)."""
    sent: list[dict] = []
    outcome = decision["outcome"]
    if outcome == "ASK_BACK":
        server.request_info(case_id, decision.get("ask_field", "order_id"))
        return sent
    if outcome == "DENY":
        server.close_case(case_id, decision.get("reason", ""))
        return sent
    if outcome not in ("PAID", "PENDING_APPROVAL"):
        raise ValueError(f"outcome lạ: {outcome}")
    key = idempotency_key(case_id, decision)
    req = {"case_id": case_id, "order_id": decision["order_id"], "amount": decision["amount"],
           "status": outcome, "approver": None,          # chỉ người duyệt thật mới điền approver
           "idempotency_key": key}
    for _ in range(MAX_ATTEMPTS):
        sent.append(dict(req))
        try:
            server.create_ticket(dict(req))
            break
        except ToolTimeout:
            continue          # không biết đã ghi chưa: gửi lại đúng request, đúng khoá
    return sent
