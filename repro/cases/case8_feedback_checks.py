#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对三条数学反馈的独立复核

A) 「Σ_{j≠i} cos(θ_i−θ_j) = −1 的一般条件是相位合量为零」
   证明：Σ_{j≠i} cos(θ_i−θ_j) = Re(e^{−iθ_i} Z) − 1，其中 Z = Σ_j e^{iθ_j}。
   Z=0 ⇒ 每项都是 −1（充分）。
   反向：若每个 i 都等于 −1，则 Re(e^{−iθ_i}Z)=0 ∀i；对至少两个不共线方向成立 ⇒ Z=0。
   并给出「等间距不必要」的具体反例：两对反向相位。

B) 「24 槽位可用分圆多项式 Φ₂₄(X)=X⁸−X⁴+1 做精确整数判定」
   在 Z[ζ₂₄] 中（基 1,ζ,…,ζ⁷，关系 ζ⁸=ζ⁴−1），把 Σζ^{k_j} 化为 8 个整数系数，
   判零即可，无浮点。穷举 8 节点/24 槽位的全部配置，精确统计 Z=0 的个数。

C) 「最小秩的可达性应用谱分解证明；单位基只能证明原始维数可达」
   构造 S = UΛUᵀ（U 为有理正交阵、Λ 对角），验证 S = ΦMΦᵀ（Φ=U 的 r 列），
   并明确指出 Φ=I 的构造给出 r=n 而不是 r=rank(S)。

依赖：无（纯标准库 + numpy 仅用于 B 的向量化）。
"""

from __future__ import annotations

import itertools
import json
from fractions import Fraction

import numpy as np

N_SLOTS, N_NODES = 24, 8


# ---------- A ----------
def part_a():
    # 反例：两对反向相位（α, α+π, β, β+π）——不等间距但 Z=0
    alpha, beta = 0.37, 1.21
    th = [alpha, alpha + np.pi, beta, beta + np.pi]
    z = sum(complex(np.cos(t), np.sin(t)) for t in th)
    # 排除自身：全和 − 1
    sums = [sum(np.cos(th[i] - th[j]) for j in range(len(th))) - 1.0 for i in range(len(th))]
    return {
        "two_opposite_pairs_abs_Z": float(abs(z)),
        "two_opposite_pairs_sums": [float(s) for s in sums],
        "all_sums_equal_minus_one": all(abs(s + 1) < 1e-12 for s in sums),
        "equally_spaced_is_not_necessary": bool(abs(z) < 1e-12 and all(abs(s + 1) < 1e-12 for s in sums)),
    }


# ---------- B ----------
def build_zeta_table():
    """ζ^k 在基 1,ζ,…,ζ⁷ 下的整数系数（k=0..23）。"""
    table = []
    # k=0..7：单位向量
    for k in range(8):
        v = [0] * 8
        v[k] = 1
        table.append(v)
    # k>=8：乘以 ζ 并归约 ζ^8 = ζ^4 − 1
    for k in range(8, 24):
        prev = table[k - 1][:]
        nxt = [0] * 8
        for i in range(7):
            nxt[i + 1] += prev[i]
        # prev[7] * ζ^8 = prev[7]*(ζ^4 − 1)
        nxt[4] += prev[7]
        nxt[0] -= prev[7]
        table.append(nxt)
    return table


def part_b():
    table = np.array(build_zeta_table(), dtype=np.int64)   # (24, 8)

    idx = np.fromiter(
        itertools.chain.from_iterable(itertools.combinations(range(N_SLOTS), N_NODES)),
        dtype=np.int16, count=735471 * N_NODES).reshape(-1, N_NODES)

    total = table[idx].sum(axis=1)                # (m, 8) 精确整数
    zero_mask = np.all(total == 0, axis=1)
    zero_count = int(zero_mask.sum())

    # 等间距配置（0,3,…,21）
    uni = np.arange(0, N_SLOTS, 3)
    uni_sum = table[uni].sum(axis=0).tolist()

    # 反例：两对反向相位对应的槽位（0,12,5,17）——差值不是 8 的等分
    opp = [0, 12, 5, 17]
    opp_sum = table[opp].sum(axis=0).tolist()

    return {
        "configs": int(idx.shape[0]),
        "phi24_relation_check": "zeta^8 = zeta^4 - 1 (used in reduction)",
        "uniform_sum_vector": uni_sum,
        "uniform_is_zero": uni_sum == [0] * 8,
        "two_pairs_sum_vector": opp_sum,
        "two_pairs_is_zero": opp_sum == [0] * 8,
        "exact_zero_configs": zero_count,
        "exact_zero_share": zero_count / idx.shape[0],
    }


# ---------- C ----------
def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))]
            for i in range(len(A))]


def transpose(A):
    return [list(r) for r in zip(*A)]


def part_c():
    # 有理正交阵 H（Hadamard/2），4x4
    H = [[Fraction(1, 2) * x for x in row] for row in
         [[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]]]
    lam = [Fraction(2), Fraction(3), Fraction(0), Fraction(0)]
    # S = H^T diag(lam) H
    Ht = transpose(H)
    S = [[sum(Ht[i][k] * lam[k] * H[k][j] for k in range(4)) for j in range(4)]
         for i in range(4)]

    # 谱分解：rank=2，取前两列
    U = [[H[r][c] for c in range(2)] for r in range(4)]      # 4x2
    M = [[lam[0], Fraction(0)], [Fraction(0), lam[1]]]       # 2x2
    Ut = transpose(U)
    recon = matmul(matmul(U, M), Ut)                          # 4x4

    # 旧构造（Φ=I, M=S）给出的是 r=4=n
    identity_cols = 4

    rank = sum(1 for x in lam if x != 0)
    return {
        "S": [[str(x) for x in row] for row in S],
        "spectral_reconstruction_matches": recon == S,
        "achieved_r": 2,
        "rank_of_S": rank,
        "r_equals_rank": 2 == rank,
        "identity_basis_columns": identity_cols,
        "note": "Φ=I 只能给出 r=n=4；谱分解给出 r=rank(S)=2。",
    }


def main():
    a, b, c = part_a(), part_b(), part_c()
    out = {
        "case": "feedback_checks",
        "A_general_condition": a,
        "B_cyclotomic_exact": b,
        "C_spectral_rank": c,
        "pass": bool(
            a["equally_spaced_is_not_necessary"]
            and b["uniform_is_zero"] and b["two_pairs_is_zero"]
            and b["exact_zero_configs"] > 0
            and c["spectral_reconstruction_matches"] and c["r_equals_rank"]
        ),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
