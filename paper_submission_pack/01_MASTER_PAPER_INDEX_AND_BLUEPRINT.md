# Master Paper Index, Section Blueprints & Publication Roadmap

> **Folder**: `paper_submission_pack/`  
> **Target Use**: Upload directly to Prism / OpenAI for automated or interactive paper drafting.  
> **Target Venues**: IEEE Transactions on Information Forensics and Security (TIFS), IEEE S&P, USENIX Security, AAAI 2026, NeurIPS.

---

## 1. Directory File Map

| File Name | Primary Section in Manuscript | Contents & Purpose |
| :--- | :--- | :--- |
| **`00_RESEARCH_COMPENDIUM_ALL_IN_ONE.md`** | **Complete Paper (All Sections)** | Unified master dossier containing the full story, theory, architecture, tables, and discussion in a single self-contained document. |
| **`01_MASTER_PAPER_INDEX_AND_BLUEPRINT.md`** | **Drafting Guide & Front Matter** | This document: section-by-section drafting plan, hypotheses, target journal selection, and narrative strategy. |
| **`02_THEORY_PROBLEM_FORMULATION_AND_INGESTION.md`** | **Section 3 (Formulation) & Section 4 (Ingestion)** | Dec-POMDP mathematical modeling, feature staticity collapse proof, Flat Vector $H=4$ representation, hierarchical pooling rank collapse proof, zero-padding adaptation. |
| **`03_SYSTEM_ARCHITECTURE_AND_OPERATIONAL_MECHANICS.md`** | **Section 4 (Methodology & Policy Coupling)** | Kinematic phase-space anomaly scoring ($S_t$), spherical $K$-Means ($K=6$), cooldown damping ($\Delta=2$), zone remediation priority, CAGE 4 telemetry flag parsing. |
| **`04_MAIN_PAPER_BENCHMARK_RESULTS.md`** | **Section 5 (Empirical Evaluation)** | Curated headline tables: CAGE 2 & 3 (480 eps), CAGE 4 (50 eps, $p < 0.005$), competition leaderboard comparison (CardiffUni, Punch Cyber, Cybermonic), and latency. |
| **`05_SUPPLEMENTARY_EVIDENCE_AND_ABLATIONS.md`** | **Appendix / Supplementary Material** | Scale-1 to Scale-100 pretraining curves, OOD transfer matrices, per-agent reward tables, hyperparameter ablations ($H, w_v, K, \Delta$), and scenario specifications. |
| **`06_REPRODUCIBILITY_AND_EXECUTION_AUDIT.md`** | **Reproducibility Checklist & Experimental Protocol** | Deterministic seeds, CLI execution commands, checkpoint verification, and 41/41 unit test audit proof. |
| **`07_RELATED_WORK_AND_BIBTEX_LIBRARY.md`** | **Section 2 (Related Work) & References** | Complete BibTeX library, 7-pillar literature synthesis, and formal methodological comparison matrices. |

---

## 2. Section-by-Section Manuscript Blueprint

### Section 1: Introduction (Target: ~2 pages)
- **Opening**: The asymmetry of enterprise cyber defense in partially observable networks.
- **The Core Problem**: Why model-free RL (PPO, QMIX) and reconstructive world models (DreamerV1–V3) fail in cyber domains.
  - Reconstructive collapse due to $>90\%$ feature staticity.
  - The false-alarm penalty dilemma: over-intervention triggering massive Local Work Fail (LWF) penalties on benign enterprise users.
- **The Proposed Solution (Cyber-JEPA)**:
  - Latent-space predictive world model with EMA target encoders.
  - Spherical kinematic manifold anomaly detection ($d_{\text{cluster}} + v_{\text{anomaly}}$).
  - Cost-aware decentralized policy gating ($97.3\%$ sleep efficiency).
- **Core Scientific Hypotheses**:
  - $H_1$: Temporal history windowing ($H=4$) with EMA stop-gradients prevents representation collapse without negative sampling or observation decoders.
  - $H_2$: Coarse spatial pooling induces dimensional rank collapse, whereas flat temporal representations preserve geometric richness.
  - $H_3$: Self-supervised phase-space manifold gating resolves the multi-agent false-alarm dilemma, outperforming both reactive heuristics and model-free MARL.
- **Summary of Contributions**: The four core contributions.

### Section 2: Related Work & Positioning (Target: ~1.5 pages)
- Self-Supervised JEPAs (I-JEPA, V-JEPA, T-JEPA, A-JEPA).
- Model-Based RL & World Models (DreamerV1–V3, MuZero, SimPLe).
- Autonomous Cyber Defense & CAGE Challenges 1–4.
- Comparison with CAGE 4 Competition Entrants (CardiffUni, Punch Cyber, Cybermonic).

### Section 3: Problem Formulation: Enterprise Cyber Dec-POMDP (Target: ~1.5 pages)
- Formal mathematical Dec-POMDP tuple: $\langle \mathcal{N}, \mathcal{S}, \{\mathcal{A}_i\}, \mathcal{P}, \{\mathcal{R}_i\}, \{\Omega_i\}, \mathcal{O}, \gamma \rangle$.
- Asymmetric observation structures (92-dim vs. 210-dim).
- Enterprise reward mechanics (RIA, ASF, LWF) and operational cost asymmetry.

### Section 4: The Cyber-JEPA Architecture & Defense Policy (Target: ~3 pages)
- Ingestion pipeline: Z-score normalization, zero-padding adaptation, sliding-window history ($H=4$).
- Latent predictive dynamics: Online encoder, action predictor, EMA target encoder, stop-gradient.
- Theoretical & empirical proof of hierarchical pooling rank collapse.
- Phase-space kinematic manifold scoring ($S_t$).
- Operational policy coupling: Cooldown damping, zone-differentiated remediation, telemetry separation.

### Section 5: Experimental Evaluation (Target: ~3 pages)
- Experiment 1: CAGE Challenge 2 & 3 Benchmark (Crown Jewel Preservation: 100% Meander, 90% B_line).
- Experiment 2: CAGE Challenge 4 Enterprise Multi-Agent Benchmark (50 episodes, $p < 0.005$ vs Reactive).
- Experiment 3: Head-to-Head Comparison with CAGE 4 Competition Leaders.
- Experiment 4: Latent Representation Rank Diagnostics & Real-Time Decision Latency.

### Section 6: Discussion, Operational Deployment & Limitations (Target: ~1 page)
- Zero-bandwidth decentralized scaling across network enclaves.
- Real-time tactical deployment on commodity CPUs.
- Limitations: Dynamic IP churn, encrypted payload inspection.

### Section 7: Conclusion (Target: ~0.5 pages)
- Summary of findings and forward-looking research directions.

---

## 3. Publication Target Venues & Strategy

1. **Top Security Venues (IEEE S&P, ACM CCS, USENIX Security)**:
   - Emphasize: Real-world operational constraints (LWF penalties, false alarms), decentralized enclave boundaries, 100% Crown Jewel preservation, and defense against zero-day lateral killchains.
2. **Top AI Venues (AAAI 2026, NeurIPS 2026, ICML)**:
   - Emphasize: The paradigm shift from reconstructive world models (Dreamer) to latent JEPAs in discrete static spaces, the mathematical proof of hierarchical pooling rank collapse, and decentralized MARL coordination without communication.
3. **Top Journals (IEEE TIFS, IEEE TDSC, AI Magazine)**:
   - Full unified submission including all multi-scale pretraining sweeps (Scale 1–100), full CAGE 2–4 lineages, and complete appendices.
