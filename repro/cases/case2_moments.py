#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复现案例 2：平方距离与四次距离的矩恒等式（精确整数）
依赖：无（纯 Python）
耗时：< 1 秒

给出恒等式：
  平方和  y_i = |p_i|² S0 − 2 p_i·S1 + S2
  四次和  y_i = q_i² S0 + S4 + 2 q_i S2 − 4 q_i p_i·S1 − 4 p_i·S3 + 4 p_iᵀ Q p_i
其中 q_j = |p_j|²，S0=Σx_j，S1=Σp_j x_j，S2=Σq_j x_j，S3=Σq_j p_j x_j，
      S4=Σq_j² x_j，Q=Σ p_j p_jᵀ x_j，且 S2 = tr(Q)。

逐点基线 Σ_j |p_i−p_j|² x_j 与恒等式在整数上必须逐位相等。
"""

import json
import random


def brute2(p, x):
    return [sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) * w for b, w in zip(p, x)) for a in p]


def moments2(p, x):
    S0 = sum(x)
    S1 = (sum(b[0] * w for b, w in zip(p, x)), sum(b[1] * w for b, w in zip(p, x)))
    S2 = sum((b[0] ** 2 + b[1] ** 2) * w for b, w in zip(p, x))
    return [int(a[0] ** 2 + a[1] ** 2) * S0 - 2 * (a[0] * S1[0] + a[1] * S1[1]) + S2 for a in p]


def brute4(p, x):
    out = []
    for a in p:
        s = 0
        for b, w in zip(p, x):
            d2 = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
            s += d2 * d2 * w
        out.append(s)
    return out


def moments4(p, x):
    q = [b[0] ** 2 + b[1] ** 2 for b in p]
    S0 = sum(x)
    S1 = (sum(b[0] * w for b, w in zip(p, x)), sum(b[1] * w for b, w in zip(p, x)))
    S2 = sum(qj * w for qj, w in zip(q, x))
    S3 = (sum(qj * b[0] * w for qj, b, w in zip(q, p, x)),
          sum(qj * b[1] * w for qj, b, w in zip(q, p, x)))
    S4 = sum(qj * qj * w for qj, w in zip(q, x))
    Q = [[sum(b[0] * b[0] * w for b, w in zip(p, x)), sum(b[0] * b[1] * w for b, w in zip(p, x))],
         [sum(b[0] * b[1] * w for b, w in zip(p, x)), sum(b[1] * b[1] * w for b, w in zip(p, x))]]
    assert S2 == Q[0][0] + Q[1][1], "S2 != tr(Q)"
    out = []
    for a, qi in zip(p, q):
        out.append(qi * qi * S0 + S4 + 2 * qi * S2
                   - 4 * qi * (a[0] * S1[0] + a[1] * S1[1])
                   - 4 * (a[0] * S3[0] + a[1] * S3[1])
                   + 4 * (a[0] * (Q[0][0] * a[0] + Q[0][1] * a[1])
                          + a[1] * (Q[1][0] * a[0] + Q[1][1] * a[1])))
    return out


def main():
    rng = random.Random(0)
    mism2 = mism4 = 0
    total = 0
    for _ in range(200):
        n = rng.randint(1, 32)
        p = [(rng.randint(-20, 20), rng.randint(-20, 20)) for _ in range(n)]
        x = [rng.choice([-1, 0, 1, 2]) for _ in range(n)]
        total += n
        if brute2(p, x) != moments2(p, x):
            mism2 += 1
        if brute4(p, x) != moments4(p, x):
            mism4 += 1

    out = {
        "case": "moments",
        "sets_tested": 200,
        "points_tested": total,
        "squared_mismatch": mism2,
        "quartic_mismatch": mism4,
        "pass": mism2 == 0 and mism4 == 0,
    }
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
