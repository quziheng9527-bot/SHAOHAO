#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复现入口：依次运行全部案例，汇总 PASS/FAIL。任一失败退出码非 0。"""

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = [
    "case1_contraction.py",
    "case2_moments.py",
    "case3_verdicts.py",
    "case4_directed_spectrum.py",
    "case5_finite_time_consensus.py",
    "case6_cosine_rank2.py",
    "case7_quantized_phase.py",
    "case8_feedback_checks.py",
    "case9_vanishing_counts.py",
    "case10_vanishing_predicate.py",
]


def main():
    results = []
    for name in CASES:
        try:
            r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(HERE / name)],
                               capture_output=True, text=True, timeout=600)
            if r.returncode != 0:
                results.append({"case": name, "pass": False,
                                "error": (r.stderr or "").strip()[-200:]})
                continue
            txt = r.stdout.strip()
            try:
                results.append(json.loads(txt))
            except json.JSONDecodeError:
                results.append(json.loads(txt.splitlines()[-1]))
        except Exception as e:
            results.append({"case": name, "pass": False, "error": f"{type(e).__name__}: {e}"})

    ok = sum(1 for x in results if x.get("pass"))
    print(json.dumps({"cases": results, "passed": ok, "total": len(results)},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if ok == len(results) else 1)


if __name__ == "__main__":
    main()