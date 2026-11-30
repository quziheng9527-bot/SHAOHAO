#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复现案例 3：三值判定（ENTAILED / REFUTED / INCONSISTENT）
依赖：z3 + 21 KB 的 language_pipeline（见 ../reuse/min/）
耗时：< 0.1 秒

说明：本案例展示的是"带拒绝语义的判定分类"，
      不是比 Z3 更快的求解器（见报告 25/27 的对照结论）。
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "lib"))

from language_pipeline import KB, solve_query  # noqa: E402


def eq(v, n):
    return {"op": "eq", "left": v, "right": n, "expr": f"{v} == {n}", "source": "declared"}


def verdict(facts, query):
    kb = KB()
    for f in facts:
        kb.add_numeric(f)
    return solve_query(kb, query).get("status")


def main():
    q_lt = {"query_kind": "numeric", "op": "lt", "left": "a", "right_var": "b",
            "right": "b", "expr": "a < b"}
    out = {
        "case": "verdicts",
        "entailed": verdict([eq("a", 3), eq("b", 5)], q_lt),
        "refuted": verdict([eq("a", 5), eq("b", 3)], q_lt),
        "inconsistent": verdict([eq("a", 3), eq("a", 7), eq("b", 5)], q_lt),
        "underdetermined": verdict([eq("a", 3)], q_lt),
    }
    out["pass"] = (out["entailed"] == "ENTAILED"
                   and out["refuted"] == "REFUTED"
                   and out["inconsistent"] == "INCONSISTENT"
                   and out["underdetermined"] == "UNDERDETERMINED")
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
