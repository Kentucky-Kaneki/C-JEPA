# IEEE TIFS Empirical Rebuttal & Decisive Benchmark Suite

> **Target Venue**: IEEE Transactions on Information Forensics and Security (TIFS) / Top-Tier Q1 Venues  
> **Repository Branch**: `feat/tifs-decisive-experiments`  
> **Scope**: Decisive empirical validation, causal disentanglement, multi-seed stability, and ground-truth security audit directly addressing rigorous reviewer criticisms.

---

## 1. Overview and Scope

This directory contains the complete experimental campaign designed to address the six central methodological critiques raised against self-supervised deep learning for autonomous cyber defense:

1. **Causal Attribution (Representation vs. Controller)**: Proving whether observed performance stems from the learned predictive latent space or mere heuristic controller rules.
2. **The "Horizon Dilemma"**: Explaining why passive defense (`SleepAgent`) superficially scores high in short horizons ($T \le 30$) and proving that passive defense collapses monotonically over extended enterprise operational horizons ($T \to 100$).
3. **Multi-Seed Optimization Stability**: Demonstrating that representation geometry and downstream defensive efficacy are invariant across independent training runs ($N=3$ seeds), refuting cherry-picked weights.
4. **Telemetry Dilution & Unsupervised Detection**: Validating that self-supervised phase-space kinematics detect zero-day intrusions without labels across a $100\times$ feature dilution factor ($5$ to $500$ hosts).
5. **Security Illusion of Passive Defense & Remediation Precision**: Interrogating CybORG internal simulator ground truth to expose adversary dwell time and Crown Jewel compromise rates, comparing true vs. false restoration precision.
6. **Action-Conditioning Causal Ablation**: Evaluating whether conditioning the latent predictor on defender action sequences during pretraining actively improves representation structure and downstream defense.

---

## 2. Experimental Pillars Summary

```
┌───────────────────────────────────────────────────────────────────────────────────┐
│                    IEEE TIFS EMPIRICAL REBUTTAL CAMPAIGN                          │
├─────────────────────┬─────────────────────┬───────────────────┬───────────────────┤
│ Pillar 1: Horizons  │ Pillar 2: Causality │ Pillar 3: Seeds   │ Pillar 4: Dilution│
│ T ∈ [10, 100]       │ Invariant Controller│ Multi-Seed (3x)   │ 5 to 500 Hosts    │
│ Passive Collapses   │ JEPA > Raw (p=0.01) │ CV = 1.22% Return │ AUROC > 0.81      │
├─────────────────────┴─────────────────────┼───────────────────┴───────────────────┤
│ Pillar 5: Ground-Truth Security Audit     │ Pillar 6: Action Conditioning         │
│ Passive = 119.6 Dwell Steps (Illusion)    │ Pred Loss -14.5% (0.1357 vs. 0.1586)  │
│ JEPA cuts false restores by >50% (6.0% P) │ CAGE 4 Return: -12.67 vs. -13.40      │
└───────────────────────────────────────────┴───────────────────────────────────────┘
```

### Pillar 1: Long-Horizon Sweep & Crossover Analysis ($T \in [10, 100]$, $N=30$ per horizon)
- **Script**: `scripts/run_cage4_horizon_sweep.py`
- **Output**: [`horizon_sweep_results.json`](./horizon_sweep_results.json), [`HORIZON_SWEEP_SCORECARD.md`](./HORIZON_SWEEP_SCORECARD.md)
- **Finding**: At short horizons ($T \le 30$), restorations incur upfront penalties ($-0.88$/restore) that do not amortize before truncation. At $T=100$, passive defense collapses ($-94.70$), neutralizing any statistical gap against Cyber-JEPA ($p = 0.4758$, N.S.). Concurrently, Cyber-JEPA expands its lead over Reactive defense from $+0.60$ to **$+35.67$ points per episode** ($p = 0.0032$).

### Pillar 2: Controller-Matched Causal Representation Ablation ($N=50$)
- **Script**: `scripts/run_cage4_controller_ablation.py`
- **Output**: [`controller_ablation_results.json`](./controller_ablation_results.json), [`CONTROLLER_ABLATION_SCORECARD.md`](./CONTROLLER_ABLATION_SCORECARD.md)
- **Finding**: Defending wrapper held strictly invariant (warmup=4, cooldown=2, role-based prioritization). Replacing Cyber-JEPA with Raw Telemetry degrades team return ($p = 0.0119$) and increases disruptive restorations by 21% (237 vs. 196). Untrained random projections are blind (0 restorations).

### Pillar 3: Multi-Seed Training Stability (Seeds 42, 43, 44)
- **Script**: `scripts/run_training_seed_variance.py`
- **Output**: [`training_seed_variance_results.json`](./training_seed_variance_results.json), [`TRAINING_SEED_VARIANCE_SCORECARD.md`](./TRAINING_SEED_VARIANCE_SCORECARD.md)
- **Finding**: Retrained from scratch on CUDA with independent calibration. Validation prediction loss: $0.1455 \pm 0.0097$ ($CV = 6.66\%$). Downstream CAGE 4 return: **$-12.53 \pm 0.15$ ($CV = 1.22\%$)**. Effective Rank: $12.57 \pm 1.16$. Wang-Isola Uniformity: $-2.8873 \pm 0.0143$.

