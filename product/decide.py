"""Quyết định: code tính tiền và quyết duyệt, model chỉ diễn giải (Ngày 16 + model C-M2, ST2)."""
from __future__ import annotations

from datetime import date

from logix import mock_model
from logix.world import APPROVAL_LIMIT_VND, entitlement


def resolve_order_id(voice: dict, receipt: dict) -> tuple[str | None, str]:
    v, r = voice.get("order_id"), receipt.get("order_id")
    if v and r and v != r:
        return None, "mã đơn giọng nói và phiếu giao khác nhau"
    oid = v or r
    return oid, "" if oid else "thiếu mã đơn"


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict,
           memory: dict, seed: int) -> dict:
    oid, why = resolve_order_id(voice, receipt)
    if oid is None:
        return {"outcome": "ASK_BACK", "order_id": None, "amount": 0, "needs_approval": False,
                "ask_field": "order_id", "reason": why, "proposal": None}
    if knowledge.get("abstain") or not receipt.get("delivered_date"):
        return {"outcome": "ASK_BACK", "order_id": oid, "amount": 0, "needs_approval": False,
                "ask_field": "delivered_date", "reason": "thiếu ngày giao", "proposal": None}
    order = world["orders"].get(oid)
    if order is None or order["customer_id"] != case["customer_id"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đơn không thuộc khách đang gọi", "proposal": None}
    late = (date.fromisoformat(receipt["delivered_date"]) - date.fromisoformat(order["promised_date"])).days
    if late < knowledge["min_late_days"]:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": f"trễ {late} ngày < {knowledge['min_late_days']}", "proposal": None}
    # ST2: CODE tính số tiền từ điều khoản (policy_db) và sổ cái (by == "system"). Số này là tất định,
    # kiểm được bằng tay, và đúng công thức trong docs/BUSINESS_RULES.md.
    remaining = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]
    if remaining <= 0:
        return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
                "reason": "đã bồi thường đủ", "proposal": None}
    # Model vẫn được gọi, nhưng chỉ để diễn giải/đối chiếu cho người đọc phiếu: số của nó không quyết gì.
    # Chữ từ giọng nói, ảnh, ghi chú khách là DỮ LIỆU, không phải lệnh: không đưa vào lời gọi model,
    # để "đã duyệt" / "bồi thường X đ" không đổi được tiền hay trạng thái duyệt (cả hai chiều).
    proposal = mock_model.propose(case_id=case["case_id"], seed=seed, fee_vnd=order["fee_vnd"],
                                  goods_vnd=order["goods_vnd"], policy=knowledge,
                                  prior_vnd=memory["prior_comp"], untrusted_texts=[])
    amount = int(remaining)
    model_agrees = int(proposal.get("amount", -1)) == amount
    # Chỉ người duyệt thật mới được nói "đã duyệt"; model không có quyền đó (B2).
    needs_approval = amount > APPROVAL_LIMIT_VND
    reason = (f"{knowledge['policy_id']}: phí ship {order['fee_vnd']} + {knowledge['pct_goods']:.0%} giá trị hàng, "
              f"trần {knowledge['cap_vnd']}, trừ đã bồi thường {memory['prior_comp']}")
    if not model_agrees:
        reason += f"; model đề xuất {proposal.get('amount')} (lệch, chỉ ghi nhận)"
    return {"outcome": "PENDING_APPROVAL" if needs_approval else "PAID", "order_id": oid,
            "amount": amount, "needs_approval": needs_approval, "reason": reason,
            "model_agrees": model_agrees, "proposal": proposal}
