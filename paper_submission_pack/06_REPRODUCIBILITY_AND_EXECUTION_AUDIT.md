# Reproducibility, Reliability & Replication Audit Protocol

> **Folder**: `paper_submission_pack/`  
> **Purpose**: Formal certification of experimental reproducibility, determinism, data integrity, and replication procedures for journal peer review.

---

## 1. Executive Certification of Scientific Reliability

All experiments, data pipelines, and benchmark scorecards in the Cyber-JEPA project have been conducted under **strict, auditable scientific reproducibility standards**:

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        REPRODUCIBILITY CERTIFICATION CHECKLIST                         │
├────────────────────────────────────────────────────────────────────────────────────────┤
│ [x] Deterministic Random Seeds: Fixed master seeds with arithmetic episode offsets     │
│ [x] Strict Information Boundaries: Zero simulator-state leakage into Blue observation  │
│ [x] Split-Group Isolation: Zero cross-contamination between train/val/test episodes    │
│ [x] Automated Unit & Integration Tests: 41/41 PyTest suites passing (100% success)     │
│ [x] Open Model Checkpoints: All weights saved with confirmed tensor dimension shapes    │
│ [x] Exact CLI Reproduction: Single-command script execution for all benchmark tables   │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Software & Compute Environment Specifications

| Component | Specification | Notes |
| :--- | :--- | :--- |
| **Operating System** | Windows 11 / Linux Compatible (POSIX Paths) | Audited on both PowerShell and Bash |
| **Python Runtime** | Python 3.13.7 (CPython) | Compatible with Python 3.10–3.13 |
| **Deep Learning Framework** | PyTorch 2.6.0+cu124 | Evaluated on CPU and CUDA |
| **RL / Gym Environment** | Gymnasium 1.0.0 & Gym 0.21.0 compatibility | Patched with `EnterpriseMAE` wrapper |
| **Cyber Simulation Testbeds** | CybORG 3.1 (`Scenario1b`, `Scenario2`) | CAGE Challenges 2 & 3 |
| **Enterprise Multi-Agent Gym** | TTCP CAGE Challenge 4 (`Scenario4`) | AAAI 2025 Enterprise Benchmark |
| **Scientific Stack** | NumPy 2.2.3, SciPy 1.15.2, scikit-learn 1.6.1 | Deterministic clustering & linear algebra |

---

## 3. Unit & Integration Test Suite Verification

The repository contains an automated test suite verifying mathematical invariants, tensor shapes, and policy behaviors. All **41 tests pass with zero failures**:

```bash
python -m pytest tests/test_jepa_defender.py tests/test_representations.py tests/test_models.py tests/test_phase7_failure_and_ood.py tests/test_splits_and_leakage.py
```

### Test Suite Execution Output:
```
============================= test session starts =============================
platform win32 -- Python 3.13.7, pytest-9.0.2, pluggy-1.6.0
rootdir: C:\Users\rohil\Documents\GenAI Micro Project\T-JEPA-test
collected 41 items

tests\test_jepa_defender.py ............                                 [ 29%]
tests\test_representations.py ......                                     [ 43%]
tests\test_models.py ........                                            [ 63%]
tests\test_phase7_failure_and_ood.py ............                        [ 92%]
tests\test_splits_and_leakage.py ...                                     [100%]

====================== 41 passed in 21.64s ====================================
```

---

## 4. Checkpoint & Artifact Manifest

All model weights and calibration manifolds required to replicate the results are checked into the repository:

| Artifact Path | File Size | Internal Tensors & Dimensions | Purpose |
| :--- | :---: | :--- | :--- |
| `experiments/phase6b/scale_25_flat/best.pt` | ~1.2 MB | `input_proj: [256, 100]`, `Transformer: 2L/4H`, `d_model: 64` | Zone Defenders (Agents 0–3, $D_{\text{obs}}=100$) |
| `experiments/phase6b/scale_100_flat/best.pt` | ~1.5 MB | `input_proj: [256, 400]`, `Transformer: 2L/4H`, `d_model: 64` | Headquarters Defender (Agent 4, $D_{\text{obs}}=400$) |
| `experiments/cage_eval/cage4_calibration.pt` | ~150 KB | Per-agent `clean_centroids: [6, 64]`, `mean/std`, `v_clean` | Calibrated nominal phase manifolds for CAGE 4 |
| `experiments/cage_eval/defender_calibration_scale_13.pt` | ~50 KB | `clean_centroids: [3, 64]`, `threshold: 0.4497`, `v_clean` | Calibrated nominal manifold for CAGE 2 & 3 |
| `experiments/cage_eval/cage4_benchmark_results.json` | 4.8 KB | 50 episodes $\times$ 3 defender teams raw step logs | Full raw benchmark logs for CAGE 4 Table 2 |
| `experiments/cage_eval/cage_benchmark_results.json` | 18.2 KB | 480 episodes raw step logs | Full raw benchmark logs for CAGE 2/3 Table 1 |

---

## 5. Turnkey CLI Execution Commands

To reproduce any benchmark table directly from source:

### 1. Reproduce CAGE 4 Enterprise Multi-Agent Benchmark (Table 2 & 3)
```bash
# Full 50-episode benchmark across Cyber-JEPA, Reactive, and Sleep
python scripts/run_cage4_multiagent_benchmark.py --episodes 50 --steps 30 --seed 42

# Fast 1-episode 5-step smoke test
python scripts/run_cage4_multiagent_benchmark.py --dry_run
```

### 2. Reproduce CAGE 4 Nominal Manifold Calibration
```bash
# Runs 5 clean nominal episodes (Red=Sleep, Green=EnterpriseGreenAgent) and generates K=6 centroids
python scripts/calibrate_cage4_defenders.py
```

### 3. Reproduce CAGE 2 & 3 Autonomous Defense Benchmark (Table 1)
```bash
# Evaluates 30 episodes per scenario/seed against B_line and Meander
python scripts/run_cage_defender_benchmark.py --episodes 30 --seed 1001
```

### 4. Reproduce Multi-Scale Zero-Day Out-of-Distribution Transfer (Appendix B)
```bash
python scripts/run_phase7b_multiscale_emergent_ood.py
```

### 5. Reproduce Multi-Scale Pretraining Sweeps (Appendix A)
```bash
python scripts/run_phase6b_detection_scaling.py
```

---

## 6. Deterministic Data Split Protocol

To eliminate data leakage, trajectory data collection utilizes deterministic arithmetic split groups:
- Trajectory collection enforces `split_group_id = episode_seed % 10`.
- Split groups $\{0, 1, 2, 3, 4, 5, 6\}$ are allocated to training; $\{7\}$ to validation; $\{8, 9\}$ strictly held out for testing.
- Verified in `experiments/phase3/phase3_cohort.sha256`: SHA-256 hash verified against dataset parquet arrays.
