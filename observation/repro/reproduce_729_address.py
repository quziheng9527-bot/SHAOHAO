#!/usr/bin/env python3
"""Reproduce the lossless 729 same-address computation mechanism.

Public, dependency-light demonstration of the core claim in
observation/OBSERVATION_{zh,en}.md. Uses only numpy and synthetic weights.
No model weights, no private state, no network, no A9 runtime required.

IMPORTANT (scope honesty):
  This script verifies (a) the three-level address bijection and (b) that
  same-address matvec differs from a reordered accumulation only at the
  floating-point floor. With SYNTHETIC random weights the floor is ~1e-15.
  The published real-GGUF experiment measured ~1.68e-7 / 9.54e-7 because
  real quantized weights and a two-level aggregation reorder the summation.
  This script does NOT reproduce those real numbers; it reproduces the
  mechanism. Run with real GGUF weights for the published magnitudes.

Run: python reproduce_729_address.py
"""
import json
import numpy as np

N = 729                 # 9^3
GROUP = 81              # 81 x 81 row/col groups -> 9x9 super-leaves


def leaf_of(i: int, j: int, g: int = 9) -> int:
    """Map a 9x9 super-group pair to a leaf index 0..80."""
    return (3 * (i // 3) + (j // 3)) * 9 + (3 * (i % 3) + (j % 3))


def address(r: int, c: int):
    """Full three-level address (leaf, rl, cl), each in 0..80."""
    leaf = leaf_of(r // GROUP, c // GROUP)
    rl, cl = r % GROUP, c % GROUP
    return leaf, rl, cl


def roundtrip_check() -> bool:
    """Verify the address tree is a bijection over all 729x729 cells."""
    seen = set()
    for r in range(N):
        for c in range(N):
            a = address(r, c)
            if not (0 <= a[0] <= 80 and 0 <= a[1] <= 80 and 0 <= a[2] <= 80):
                return False
            seen.add(a)
    return len(seen) == N * N


def numeric_error(seed: int = 20261203) -> dict:
    """Same-address matvec error at the floating-point floor (synthetic)."""
    rng = np.random.default_rng(seed)
    w = rng.normal(0, 0.05, (N, N)).astype(np.float64)
    x = rng.normal(0, 1.0, N).astype(np.float64)
    ref = w @ x

    # Leaf-blocked accumulation with reversed column order -> different sum order.
    out = np.zeros(N, dtype=np.float64)
    for li in range(81):
        ri, ci = li // 9, li % 9
        rs = range(ri * GROUP, (ri + 1) * GROUP)
        cs = list(range(ci * GROUP, (ci + 1) * GROUP))
        for r in rs:
            acc = 0.0
            for c in reversed(cs):
                acc += w[r, c] * x[c]
            out[r] += acc

    diff = np.abs(out - ref)
    return {
        "roundtrip_ok": roundtrip_check(),
        "address_levels": "(leaf,rl,cl) each 0..80",
        "unique_addresses": N * N,
        "mean_abs_synthetic": float(diff.mean()),
        "max_abs_synthetic": float(diff.max()),
        "norm_equal": bool(np.isclose(np.linalg.norm(out), np.linalg.norm(ref))),
        "note": "synthetic weights give ~1e-15 floor; real GGUF published ~1.68e-7/9.54e-7 (quantization + two-level aggregation). Mechanism reproduced, not magnitudes.",
    }


if __name__ == "__main__":
    print(json.dumps(numeric_error(), indent=2))
