#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复现案例 1：9 节点聚合算子的精确谱性质
依赖：numpy
耗时：< 0.1 秒

结论（可独立验证）：
  W 行和为 1，M = 0.7I + 0.3W；
  w = [1,1,1,1,2,1,1,1,1] 是左特征向量（平稳分布 ∝ w）；
  细致平衡 w_i M_ij = w_j M_ji 严格成立；
  故 M 在 w 加权内积下自伴，谱为实数，
  最大的非单位特征值 = 0.775，其平方 0.600625 是 Q⊥ 上收缩界的精确值。
"""

import json

import numpy as np

W = np.array([
    [0.000, 0.250, 0.000, 0.250, 0.250, 0.000, 0.000, 0.000, 0.250],
    [0.250, 0.000, 0.250, 0.000, 0.250, 0.000, 0.000, 0.250, 0.000],
    [0.000, 0.250, 0.000, 0.000, 0.250, 0.250, 0.250, 0.000, 0.000],
    [0.250, 0.000, 0.000, 0.000, 0.250, 0.250, 0.250, 0.000, 0.000],
    [0.125, 0.125, 0.125, 0.125, 0.000, 0.125, 0.125, 0.125, 0.125],
    [0.000, 0.000, 0.250, 0.250, 0.250, 0.000, 0.000, 0.000, 0.250],
    [0.000, 0.000, 0.250, 0.250, 0.250, 0.000, 0.000, 0.250, 0.000],
    [0.000, 0.250, 0.000, 0.000, 0.250, 0.000, 0.250, 0.000, 0.250],
    [0.250, 0.000, 0.000, 0.000, 0.250, 0.250, 0.000, 0.250, 0.000],
])


def main():
    w = np.array([1, 1, 1, 1, 2, 1, 1, 1, 1], dtype=float)
    M = 0.7 * np.eye(9) + 0.3 * W

    row_sum = float(np.max(np.abs(W.sum(axis=1) - 1.0)))
    stationary = float(np.max(np.abs(w @ M - w)))
    D = np.diag(w)
    balance = float(np.max(np.abs(D @ M - (D @ M).T)))
    ev = np.sort(np.linalg.eigvals(M).real)[::-1]
    imag = float(np.max(np.abs(np.linalg.eigvals(M).imag)))
    lam_nonunit = float(np.max(np.abs(ev[1:])))
    pi = w / w.sum()

    out = {
        "case": "contraction",
        "row_sum_max_err": row_sum,
        "stationary_max_err": stationary,
        "detailed_balance_max_err": balance,
        "spectrum": [round(float(x), 6) for x in ev],
        "max_imag": imag,
        "lambda_max_nonunit": round(lam_nonunit, 6),
        "contraction_bound": round(lam_nonunit ** 2, 6),
        "pi_center": round(float(pi[4]), 6),
        "pass": bool(
            row_sum < 1e-12
            and stationary < 1e-12
            and balance < 1e-12
            and abs(lam_nonunit - 0.775) < 1e-12
            and abs(lam_nonunit ** 2 - 0.600625) < 1e-12
            and abs(pi[4] - 0.2) < 1e-12
        ),
    }
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
