"""ST2 · So có cặp bản trước ST2 (git tag `pre-st2`) với product/ hiện tại, trên CÙNG manifest.

    python stretch/st2_compare.py      ghi results/stretch_st2_compare.json

Bản trước ST2 được dựng lại từ git (`git show pre-st2:product/<part>.py`) vào thư mục tạm,
rồi chạy cùng harness, cùng slice data/my_slice, cùng 3 seed.
"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import canonical_sha, load_slice          # noqa: E402
from logix.harness import PART_ORDER, load_parts, run_slice  # noqa: E402
from starter.attribution import failure_table             # noqa: E402
from starter.compare import compare_runs                  # noqa: E402
from starter.full_chain import summarize_runs             # noqa: E402

REF = "pre-st2"


def parts_from_git(ref: str) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="st2_"))
    pkg = tmp / "product_pre_st2"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    for name in PART_ORDER:
        src = subprocess.run(["git", "show", f"{ref}:product/{name}.py"], cwd=LAB, capture_output=True,
                             check=True).stdout
        (pkg / f"{name}.py").write_bytes(src)
    sys.path.insert(0, str(tmp))
    return {n: importlib.import_module(f"product_pre_st2.{n}") for n in PART_ORDER}


def main() -> int:
    slice_dir = LAB / "data" / "my_slice"
    pack = load_slice(slice_dir)
    sha = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
    frozen = (slice_dir / "manifest.sha256").read_text(encoding="utf-8").strip()
    before = run_slice(pack, parts_from_git(REF))
    after = run_slice(pack, load_parts("product"))
    sb, sa = summarize_runs(before), summarize_runs(after)
    keep = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd", "cost_per_solved_vnd",
            "latency_p50_ms", "latency_p95_ms")
    out = {"manifest_sha256": sha, "ref_before": REF, "seeds": pack["manifest"]["k_seeds"],
           "before": {k: sb[k] for k in keep}, "after": {k: sa[k] for k in keep},
           "table_before": failure_table(before), "table_after": failure_table(after),
           "compare": compare_runs(sb, sa, sha, sha, frozen)}
    (LAB / "results").mkdir(exist_ok=True)
    (LAB / "results" / "stretch_st2_compare.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                                              encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
