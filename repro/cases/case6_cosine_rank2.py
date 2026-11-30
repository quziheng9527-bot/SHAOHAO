#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
案例 6：余弦核求和的秩 2 恒等式（精确 + 实数据）

数学内容：
  cos(θ_i − θ_j) = cosθ_i cosθ_j + sinθ_i sinθ_j   ← 秩 2
  故  Σ_j cos(θ_i − θ_j) = cosθ_i·C + sinθ_i·S，其中
      C = Σ_j cosθ_j,  S = Σ_j sinθ_j
  O(n) 而不是 O(n²)。

特例（Work 的原生动力学结论）：
  当 8 个相位等间距（θ_j = jπ/4）时，单位根之和为 0，
  因此 Σ_{j≠i} cos(θ_i − θ_j) = −1，精确成立。

本文件：
  A) 用 Q(√2) 精确算术验证 8 个等间距相位的和恰为 0 / 排除自身恰为 −1
  B) 对任意相位，验证秩 2 恒等式与逐对直接求和一致（浮点，给容差）
零依赖。
"""

from __future__ import annotations

import json
import math
import random
from fractions import Fraction

# ---- Q(√2) 精确算术：a + b√2，a,b 为 Fraction ----


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def mul(x, y):
    return (x[0] * y[0] + 2 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def is_zero(x):
    return x[0] == 0 and x[1] == 0


ZERO = (Fraction(0), Fraction(0))
HALF_SQRT2 = (Fraction(0), Fraction(1, 2))   # √2/2


def root8(k: int):
    """ζ^k 的 (实部, 虚部)，均为 Q(√2) 元素。"""
    table = {
        0: ((Fraction(1), Fraction(0)), ZERO),
        1: (HALF_SQRT2, HALF_SQRT2),
        2: (ZERO, (Fraction(1), Fraction(0))),
        3: ((Fraction(0), Fraction(-1, 2)), HALF_SQRT2),
        4: ((Fraction(-1), Fraction(0)), ZERO),
        5: ((Fraction(0), Fraction(-1, 2)), (Fraction(0), Fraction(-1, 2))),
        6: (ZERO, (Fraction(-1), Fraction(0))),
        7: (HALF_SQRT2, (Fraction(0), Fraction(-1, 2))),
    }
    return table[k % 8]


def exact_part():
    re_sum = ZERO
    im_sum = ZERO
    for k in range(8):
        re, im = root8(k)
        re_sum = add(re_sum, re)
        im_sum = add(im_sum, im)
    # 排除自身：从和中减去 k=0 的 (1,0)
    pair_sum = add(re_sum, (Fraction(-1), Fraction(0)))
    return {
        "sum_of_8_roots_real_is_zero": is_zero(re_sum),
        "sum_of_8_roots_imag_is_zero": is_zero(im_sum),
        "pairwise_real_sum_excluding_self": [str(pair_sum[0]), str(pair_sum[1])],
        "pairwise_equals_minus_one": pair_sum == (Fraction(-1), Fraction(0)),
    }


def float_part():
    rng = random.Random(0)
    max_err = 0.0
    for _ in range(200):
        n = rng.randint(2, 200)
        th = [rng.uniform(-math.pi, math.pi) for _ in range(n)]
        C = sum(math.cos(t) for t in th)
        S = sum(math.sin(t) for t in th)
        for i in range(n):
            direct = sum(math.cos(th[i] - th[j]) for j in range(n))
            rank2 = math.cos(th[i]) * C + math.sin(th[i]) * S
            max_err = max(max_err, abs(direct - rank2))
    return {"random_sets": 200, "max_abs_err": max_err, "tolerance": 1e-9}


def main():
    ex = exact_part()
    fl = float_part()
    out = {
        "case": "cosine_rank2",
        "exact": ex,
        "float": fl,
        "pass": bool(ex["sum_of_8_roots_real_is_zero"]
                     and ex["sum_of_8_roots_imag_is_zero"]
                     and ex["pairwise_equals_minus_one"]
                     and fl["max_abs_err"] < fl["tolerance"]),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
