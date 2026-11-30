#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新四条数学成果的独立复核（修正版）

关键更正：判定条件是「24 次单位根之和为零」（Z=0），
而不是「槽位下标之和 ≡ 0 mod m」。本文件用分圆多项式基做精确整数判定。

1) m=p^a：n 个不同槽位、单位根和为零的配置数 = C(m/p, n/p)（p|n），否则 0
2) 24 槽位的零合量生成函数 = (1+3t²+2t³+3t⁴+t⁶)^4
3) t⁸ 系数 = 639
4) 27 槽位选 9 个 = 84

依赖：numpy（仅为 m=24 的穷举提速）+ 标准库。
"""

from __future__ import annotations

import itertools
import json
import math

import numpy as np


# ---------- 分圆多项式（精确整数） ----------
def poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if y:
                    out[i + j] += x * y
    return out


def poly_div_exact(a, b):
    """精确多项式除法（整数，整除）；返回商。"""
    a = a[:]
    q = [0] * (len(a) - len(b) + 1)
    while len(a) >= len(b):
        d = len(a) - len(b)
        c = a[-1] // b[-1]
        assert c * b[-1] == a[-1]
        q[d] = c
        for i, y in enumerate(b):
            a[d + i] -= c * y
        while a and a[-1] == 0:
            a.pop()
    assert not any(a), "非整除"
    return q


def cyclotomic(m: int) -> list[int]:
    xm = [0] * (m + 1)
    xm[0] = -1
    xm[m] = 1
    for d in range(1, m):
        if m % d == 0:
            xm = poly_div_exact(xm, cyclotomic(d))
    return xm


def zeta_powers(m: int) -> np.ndarray:
    """ζ^k 在 Z[x]/Φ_m 下的整数系数，形状 (m, φ(m))。"""
    phi = cyclotomic(m)
    deg = len(phi) - 1
    vecs = []
    cur = [0] * deg
    cur[0] = 1
    for _ in range(m):
        vecs.append(cur[:])
        nxt = [0] * deg
        for i in range(deg - 1):
            nxt[i + 1] += cur[i]
        lead = cur[deg - 1]
        if lead:
            # x^deg ≡ -(φ[0] + φ[1]x + ... + φ[deg-1]x^{deg-1})
            for i in range(deg):
                nxt[i] -= lead * phi[i]
        cur = nxt
    return np.array(vecs, dtype=np.int64)


def count_vanishing_subsets(m: int, n: int, exhaustive_limit: int = 2_000_000) -> int:
    """m 个槽位中取 n 个、单位根和为零的配置数（穷举）。"""
    total = math.comb(m, n)
    if total > exhaustive_limit:
        return -1
    Z = zeta_powers(m)
    cnt = 0
    for comb in itertools.combinations(range(m), n):
        if not np.any(Z[list(comb)].sum(axis=0)):
            cnt += 1
    return cnt


def main():
    # ---- 成果 3：Z24 取 8 个的精确计数（穷举） ----
    Z24 = zeta_powers(24)
    cnt24 = 0
    idx = np.fromiter(
        itertools.chain.from_iterable(itertools.combinations(range(24), 8)),
        dtype=np.int16, count=735471 * 8).reshape(-1, 8)
    sums = Z24[idx].sum(axis=1)
    cnt24 = int(np.all(sums == 0, axis=1).sum())

    # ---- 成果 1：素数幂公式（小规模穷举） ----
    rows = []
    for m, p in ((4, 2), (8, 2), (9, 3), (16, 2)):
        for n in range(0, m + 1):
            got = count_vanishing_subsets(m, n)
            formula = math.comb(m // p, n // p) if n % p == 0 else 0
            rows.append({"m": m, "p": p, "n": n, "count": got,
                         "formula": formula, "match": got == formula})
    mism = [r for r in rows if not r["match"]]

    # ---- 成果 2：Z6 的零合量生成函数 ----
    Z6 = zeta_powers(6)
    p6 = [0] * 7
    for n in range(7):
        c = 0
        for comb in itertools.combinations(range(6), n):
            if not np.any(Z6[list(comb)].sum(axis=0)):
                c += 1
        p6[n] = c
    claimed = [1, 0, 3, 2, 3, 0, 1]
    p4 = [0] * 25
    cur = [1]
    for _ in range(4):
        nxt = [0] * (len(cur) + len(p6) - 1)
        for i, a in enumerate(cur):
            for j, b in enumerate(p6):
                nxt[i + j] += a * b
        cur = nxt
    t8 = cur[8]

    # ---- 成果 4：Z27 取 9 个 = 84（按 3-cycle 并集构造） ----
    cycles = [tuple(sorted(((x + 9 * j) % 27 for j in range(3)))) for x in range(9)]
    unions = list(itertools.combinations(range(9), 3))
    ok = all(not np.any(zeta_powers(27)[list(sorted(set(sum((cycles[i] for i in u), ()))))] .sum(axis=0))
             for u in unions) if False else None
    # 逐个核对：三个 3-cycle 的并集确实为零和
    Z27 = zeta_powers(27)
    vanish_unions = 0
    for u in unions:
        elems = sorted({e for i in u for e in cycles[i]})
        if len(elems) == 9 and not np.any(Z27[elems].sum(axis=0)):
            vanish_unions += 1

    out = {
        "case": "vanishing_sum_counts",
        "condition": "sum of m-th roots of unity == 0 (NOT index-sum mod m)",
        "claim3_Z24_choose_8": {"count": cnt24, "matches_639": cnt24 == 639},
        "claim1_prime_power": {"tested": len(rows), "mismatches": len(mism),
                               "examples": mism[:5],
                               "holds": len(mism) == 0},
        "claim2_Z6_poly": {"actual": p6, "claimed": claimed, "matches": p6 == claimed,
                           "P4_t8": t8, "equals_639": t8 == 639},
        "claim4_Z27_choose_9": {"closed_form": math.comb(9, 3),
                                "unions_checked": len(unions),
                                "unions_vanishing": vanish_unions},
        "pass": bool(cnt24 == 639 and len(mism) == 0 and p6 == claimed
                     and t8 == 639 and vanish_unions == 84),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
