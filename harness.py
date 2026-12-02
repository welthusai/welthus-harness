#!/usr/bin/env python3
"""
welthus-harness: Deterministic execution oracle for code, exact math, and CellGemma bio-perturbation claims.
Zero-dependency Python 3 standard library implementation with cryptographic SHA-256 receipts.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import time
import urllib.parse
from typing import Any


BANNED_CALLS = {"eval", "exec", "compile", "__import__", "open", "system", "popen"}


def build_receipt(task_id: str, verdict: str, latency_ms: float, expected: Any, observed: Any) -> dict[str, Any]:
    body = json.dumps(
        {
            "repo": "welthus-harness",
            "task_id": task_id,
            "verdict": verdict,
            "latency_ms": round(latency_ms, 3),
            "expected": str(expected),
            "observed": str(observed),
        },
        sort_keys=True,
    )
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    short_id = f"WLT-{digest[:12].upper()}"
    share_url = f"https://welthus.com/verify?r={urllib.parse.quote(short_id)}&h={digest[:16]}"
    pr_badge = (
        f"[![Welthus Harness](https://img.shields.io/badge/Welthus_Harness-{short_id.replace('-', '--')}-0071E3)]"
        f"({share_url}) `{task_id}: {verdict}` (`{latency_ms:.3f} ms`)"
    )
    return {
        "receipt_id": short_id,
        "sha256": digest,
        "verdict": verdict,
        "latency_ms": round(latency_ms, 3),
        "share_url": share_url,
        "github_pr_badge": pr_badge,
    }


def _check_safe_ast(code: str) -> list[str]:
    tree = ast.parse(code)
    issues: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                if alias.name.split(".")[0] not in {"math", "itertools", "collections", "functools"}:
                    issues.append(f"blocked_import:{alias.name}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in BANNED_CALLS:
                issues.append(f"blocked_call:{node.func.id}")
    return issues


def verify_python_oracle(task_id: str, code: str, fn_name: str, test_cases: list[tuple[tuple[Any, ...], Any]]) -> dict[str, Any]:
    t0 = time.perf_counter()
    try:
        issues = _check_safe_ast(code)
    except SyntaxError as exc:
        dt = (time.perf_counter() - t0) * 1000.0
        return {
            "task_id": task_id,
            "passed": False,
            "reason": f"syntax_error:{exc.msg}",
            "receipt": build_receipt(task_id, "FAIL", dt, "valid_ast", exc.msg),
        }

    if issues:
        dt = (time.perf_counter() - t0) * 1000.0
        return {
            "task_id": task_id,
            "passed": False,
            "reason": ",".join(issues),
            "receipt": build_receipt(task_id, "FAIL", dt, "safe_ast", issues),
        }

    safe_builtins = {
        "range": range,
        "len": len,
        "sum": sum,
        "min": min,
        "max": max,
        "abs": abs,
        "pow": pow,
        "round": round,
        "int": int,
        "float": float,
        "str": str,
        "bool": bool,
        "format": format,
        "bin": bin,
        "list": list,
        "set": set,
        "dict": dict,
        "tuple": tuple,
        "enumerate": enumerate,
        "zip": zip,
        "map": map,
        "filter": filter,
        "sorted": sorted,
        "all": all,
        "any": any,
    }
    ns: dict[str, Any] = {"__builtins__": safe_builtins, "math": math}
    exec(compile(code, "<welthus-harness>", "exec"), ns, ns)
    fn = ns.get(fn_name)
    if not callable(fn):
        dt = (time.perf_counter() - t0) * 1000.0
        return {
            "task_id": task_id,
            "passed": False,
            "reason": f"missing_fn:{fn_name}",
            "receipt": build_receipt(task_id, "FAIL", dt, fn_name, "missing"),
        }

    passed_count = 0
    for args, expected in test_cases:
        out = fn(*args)
        if out != expected:
            dt = (time.perf_counter() - t0) * 1000.0
            return {
                "task_id": task_id,
                "passed": False,
                "reason": f"mismatch:{args}->{out}!={expected}",
                "receipt": build_receipt(task_id, "FAIL", dt, expected, out),
            }
        passed_count += 1

    dt = (time.perf_counter() - t0) * 1000.0
    return {
        "task_id": task_id,
        "passed": True,
        "cases_passed": passed_count,
        "receipt": build_receipt(task_id, "PASS", dt, f"{passed_count}/{len(test_cases)}", f"{passed_count}/{len(test_cases)}"),
    }


def verify_bio_perturbation_claim(
    gene_symbol: str,
    log2_fc: float,
    adj_p_value: float,
    mean_expr_ctrl: float,
    mean_expr_pert: float,
) -> dict[str, Any]:
    """Deterministic CellGemma bio-perturbation claim consistency check."""
    t0 = time.perf_counter()
    checks: list[str] = []
    if not gene_symbol or not gene_symbol.replace("-", "").isalnum():
        checks.append("invalid_gene_symbol")
    if not (0.0 <= adj_p_value <= 1.0):
        checks.append("adj_p_out_of_bounds")
    if mean_expr_ctrl < 0 or mean_expr_pert < 0:
        checks.append("negative_expression")
    expected_fc = math.log2((mean_expr_pert + 1e-6) / (mean_expr_ctrl + 1e-6))
    fc_delta = abs(expected_fc - log2_fc)
    if fc_delta > 0.25:
        checks.append(f"log2_fc_mismatch:expected={expected_fc:.3f},claimed={log2_fc:.3f}")
    verdict = "PASS" if not checks else "FAIL"
    dt = (time.perf_counter() - t0) * 1000.0
    return {
        "gene": gene_symbol,
        "passed": verdict == "PASS",
        "expected_log2_fc": round(expected_fc, 4),
        "issues": checks,
        "receipt": build_receipt(f"bio-{gene_symbol}", verdict, dt, round(expected_fc, 3), round(log2_fc, 3)),
    }
