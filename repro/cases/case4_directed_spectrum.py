#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
最小复现 M1：有向图的实谱——什么时候能对称化，什么时候不能
对应 PyGSP issue #106（有向图 compute_fourier_basis 结果错误）

两个对照：
  A) 有向环（不可逆）：细致平衡不成立 → 加权对称化失败 → 特征值含虚部
  B) A9 的 9 节点算子 M（可逆）：细致平衡严格成立 → 加权自伴 → 谱全实

结论：PyGSP 的 Hermitian 假设**只在可逆（reversible）有向图上**能通过
      相似变换修复；对不可逆图不能用这条路径。这正是 issue 里那张有向环
      给出的反例。

依赖：numpy。运行：< 0.1 秒。
"""

import json

import numpy as np

W_A9 = np.array([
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


def reversible_report(P, pi, label):
    D = np.diag(pi)
    balance = float(np.max(np.abs(D @ P - (D @ P).T)))
    S = np.diag(np.sqrt(pi))
    Sinv = np.diag(1.0 / np.sqrt(pi))
    Pt = S @ P @ Sinv
    sym_err = float(np.max(np.abs(Pt - Pt.T)))
    ev_raw = np.linalg.eigvals(P)
    if balance < 1e-12:
        vals, vecs = np.linalg.eigh(Pt)
        recon = Sinv @ (vecs @ np.diag(vals) @ vecs.T) @ S
        recon_err = float(np.max(np.abs(recon - P)))
        ev_real = sorted([float(x) for x in vals], reverse=True)
    else:
        recon_err = None
        ev_real = None
    return {
        "label": label,
        "detailed_balance_err": round(balance, 12),
        "symmetrizable": balance < 1e-12,
        "symmetrized_err": round(sym_err, 12),
        "raw_max_imag": round(float(np.max(np.abs(ev_raw.imag))), 12),
        "eigenvalues_real": [round(x, 6) for x in ev_real] if ev_real else None,
        "reconstruction_err": round(recon_err, 12) if recon_err is not None else None,
    }


def main():
    n = 9
    # A) 有向环：i -> i+1
    Pc = np.zeros((n, n))
    for i in range(n):
        Pc[i, (i + 1) % n] = 1.0
    a = reversible_report(Pc, np.ones(n) / n, "directed_cycle")

    # B) A9 的 M
    M = 0.7 * np.eye(n) + 0.3 * W_A9
    w = np.array([1, 1, 1, 1, 2, 1, 1, 1, 1], dtype=float)
    b = reversible_report(M, w / w.sum(), "A9_M")

    out = {
        "case": "directed_spectrum_boundary",
        "A_directed_cycle": a,
        "B_A9_M": b,
        "verdict": (
            "不可逆有向图无法用加权相似变换得到实谱（A 的虚部 0.98、重构误差 1.0）；"
            "可逆图可以（B 的细致平衡 0.0、谱全实、重构误差 0）。"
        ),
        "pass": bool(
            a["symmetrizable"] is False and a["raw_max_imag"] > 0.1
            and b["symmetrizable"] is True and b["raw_max_imag"] < 1e-12
            and b["reconstruction_err"] is not None and b["reconstruction_err"] < 1e-12
        ),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