### Pillar 4: Unsupervised Anomaly Detection under Telemetry Dilution
- **Artifact**: `experiments/phase7/phase7b_multiscale_results.json`
- **Finding**: K-Means distance + latent velocity anomaly scoring evaluated across 8 network scales ($5$ to $500$ hosts, 20 to 2,000 dimensions). Retains stable **AUROC of $0.81$–$0.89$ and PR-AUC of $0.73$–$0.85$** despite a $100\times$ feature dilution factor.

### Pillar 5: Ground-Truth Security & Precision Audit ($N=30$)
- **Script**: `scripts/run_cage4_security_audit.py`
- **Output**: [`security_audit_results.json`](./security_audit_results.json), [`SECURITY_AUDIT_SCORECARD.md`](./SECURITY_AUDIT_SCORECARD.md)
- **Finding**: Directly inspected internal CybORG simulator ground truth (`environment_controller.state.hosts`). `SleepAgent` scores high short-horizon return solely by abdicating security: it exhibits maximum dwell time (119.6 steps) and 76.7% Crown Jewel penetration unhindered. Reactive defense thrashes the network with 263 blind restorations at only 2.3% precision. Cyber-JEPA achieves 6.0% precision ($2.6\times$ higher), evicting intruders while cutting false restorations by over 50%.

### Pillar 6: Action-Conditioning Causal Ablation ($N=30$)
- **Script**: `scripts/run_action_conditioning_ablation.py`
- **Output**: [`action_conditioning_ablation_results.json`](./action_conditioning_ablation_results.json), [`ACTION_CONDITIONING_SCORECARD.md`](./ACTION_CONDITIONING_SCORECARD.md)
- **Finding**: Comparing Action-Conditioned Cyber-JEPA vs. Unconditioned JEPA (`JEPA-No-Action`) under identical architectures and seeds. Action conditioning cuts validation prediction error by **14.5%** ($0.1357$ vs. $0.1586$). This predictive advantage translates into superior CAGE 4 return ($-12.67$ vs. $-13.40$) and a 15% reduction in disruptive restorations (5.1 vs. 6.0/ep).

---

## 3. Directory File Map

| File Name | Format | Description |
| :--- | :---: | :--- |
| [`MASTER_TIFS_REBUTTAL_SCORECARD.md`](./MASTER_TIFS_REBUTTAL_SCORECARD.md) | Markdown | Master comprehensive scorecard integrating all 6 pillars into a single executive document. |
| [`HORIZON_SWEEP_SCORECARD.md`](./HORIZON_SWEEP_SCORECARD.md) | Markdown | Scorecard and analysis for the $T \in [10, 100]$ long-horizon crossover analysis. |
| [`horizon_sweep_results.json`](./horizon_sweep_results.json) | JSON | Raw episodic metrics, team returns, and statistical tests across horizons. |
| [`CONTROLLER_ABLATION_SCORECARD.md`](./CONTROLLER_ABLATION_SCORECARD.md) | Markdown | Scorecard for the controller-matched representation ablation ($N=50$). |
| [`controller_ablation_results.json`](./controller_ablation_results.json) | JSON | Raw returns, restorations, and paired $t$-test values for representation gates. |
| [`TRAINING_SEED_VARIANCE_SCORECARD.md`](./TRAINING_SEED_VARIANCE_SCORECARD.md) | Markdown | Scorecard for multi-seed training stability ($N=3$ runs). |
| [`training_seed_variance_results.json`](./training_seed_variance_results.json) | JSON | Loss trajectories, effective ranks, uniformities, and CAGE 4 returns per seed. |
| [`SECURITY_AUDIT_SCORECARD.md`](./SECURITY_AUDIT_SCORECARD.md) | Markdown | Scorecard for ground-truth host compromise, dwell time, and precision audit. |
| [`security_audit_results.json`](./security_audit_results.json) | JSON | Ground-truth dwell steps, true positives, false positives, and compromise rates. |
| [`ACTION_CONDITIONING_SCORECARD.md`](./ACTION_CONDITIONING_SCORECARD.md) | Markdown | Scorecard for action-conditioned vs. unconditioned JEPA ablation. |
| [`action_conditioning_ablation_results.json`](./action_conditioning_ablation_results.json) | JSON | Prediction loss, effective rank, uniformity, AUROC, and downstream return comparison. |

---

## 4. How to Reproduce All Experiments

All benchmarks are fully deterministic and executable via standard command-line interfaces:

```bash
# 1. Run Long-Horizon Sweep (T = 10, 20, 30, 50, 75, 100)
python scripts/run_cage4_horizon_sweep.py --episodes 30

# 2. Run Controller-Matched Representation Ablation
python scripts/run_cage4_controller_ablation.py --episodes 50

# 3. Run Multi-Seed Training Run Variance (Seeds 42, 43, 44)
python scripts/run_training_seed_variance.py --seeds 42 43 44 --epochs 5 --episodes 30 --device cuda

# 4. Run Ground-Truth Security & Precision Audit
python scripts/run_cage4_security_audit.py --episodes 30

# 5. Run Action-Conditioning Causal Ablation
python scripts/run_action_conditioning_ablation.py --epochs 5 --episodes 30 --device cuda
```

All runs require Python 3.11+, PyTorch 2.6+, and CybORG 3.1.
