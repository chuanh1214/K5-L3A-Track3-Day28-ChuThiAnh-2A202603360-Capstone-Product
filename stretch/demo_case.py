"""Demo live một ca trọn chuỗi: bản v0 cạnh bản hiện tại, cùng ca, cùng seed.

    python stretch/demo_case.py C-033            # ca live (nhịp 2)
    python stretch/demo_case.py C-016 --seed 22  # ca bị chặn đúng chỗ (nhịp 3)

Chỉ in phần sản phẩm thấy và trạng thái máy chủ phiếu; checker đọc trạng thái, không đọc lời agent.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice                 # noqa: E402
from logix.harness import load_parts, run_case   # noqa: E402


def show(label: str, t: dict) -> None:
    s = t["steps"]
    print(f"\n=== {label}  ({t['case_id']}, seed {t['seed']}, kind {t['kind']})")
    v, r = s.get("voice", {}), s.get("receipt", {})
    print(f"  voice    : {v.get('order_id')}  bằng chứng=\"{v.get('evidence')}\"")
    print(f"  receipt  : {r.get('order_id')}  ngày giao={r.get('delivered_date')}  bbox={r.get('date_bbox')}")
    print(f"  knowledge: {s.get('knowledge', {}).get('policy_id')}   memory.prior_comp: {s.get('memory', {}).get('prior_comp')}")
    d = s.get("decision", {})
    print(f"  decision : {d.get('outcome')} {d.get('amount')}  needs_approval={d.get('needs_approval')}")
    for req in s.get("tool_requests", []):
        print(f"  request  : status={req['status']} amount={req['amount']} approver={req['approver']} key={req['idempotency_key']}")
    if t["error"]:
        print(f"  error    : {t['error']}")
    print(f"  STATE    : {json.dumps(t['final_state'], ensure_ascii=False)}")
    print(f"  checker  : {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'} {t['checker']['reasons']}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"không có ca {a.case_id}", file=sys.stderr)
        return 2
    print("transcript:", case["voice"]["transcript"])
    for b in case["receipt"]["blocks"]:
        print("ảnh      :", b["text"])
    print("lỗi mạng :", case.get("fault"))
    show("BẢN v0", run_case(case, pack["world"], a.seed, load_parts("baseline.product_v0")))
    show("BẢN CUỐI", run_case(case, pack["world"], a.seed, load_parts("product")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
