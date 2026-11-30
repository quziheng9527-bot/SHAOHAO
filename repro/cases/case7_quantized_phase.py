#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
案例 7：两个可判定的问题

A) 量化相位下 −1 的偏离范围
   8 个节点放在 24 个等分相位槽位上（互不重复），穷举全部 C(24,8)=735,471 种配置，
   对每种配置计算 max_i |Σ_{j≠i} cos(θ_i−θ_j) + 1|，
   给出偏离的精确范围与分布。
   ——回答"等间距才是 −1；量化后能偏多远"。

B) 最小秩判据
   若 S = Φ M Φᵀ 且 Φ 有 r 列，则 rank(S) ≤ r。
   可达性由**谱分解**给出：S 对称半正定 ⇒ S = U Λ Uᵀ，取 Φ=U 的前 r=rank(S) 列、
   M=diag(λ_1..λ_r)，即得 r = rank(S)。
   （注：早期用 Φ=单位基、M=S 的构造只能得到 r=n，不是 r=rank(S)；见 case8 的更正。）
   本文件保留精确有理秩计算与秩 2/秩 1 的例子。

依赖：A 需要 numpy（穷举）；B 纯标准库。
"""

from __future__ import annotations

import itertools
import json
from fractions import Fraction

import numpy as np

SLOTS = 24
NODES = 8


def part_a():
    idx = np.fromiter(
        itertools.chain.from_iterable(itertools.combinations(range(SLOTS), NODES)),
        dtype=np.int16, count=735471 * NODES).reshape(-1, NODES)

    ang = 2.0 * np.pi * idx / SLOTS
    cos_t = np.cos(ang)
    sin_t = np.sin(ang)
    C = cos_t.sum(axis=1, keepdims=True)
    S = sin_t.sum(axis=1, keepdims=True)

    # 排除自身的逐对和：cos_i(C−cos_i) + sin_i(S−sin_i)
    pair = cos_t * (C - cos_t) + sin_t * (S - sin_t)      # (m, 8)
    dev = float(np.max(np.abs(pair + 1.0)))

    # 均匀等间距配置（每 3 个槽位取一个）的偏离
    uniform = np.arange(0, SLOTS, 3)
    au = 2.0 * np.pi * uniform / SLOTS
    cu, su = np.cos(au), np.sin(au)
    Cu, Su = cu.sum(), su.sum()
    pu = cu * (Cu - cu) + su * (Su - su)
    dev_uniform = float(np.max(np.abs(pu + 1.0)))

    # 分布统计
    per_config = np.max(np.abs(pair + 1.0), axis=1)
    return {
        "configs": int(idx.shape[0]),
        "max_deviation": dev,
        "uniform_config_deviation": dev_uniform,
        "share_below_0.01": float((per_config < 0.01).mean()),
        "share_below_0.10": float((per_config < 0.10).mean()),
        "median_deviation": float(np.median(per_config)),
        "p95_deviation": float(np.percentile(per_config, 95)),
    }


def rank_rational(mat):
    """精确有理秩（Fraction 高斯消元）。"""
    a = [[Fraction(x) for x in row] for row in mat]
    rows, cols = len(a), len(a[0])
    r = 0
    for c in range(cols):
        piv = next((i for i in range(r, rows) if a[i][c] != 0), None)
        if piv is None:
            continue
        a[r], a[piv] = a[piv], a[r]
        pv = a[r][c]
        a[r] = [x / pv for x in a[r]]
        for i in range(rows):
            if i != r and a[i][c] != 0:
                f = a[i][c]
                a[i] = [x - f * y for x, y in zip(a[i], a[r])]
        r += 1
        if r == rows:
            break
    return r


def part_b():
    # 一个秩 2 的整数核矩阵（由两个整数向量外积生成）
    u1, v1 = [1, 2, 3, 4], [2, 0, 1, 3]
    u2, v2 = [0, 1, 0, 1], [1, 1, 0, 0]
    K = [[u1[i] * v1[j] + u2[i] * v2[j] for j in range(4)] for i in range(4)]
    r = rank_rational(K)

    # 验证：精确秩与构造一致
    # 可达性证明见 case8（谱分解），此处只做秩的计算
    K1 = [[2 * 3, 2 * 5], [7 * 3, 7 * 5]]
    r1 = rank_rational(K1)
    return {
        "matrix": K,
        "exact_rank": r,
        "rank_matches_construction": r == 2,
        "rank_one_example_rank": r1,
        "rank_one_matches": r1 == 1,
    }


def main():
    a = part_a()
    b = part_b()
    out = {
        "case": "quantized_phase_and_min_rank",
        "A_quantized_phase": a,
        "B_min_rank": b,
        "pass": bool(
            a["uniform_config_deviation"] < 1e-12
            and a["max_deviation"] > 0.1
            and b["rank_matches_construction"]
            and b["rank_one_matches"]
        ),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
