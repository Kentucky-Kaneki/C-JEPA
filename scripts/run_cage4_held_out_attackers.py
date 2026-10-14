"""
Closed-Loop Evaluation Against Held-Out Red Attack Families in CAGE 4.

Directly addresses the TIFS requirement:
"Demonstrating zero-day/unseen-family generalization requires a held-out attack-family/OOD evaluation."

Evaluates Cyber-JEPA, Reactive Defense, and Passive Defense against:
1. FiniteStateRedAgent (In-Distribution Standard Red)
2. DiscoveryFSRed (Held-Out Red Family: Aggressive Subnet & Service Discovery)
3. RandomSelectRedAgent (Held-Out Red Family: Stochastic Exploration & Exploitation)

Measures:
- Native CAGE 4 Team Return (Mean +- SEM)
- Crown Jewel (Operational Server) Compromise Rate (%)
- Mean Dwell Steps (Attacker persistence across enterprise hosts)
- Mean Compromised Hosts per Step
- Total Restorations & Remediation Precision (%)
"""

import json
from pathlib import Path
import sys
import time
import numpy as np
import pandas as pd
import torch

repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root / "src"))
sys.path.insert(0, str(repo_root / "scripts"))
sys.path.insert(0, str(repo_root / "external" / "cage-challenge-4"))

from CybORG import CybORG
from CybORG.Agents import (
    SleepAgent,
    EnterpriseGreenAgent,
    FiniteStateRedAgent,
    DiscoveryFSRed,
    RandomSelectRedAgent,
)
from CybORG.Simulator.Scenarios import EnterpriseScenarioGenerator
from CybORG.Agents.Wrappers.EnterpriseMAE import EnterpriseMAE

from cyber_jepa.agents.cage4_defender import (
    CAGE4CyberJEPADefender,
    CAGE4ReactiveDefender,
    CAGE4SleepDefender,
)
from run_cage4_controller_ablation import (
    calibrate_all_gates,
    build_ablation_defender_team,
)


def get_ground_truth_compromised_hosts(cyborg: CybORG) -> set[str]:
    """Inspect simulator state to find all hosts currently harboring Red sessions."""
    state = cyborg.environment_controller.state
    red_agents = [f"red_agent_{i}" for i in range(6)]
    compromised = set()
    for hostname, host in state.hosts.items():
        if any(len(host.sessions.get(r, [])) > 0 for r in red_agents):
            compromised.add(hostname)
    return compromised


def run_audited_episode(
    defender_team: any,
    red_agent_class: type,
    steps: int = 30,
    seed: int = 42,
) -> dict:
    sg = EnterpriseScenarioGenerator(
        blue_agent_class=SleepAgent,
        green_agent_class=EnterpriseGreenAgent,
        red_agent_class=red_agent_class,
        steps=steps,
    )
    cyborg = CybORG(sg, "sim", seed=seed)
    env = EnterpriseMAE(cyborg)

    obs, info = env.reset()
    if hasattr(defender_team, "end_episode"):
        defender_team.end_episode()

    agent_names = [f"blue_agent_{i}" for i in range(5)]
    action_labels = {a: env.action_labels(a) for a in agent_names}
    action_spaces = {a: env.action_space(a) for a in agent_names}
    info = {a: {} for a in agent_names}

    native_rewards = []
    dwell_steps_accum = 0
    comp_counts = []
    crown_jewel_ever = False
    total_restores = 0
    tp_restores = 0
    fp_restores = 0

    for step in range(1, steps + 1):
        comp_hosts_before = get_ground_truth_compromised_hosts(cyborg)
        comp_counts.append(len(comp_hosts_before))
        dwell_steps_accum += len(comp_hosts_before)

        if "operational_server_host" in comp_hosts_before:
            crown_jewel_ever = True

        actions = defender_team.get_actions(obs, action_spaces, action_labels, info)

        for a, act_idx in actions.items():
            lbl = action_labels[a][act_idx]
            if lbl.startswith("Restore"):
                total_restores += 1
                parts = lbl.split()
                target_host = parts[1] if len(parts) > 1 else ""
                is_comp = any(target_host in ch for ch in comp_hosts_before)
                if is_comp:
                    tp_restores += 1
                else:
                    fp_restores += 1

        obs, rews, term, trunc, info = env.step(actions)

        r_native = float(rews.get("blue_agent_0", 0.0))
        native_rewards.append(r_native)

        if all(term.values()) or (isinstance(trunc, dict) and all(trunc.values())):
            break

    if hasattr(defender_team, "end_episode"):
        defender_team.end_episode()

    return {
        "native_return": float(np.sum(native_rewards)),
        "crown_jewel_compromised": crown_jewel_ever,
        "mean_compromised_hosts": float(np.mean(comp_counts)) if comp_counts else 0.0,
        "total_dwell_steps": dwell_steps_accum,
        "total_restores": total_restores,
        "tp_restores": tp_restores,
        "fp_restores": fp_restores,
    }


