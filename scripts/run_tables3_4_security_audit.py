"""
Script to evaluate and export ground-truth security metrics aligned directly
to Table III (Controller Ablation) and Table IV (Horizon Sweep).

Captures:
- Crown Jewel Compromise Rate (%)
- Mean Host Dwell Steps
- Total Restorations Issued
- True Positive Restores (TP: pre-action compromised host)
- False Positive Restores (FP: clean operational host)
- Remediation Precision (%)

Outputs:
- experiments/tifs_rebuttal/cage4_table3_security_aligned.csv
- experiments/tifs_rebuttal/cage4_table4_security_aligned.csv
- experiments/tifs_rebuttal/tables3_4_security_audit_results.json
"""

import json
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root / "src"))
sys.path.insert(0, str(repo_root / "scripts"))
sys.path.insert(0, str(repo_root / "external" / "cage-challenge-4"))

from run_cage4_controller_ablation import (
    build_ablation_defender_team,
    calibrate_all_gates,
    CAGE4ReactiveDefender,
    CAGE4SleepDefender,
)
from run_cage4_security_audit import (
    run_security_audited_episode,
)


def run_tables_3_and_4_security_audit(episodes: int = 30, base_seed: int = 42, device: str = "cpu"):
    print("[+] Step 1: Calibrating nominal gates...", flush=True)
    calib_data = calibrate_all_gates(num_episodes=5, steps=30, seed=1001, device=device)

    all_gates = ["jepa", "raw_telemetry", "autoencoder", "random_projection", "reactive", "sleep"]
    horizons = [10, 20, 30, 50, 75, 100]

    out_dir = repo_root / "experiments" / "tifs_rebuttal"
    out_dir.mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # PART 1: TABLE III - Controller Ablation Security Alignment (T = 30)
    # =========================================================================
    print("\n" + "=" * 80)
    print("  PART 1: TABLE III - Controller-Matched Representation Gate Security Audit (T=30)")
    print("=" * 80, flush=True)

    tab3_results = []
    tab3_episodes = []

    for gate in all_gates:
        print(f"\n>>> Auditing Gate: [{gate.upper()}] over {episodes} episodes...", flush=True)
        defender = build_ablation_defender_team(gate, calib_data, device=device)

        ep_records = []
        for ep in range(1, episodes + 1):
            seed = base_seed + ep * 101
            rec = run_security_audited_episode(defender, steps=30, seed=seed)
            rec["gate"] = gate.upper()
            rec["episode"] = ep
            rec["seed"] = seed
            ep_records.append(rec)
            tab3_episodes.append(rec)

        nat_rews = np.array([r["native_cyborg_reward"] for r in ep_records])
        dwells = np.array([r["total_dwell_steps"] for r in ep_records])
        cj_comps = np.array([1.0 if r["crown_jewel_compromised"] else 0.0 for r in ep_records])
        mean_comps = np.array([r["mean_compromised"] for r in ep_records])
        tot_rest = np.sum([r["total_restores"] for r in ep_records])
        tot_tp = np.sum([r["tp_restores"] for r in ep_records])
        tot_fp = np.sum([r["fp_restores"] for r in ep_records])
        agg_prec = float(tot_tp / tot_rest * 100.0) if tot_rest > 0 else 0.0

        tab3_results.append({
            "Gate_or_Baseline": gate.upper(),
            "Native_Return_Mean": round(float(np.mean(nat_rews)), 2),
            "Native_Return_SEM": round(float(np.std(nat_rews) / np.sqrt(len(nat_rews))), 2),
            "Crown_Jewel_Compromise_Rate_Pct": round(float(np.mean(cj_comps) * 100.0), 1),
            "Mean_Host_Dwell_Steps": round(float(np.mean(dwells)), 1),
            "Mean_Compromised_Hosts": round(float(np.mean(mean_comps)), 2),
            "Total_Restores": int(tot_rest),
            "Restores_Per_Episode": round(float(tot_rest / episodes), 1),
            "True_Positive_Restores": int(tot_tp),
            "False_Positive_Restores": int(tot_fp),
            "Remediation_Precision_Pct": round(agg_prec, 2),
        })

    df_tab3 = pd.DataFrame(tab3_results)
    tab3_csv_path = out_dir / "cage4_table3_security_aligned.csv"
    df_tab3.to_csv(tab3_csv_path, index=False)
    print(f"\n[+] Saved Table III Security-Aligned CSV: {tab3_csv_path}")
    print(df_tab3.to_string(index=False))

    # =========================================================================
    # PART 2: TABLE IV - Horizon Sensitivity Security Alignment (T in [10, 100])
    # =========================================================================
    print("\n" + "=" * 80)
    print("  PART 2: TABLE IV - Horizon Sensitivity Security Audit (T in [10, 100])")
    print("=" * 80, flush=True)

    tab4_results = []
    tab4_episodes = []

    horizon_defenders = ["jepa", "reactive", "sleep"]

    for T in horizons:
        print(f"\n>>> Auditing Horizon T = {T} steps...", flush=True)

        for d_key in horizon_defenders:
            defender = build_ablation_defender_team(d_key, calib_data, device=device)

            ep_records = []
            for ep in range(1, episodes + 1):
                seed = base_seed + ep * 101
                rec = run_security_audited_episode(defender, steps=T, seed=seed)
                rec["horizon"] = T
                rec["defender"] = d_key.upper()
                rec["episode"] = ep
                rec["seed"] = seed
                ep_records.append(rec)
                tab4_episodes.append(rec)

            nat_rews = np.array([r["native_cyborg_reward"] for r in ep_records])
            dwells = np.array([r["total_dwell_steps"] for r in ep_records])
            cj_comps = np.array([1.0 if r["crown_jewel_compromised"] else 0.0 for r in ep_records])
            tot_rest = np.sum([r["total_restores"] for r in ep_records])
            tot_tp = np.sum([r["tp_restores"] for r in ep_records])
            tot_fp = np.sum([r["fp_restores"] for r in ep_records])
            agg_prec = float(tot_tp / tot_rest * 100.0) if tot_rest > 0 else 0.0

            tab4_results.append({
                "Horizon_T": T,
                "Defender": d_key.upper(),
                "Native_Return_Mean": round(float(np.mean(nat_rews)), 2),
                "Native_Return_SEM": round(float(np.std(nat_rews) / np.sqrt(len(nat_rews))), 2),
                "Crown_Jewel_Compromise_Rate_Pct": round(float(np.mean(cj_comps) * 100.0), 1),
                "Mean_Host_Dwell_Steps": round(float(np.mean(dwells)), 1),
                "Total_Restores": int(tot_rest),
                "Restores_Per_Episode": round(float(tot_rest / episodes), 1),
                "True_Positive_Restores": int(tot_tp),
                "False_Positive_Restores": int(tot_fp),
                "Remediation_Precision_Pct": round(agg_prec, 2),
            })

    df_tab4 = pd.DataFrame(tab4_results)
    tab4_csv_path = out_dir / "cage4_table4_security_aligned.csv"
    df_tab4.to_csv(tab4_csv_path, index=False)
    print(f"\n[+] Saved Table IV Security-Aligned CSV: {tab4_csv_path}")

    # Master JSON record
    master_json_path = out_dir / "tables3_4_security_audit_results.json"
    with open(master_json_path, "w") as f:
        json.dump({
            "table3_controller_ablation": tab3_results,
            "table4_horizon_sensitivity": tab4_results,
        }, f, indent=2)

    print(f"[+] Saved Master JSON: {master_json_path}")


if __name__ == "__main__":
    run_tables_3_and_4_security_audit(episodes=30, base_seed=42, device="cpu")
