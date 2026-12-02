#!/usr/bin/env python3
"""
Reproducible local verification benchmark for welthus-harness.
Runs deterministic code, exact 6-oracle combinatorics/number-theory, and CellGemma bio-perturbation checks.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from harness import build_receipt, verify_bio_perturbation_claim, verify_python_oracle


ORACLE_PROBLEMS = [
    (
        "oracle_01_floor_sqrt_sum",
        "def solve():\n    return sum(n for n in range(1, 2501) if n % int(math.isqrt(n)) == 0)\n",
        "solve",
        [((), 127450)],
    ),
    (
        "oracle_02_pow_mod_17",
        "def solve():\n    return sum(1 for k in range(1, 1001) if pow(k, k, 17) == 3)\n",
        "solve",
        [((), 28)],
    ),
    (
        "oracle_03_12bit_no_111_000",
        "def solve():\n    c = 0\n    for x in range(4096):\n        s = format(x, '012b')\n        if '111' not in s and '000' not in s:\n            c += 1\n    return c\n",
        "solve",
        [((), 466)],
    ),
    (
        "oracle_04_gcd_6x6_det",
        (
            "def solve():\n"
            "    # Euler totient product: prod_{k=1}^6 phi(k) = 1*1*2*2*4*2 = 32\n"
            "    def phi(n):\n"
            "        return sum(1 for x in range(1, n + 1) if math.gcd(x, n) == 1)\n"
            "    res = 1\n"
            "    for k in range(1, 7):\n"
            "        res *= phi(k)\n"
            "    return res\n"
        ),
        "solve",
        [((), 32)],
    ),
    (
        "oracle_05_digit_sum_cube",
        "def solve():\n    return sum(int(d) for d in str(999999999999 ** 3))\n",
        "solve",
        [((), 216)],
    ),
    (
        "oracle_06_twin_prime_mod7",
        (
            "def solve():\n"
            "    def is_p(n):\n"
            "        if n < 2: return False\n"
            "        for i in range(2, math.isqrt(n) + 1):\n"
            "            if n % i == 0: return False\n"
            "        return True\n"
            "    return sum(1 for p in range(3, 5000) if is_p(p) and is_p(p + 2) and (p * (p + 2)) % 7 == 1)\n"
        ),
        "solve",
        [((), 46)],
    ),
]


def main() -> None:
    ap = argparse.ArgumentParser(description="Run welthus-harness deterministic oracle benchmark")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    t0 = time.perf_counter()
    results = []
    for task_id, code, fn_name, cases in ORACLE_PROBLEMS:
        results.append(verify_python_oracle(task_id, code, fn_name, cases))

    bio_pass = verify_bio_perturbation_claim("TP53", log2_fc=1.585, adj_p_value=0.0012, mean_expr_ctrl=2.0, mean_expr_pert=6.0)
    bio_fail = verify_bio_perturbation_claim("MYC", log2_fc=4.20, adj_p_value=0.01, mean_expr_ctrl=5.0, mean_expr_pert=5.5)

    total_ms = (time.perf_counter() - t0) * 1000.0
    passed_oracles = sum(1 for r in results if r["passed"])
    bio_ok = bio_pass["passed"] and (not bio_fail["passed"])
    summary_verdict = "PASS" if (passed_oracles == len(ORACLE_PROBLEMS) and bio_ok) else "FAIL"
    receipt = build_receipt("6-oracle+bio-suite", summary_verdict, total_ms, "6/6+bio", f"{passed_oracles}/6+bio={bio_ok}")

    payload = {
        "oracles_passed": passed_oracles,
        "oracles_total": len(ORACLE_PROBLEMS),
        "bio_perturbation_gate": bio_ok,
        "total_latency_ms": round(total_ms, 3),
        "receipt": receipt,
        "details": results,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Oracles: {passed_oracles}/{len(ORACLE_PROBLEMS)} passed | "
            f"CellGemma bio gate: {bio_ok} | Total latency: {total_ms:.3f} ms | {summary_verdict}"
        )
        print(f"Receipt: {receipt['receipt_id']} ({receipt['sha256'][:24]})")
        print(f"PR Badge: {receipt['github_pr_badge']}")


if __name__ == "__main__":
    main()
