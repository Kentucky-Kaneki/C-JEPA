"""
Script to extract and log component-level reward traces (LWF, ASF, RIA, Action Costs)
across CAGE 4 multi-agent defense episodes.
Resolves IEEE TIFS Reviewer critique on Section VI-A & VI-C regarding missing
reward component attribution.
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

from CybORG import CybORG
from CybORG.Simulator.Scenarios import EnterpriseScenarioGenerator
from CybORG.Agents import SleepAgent, EnterpriseGreenAgent, FiniteStateRedAgent
from CybORG.Agents.Wrappers.EnterpriseMAE import EnterpriseMAE
from CybORG.Simulator.Actions.GreenActions import GreenAccessService, GreenLocalWork
from CybORG.Simulator.Actions.AbstractActions.Impact import Impact

from run_cage4_controller_ablation import (
    build_ablation_defender_team,
    calibrate_all_gates,
    CAGE4ReactiveDefender,
    CAGE4SleepDefender,
)


def run_reward_trace_campaign(episodes: int = 30, steps: int = 30, base_seed: int = 42, device: str = "cpu"):
    print("[+] Calibrating nominal gates...", flush=True)
    calib_data = calibrate_all_gates(num_episodes=5, steps=steps, seed=1001, device=device)

    defenders = {
        "jepa": build_ablation_defender_team("jepa", calib_data, device=device),
        "reactive": CAGE4ReactiveDefender(restore_cooldown_steps=2),
        "sleep": CAGE4SleepDefender(),
    }

    all_episodes = []
    all_traces = []

    for def_key, defender in defenders.items():
        print(f"\n>>> Running Reward Component Extraction for [{def_key.upper()}]...", flush=True)
        defender.end_episode()

        for ep in range(1, episodes + 1):
            ep_seed = base_seed + ep * 101
            sg = EnterpriseScenarioGenerator(
                blue_agent_class=SleepAgent,
                green_agent_class=EnterpriseGreenAgent,
                red_agent_class=FiniteStateRedAgent,
                steps=steps,
            )
            cyborg = CybORG(sg, "sim", seed=ep_seed)
            env = EnterpriseMAE(cyborg)
            brm = cyborg.environment_controller.team_reward_calculators["Blue"]["BlueRewardMachine"]

            orig_calc = brm.calculate_reward
            current_step_breakdown = {"LWF": 0, "ASF": 0, "RIA": 0}

            def make_instrumented_calc():
                def instrumented_calc(current_state, action_dict, agent_obs, done, state):
                    phase_rewards = brm.get_phase_rewards(state.mission_phase)
                    lwf, asf, ria = 0, 0, 0
                    for agent_name, act in action_dict.items():
                        if not act:
                            continue
                        act = act[0]
                        if isinstance(act, Impact):
                            h = act.hostname
                        elif isinstance(act, (GreenAccessService, GreenLocalWork)):
                            h = state.ip_addresses[act.ip_address]
                        else:
                            continue
                        sub = state.hostname_subnet_map[h].value
                        sess = state.sessions[agent_name].values()
                        if len([s.ident for s in sess if s.active]) > 0:
                            succ = agent_obs[agent_name].observations[0].data["success"]
                            z_rew = phase_rewards[sub]
                            if "green" in agent_name and not succ:
                                if isinstance(act, GreenLocalWork):
                                    lwf += z_rew["LWF"]
                                elif isinstance(act, GreenAccessService):
                                    asf += z_rew["ASF"]
                            elif "red" in agent_name and succ and isinstance(act, Impact):
                                ria += z_rew["RIA"]
                    current_step_breakdown["LWF"] = lwf
                    current_step_breakdown["ASF"] = asf
                    current_step_breakdown["RIA"] = ria
                    return orig_calc(current_state, action_dict, agent_obs, done, state)
                return instrumented_calc

            brm.calculate_reward = make_instrumented_calc()

            obs, info = env.reset()
            defender.end_episode()

            agent_names = [f"blue_agent_{i}" for i in range(5)]
            action_labels = {a: env.action_labels(a) for a in agent_names}
            action_spaces = {a: env.action_space(a) for a in agent_names}

            ep_lwf, ep_asf, ep_ria = 0, 0, 0
            ep_restores = 0
            total_team_reward = 0.0

            for step in range(1, steps + 1):
                actions = defender.get_actions(obs, action_spaces, action_labels, info)

                for a, act_idx in actions.items():
                    if action_labels[a][act_idx].startswith("Restore"):
                        ep_restores += 1

                obs, rews, term, trunc, info = env.step(actions)
                step_team_rew = sum(rews.values())
                total_team_reward += step_team_rew

                c_lwf = current_step_breakdown["LWF"]
                c_asf = current_step_breakdown["ASF"]
                c_ria = current_step_breakdown["RIA"]

                ep_lwf += c_lwf
                ep_asf += c_asf
                ep_ria += c_ria

                all_traces.append({
                    "Defender": def_key.upper(),
                    "Episode": ep,
                    "Seed": ep_seed,
                    "Step": step,
                    "Team_Reward_Raw": step_team_rew,
                    "Native_Reward": step_team_rew / 5.0,
                    "LWF_Penalty": c_lwf,
                    "ASF_Penalty": c_asf,
                    "RIA_Penalty": c_ria,
                })

                if all(term.values()) or all(trunc.values()):
                    break

            all_episodes.append({
                "Defender": def_key.upper(),
                "Episode": ep,
                "Seed": ep_seed,
                "Total_Native_Return": round(total_team_reward / 5.0, 2),
                "Total_Restores": ep_restores,
                "Cumulative_LWF": ep_lwf,
                "Cumulative_ASF": ep_asf,
                "Cumulative_RIA": ep_ria,
            })

    out_dir = repo_root / "experiments" / "tifs_rebuttal"
    df_ep = pd.DataFrame(all_episodes)
    df_tr = pd.DataFrame(all_traces)

    ep_path = out_dir / "cage4_reward_component_episodes.csv"
    tr_path = out_dir / "cage4_reward_component_traces.csv"
    df_ep.to_csv(ep_path, index=False)
    df_tr.to_csv(tr_path, index=False)

    summary_rows = []
    for d_type in ["JEPA", "REACTIVE", "SLEEP"]:
        sub = df_ep[df_ep["Defender"] == d_type]
        summary_rows.append({
            "Defender": d_type,
            "Native_Return_Mean": round(sub["Total_Native_Return"].mean(), 2),
            "Native_Return_SEM": round(sub["Total_Native_Return"].sem(), 2),
            "Mean_Restores": round(sub["Total_Restores"].mean(), 1),
            "Mean_LWF_Penalty": round(sub["Cumulative_LWF"].mean(), 2),
            "Mean_ASF_Penalty": round(sub["Cumulative_ASF"].mean(), 2),
            "Mean_RIA_Penalty": round(sub["Cumulative_RIA"].mean(), 2),
        })

    df_sum = pd.DataFrame(summary_rows)
    sum_path = out_dir / "cage4_reward_component_summary.csv"
    df_sum.to_csv(sum_path, index=False)

    print(f"\n[+] Saved episode breakdown: {ep_path}")
    print(f"[+] Saved step traces: {tr_path}")
    print(f"[+] Saved summary: {sum_path}")
    print(df_sum.to_string(index=False))


if __name__ == "__main__":
    run_reward_trace_campaign(episodes=30, steps=30, base_seed=42)
