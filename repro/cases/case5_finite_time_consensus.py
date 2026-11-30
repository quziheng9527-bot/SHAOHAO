#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
精确验证：有限时间一致性（Definition 3.1, Nguyen et al. arXiv:2311.01317v3）

用 Fraction 精确有理算术，验证
    W^(τ-1) · … · W^(0) = (1/n) 𝟙𝟙ᵀ
对：
  A) one-peer exponential graphs, n=8=2³（论文 Prop. 3.1 的适用情形）
  B) 同样的构造，n=6（非 2 的幂；论文表 1 注 a 说此时不具该性质）
  C) n=9 的 one-peer exponential 变体（检验扩展到非 2 的幂会怎样）

不修改 A9，不启动主线；只用标准库。
"""

from __future__ import annotations

import json
from fractions import Fraction


def one_peer(n: int, l: int) -> list[list[Fraction]]:
    """W^(l)：对角 1/2，偏移 2^(l mod τ) 处 1/2（论文式 (4)）。"""
    tau = (n - 1).bit_length()  # ceil(log2 n)
    shift = 2 ** (l % tau)
    W = [[Fraction(0) for _ in range(n)] for _ in range(n)]
    for i in range(n):
        W[i][i] = Fraction(1, 2)
        W[i][(i + shift) % n] += Fraction(1, 2)
    return W


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def product(seq):
    P = seq[0]
    for M in seq[1:]:
        P = matmul(M, P)
    return P


def is_j_over_n(P, n):
    target = Fraction(1, n)
    return all(P[i][j] == (target if True else 0) for i in range(n) for j in range(n))


def row_sums_one(P):
    return all(sum(row) == 1 for row in P)


def check(n: int):
    tau = (n - 1).bit_length()
    seq = [one_peer(n, l) for l in range(tau)]
    P = product(seq)
    ok = is_j_over_n(P, n)
    # 最近程度：与 J/n 的最大偏差（有理数）
    target = Fraction(1, n)
    dev = max(abs(P[i][j] - target) for i in range(n) for j in range(n))
    return {
        "n": n,
        "tau": tau,
        "doubly_stochastic": row_sums_one(P),
        "finite_time_consensus": ok,
        "max_deviation_from_J_over_n": str(dev),
        "deviation_float": float(dev),
    }


def main():
    rows = [check(n) for n in (8, 6, 9, 12, 16)]
    out = {
        "case": "finite_time_consensus_exact",
        "method": "exact rational (fractions.Fraction), no floating point in the check",
        "results": rows,
        "note": (
            "n=2^k 时精确成立；n 非 2 的幂时不成立——与论文表 1 注 a 一致。"
            "本脚本只能验证给定序列，不能合成新构造或给出证明。"
        ),
        "pass": all(r["finite_time_consensus"] for r in rows if r["n"] in (8, 16))
                and all(not r["finite_time_consensus"] for r in rows if r["n"] in (6, 9, 12)),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
