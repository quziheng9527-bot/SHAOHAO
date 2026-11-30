#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
案例 10：零和单位根配置的 O(n) 判据（素数幂 m = p^a）

依据 Lam–Leung 定理：p^a 次单位根的零和必为 p-循环之并。
每个 p-循环是 {x, x+p^{a-1}, …, x+(p−1)p^{a-1}}，共 m/p 个。

判据：把每个元素归到循环编号 x mod (m/p)；
      所有编号的计数都等于 p（或 0）⇔ 该集合的相位和为零。
复杂度：O(|S|)，只需一个哈希表。

本案例：
  A) 对小 m 穷举全部子集，与分圆基精确判定逐一比对
  B) 对较大的 m 抽样比对，并统计零和命中数（确保不是空测试）
依赖：numpy（复用 case9 的分圆基）。
"""

from __future__ import annotations

import itertools
import json
import random

import numpy as np

from case9_vanishing_counts import zeta_powers


def fast_vanishes(S, m: int, p: int) -> bool:
    if not S:
        return True
    per = m // p
    cnt: dict[int, int] = {}
    for x in S:
        c = x % per
        cnt[c] = cnt.get(c, 0) + 1
    return all(v == p for v in cnt.values())


def exact_vanishes(S, Z) -> bool:
    return bool(not np.any(Z[list(S)].sum(axis=0)))


def main():
    exact_cases = {}
    for m, p in ((4, 2), (8, 2), (9, 3), (16, 2)):
        Z = zeta_powers(m)
        bad = tot = 0
        for r in range(m + 1):
            for S in itertools.combinations(range(m), r):
                tot += 1
                if fast_vanishes(S, m, p) != exact_vanishes(S, Z):
                    bad += 1
        exact_cases[m] = {"subsets": tot, "mismatch": bad}

    sampled = {}
    for m, p in ((25, 5), (27, 3), (32, 2)):
        Z = zeta_powers(m)
        rng = random.Random(0)
        bad = hits = 0
        for _ in range(20000):
            r = rng.randint(0, m)
            S = tuple(sorted(rng.sample(range(m), r)))
            f, e = fast_vanishes(S, m, p), exact_vanishes(S, Z)
            if f != e:
                bad += 1
            hits += int(e)
        sampled[m] = {"samples": 20000, "mismatch": bad, "vanishing_hits": hits}

    out = {
        "case": "vanishing_predicate",
        "exhaustive": exact_cases,
        "sampled": sampled,
        "pass": (all(v["mismatch"] == 0 for v in exact_cases.values())
                 and all(v["mismatch"] == 0 for v in sampled.values())
                 and all(v["vanishing_hits"] > 0 for v in sampled.values())),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