def main():
    device = "cpu"
    episodes = 30
    steps = 30
    base_seed = 42

    print("[+] Step 1: Calibrating nominal gates on clean baseline traffic...", flush=True)
    calib = calibrate_all_gates(num_episodes=5, steps=steps, seed=1001, device=device)

    attack_families = {
        "FiniteStateRed_Standard": FiniteStateRedAgent,
        "DiscoveryFSRed_HeldOut": DiscoveryFSRed,
        "RandomSelectRed_HeldOut": RandomSelectRedAgent,
    }

    defender_builders = {
        "Cyber-JEPA": lambda: build_ablation_defender_team("jepa", calib, device),
        "Reactive": lambda: build_ablation_defender_team("reactive", calib, device),
        "Passive": lambda: build_ablation_defender_team("sleep", calib, device),
    }

    results = []
    out_dir = repo_root / "experiments" / "tifs_rebuttal"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 80)
    print("  CAGE 4 HELD-OUT ATTACK FAMILY EVALUATION (Zero-Day Generalization)")
    print("=" * 80, flush=True)

    for att_name, att_cls in attack_families.items():
        print(f"\n>>> Evaluating against Attack Family: [{att_name}] ({episodes} episodes)...", flush=True)
        for def_name, builder in defender_builders.items():
            ep_records = []
            for ep in range(episodes):
                seed = base_seed + ep * 101
                team = builder()
                rec = run_audited_episode(team, red_agent_class=att_cls, steps=steps, seed=seed)
                ep_records.append(rec)

            returns = [r["native_return"] for r in ep_records]
            dwells = [r["total_dwell_steps"] for r in ep_records]
            cj_comp = [1.0 if r["crown_jewel_compromised"] else 0.0 for r in ep_records]
            mean_comps = [r["mean_compromised_hosts"] for r in ep_records]
            tot_rest = sum(r["total_restores"] for r in ep_records)
            tot_tp = sum(r["tp_restores"] for r in ep_records)
            tot_fp = sum(r["fp_restores"] for r in ep_records)
            prec = (tot_tp / tot_rest * 100.0) if tot_rest > 0 else 0.0

            row = {
                "Attack_Family": att_name,
                "Defender": def_name,
                "Native_Return_Mean": round(float(np.mean(returns)), 2),
                "Native_Return_SEM": round(float(np.std(returns) / np.sqrt(len(returns))), 2),
                "Crown_Jewel_Compromise_Pct": round(float(np.mean(cj_comp) * 100.0), 1),
                "Mean_Dwell_Steps": round(float(np.mean(dwells)), 1),
                "Mean_Compromised_Hosts": round(float(np.mean(mean_comps)), 2),
                "Total_Restores": int(tot_rest),
                "Restores_Per_Ep": round(float(tot_rest / episodes), 1),
                "True_Positive_Restores": int(tot_tp),
                "False_Positive_Restores": int(tot_fp),
                "Remediation_Precision_Pct": round(prec, 2),
            }
            results.append(row)
            print(f"  [{def_name:10s}] Return: {row['Native_Return_Mean']:6.2f} +- {row['Native_Return_SEM']:4.2f} | CJ Comp: {row['Crown_Jewel_Compromise_Pct']:5.1f}% | Dwell: {row['Mean_Dwell_Steps']:5.1f} | Restores/ep: {row['Restores_Per_Ep']:4.1f} | Prec: {row['Remediation_Precision_Pct']:5.2f}%", flush=True)

    df = pd.DataFrame(results)
    csv_path = out_dir / "cage4_held_out_attackers.csv"
    df.to_csv(csv_path, index=False)
    print(f"\n[+] Saved Held-Out Attack Family CSV: {csv_path}")

    json_path = out_dir / "cage4_held_out_attackers.json"
    with open(json_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"[+] Saved Held-Out Attack Family JSON: {json_path}")


if __name__ == "__main__":
    main()
