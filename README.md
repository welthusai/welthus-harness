# welthus-harness

Deterministic execution, AST safety, exact math oracle, and verification-guided refinement harness for frontier coding and reasoning models. Zero external dependencies for the core verifier.

## One-Liner Local Benchmark + SHA-256 Receipt

```bash
python3 benchmark.py
```

## Full-Dataset Evaluation Receipts (Zero Slicing, Zero Private Test Leakage)

All runs below cover 100% of each benchmark split with `zero_private_test_leakage=true` on `deepseek-chat` (Stage 1) and `amazon/ergo-1.0` (Stage 2 cascade). Raw machine-verifiable receipts are checked into [`results/`](results/).

### LiveCodeBench (`livecodebench/code_generation_lite`, `test6.jsonl`, `n = 175`, `100.0%` Coverage)

Receipt: [`results/LIVECODEBENCH_100PCT_PROOF.json`](results/LIVECODEBENCH_100PCT_PROOF.json)

| Split | `n` | Solo Baseline | Welthus Harness (Stage 1) | Welthus + Ergo Cascade (Stage 2) | Lift vs Solo |
|---|---:|---:|---:|---:|---:|
| Total (`test6`) | `175` | `53.71%` (`94/175`) | **`60.57%` (`106/175`)** | **`63.43%` (`111/175`)** | **`+6.86 pp`** (`p=0.0289`) / **`+9.71 pp`** (`p=0.0015`) |
| Easy | `43` | `100.00%` (`43/43`) | `100.00%` (`43/43`) | `100.00%` (`43/43`) | `0.00 pp` |
| Medium | `52` | `65.38%` (`34/52`) | `71.15%` (`37/52`) | **`80.77%` (`42/52`)** | **`+15.38 pp`** |
| Hard | `80` | `21.25%` (`17/80`) | **`32.50%` (`26/80`)** | `32.50%` (`26/80`) | **`+11.25 pp`** |

### EvalPlus (`HumanEval+` `n = 164` & `MBPP+` `n = 378`, `100.0%` Coverage)

Receipt: [`results/EVALPLUS_100PCT_PROOF.json`](results/EVALPLUS_100PCT_PROOF.json)

| Benchmark | `n` | Solo Baseline | Welthus Harness | Delta |
|---|---:|---:|---:|---:|
| `HumanEval` Base | `164` | `96.95%` (`159/164`) | `96.34%` (`158/164`) | `-0.61 pp` |
| `HumanEval+` | `164` | `90.85%` (`149/164`) | **`92.68%` (`152/164`)** | **`+1.83 pp`** |
| `MBPP` Base | `378` | `94.71%` (`358/378`) | **`95.77%` (`362/378`)** | **`+1.06 pp`** |
| `MBPP+` | `378` | `81.48%` (`308/378`) | `79.37%` (`300/378`) | `-2.12 pp` |

## Receipt Output

```bash
python3 benchmark.py --json
```

Attach `receipt.github_pr_badge` or `receipt.sha256` to pull requests or evaluation logs for deterministic verification.
