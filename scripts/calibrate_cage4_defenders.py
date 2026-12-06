"""Fit and verify CAGE 4 zone alert thresholds on independent nominal episodes."""

import argparse
from collections import deque
import json
from pathlib import Path
import random

import numpy as np
import torch
from sklearn.cluster import KMeans

from run_cage4_multiagent_benchmark import (
    CAGE4CyberJEPADefender, CybORG, EnterpriseGreenAgent, EnterpriseMAE,
    EnterpriseScenarioGenerator, SleepAgent,
)


def nominal_episodes(seeds, steps):
    episodes = []
    for seed in seeds:
        random.seed(seed)
        np.random.seed(seed)
        scenario = EnterpriseScenarioGenerator(
            blue_agent_class=SleepAgent, green_agent_class=EnterpriseGreenAgent,
            red_agent_class=SleepAgent, steps=steps,
        )
        env = EnterpriseMAE(CybORG(scenario, "sim", seed=seed))
        observations, _ = env.reset()
        traces = {agent: [] for agent in observations}
        actions = {agent: env.action_labels(agent).index("Sleep") for agent in traces}
        for _ in range(steps):
            for agent, trace in traces.items():
                trace.append(observations[agent].copy())
            observations, _, term, trunc, _ = env.step(actions)
            if all(term.values()) or all(trunc.values()):
                break
        episodes.append(traces)
    return episodes


def normalized_windows(zone, trace):
    first = zone._normalize_and_pad(trace[0])
    history = deque([first] * zone.history_len, maxlen=zone.history_len)
    windows = [np.stack(history)]
    for observation in trace[1:]:
        history.append(zone._normalize_and_pad(observation))
        windows.append(np.stack(history))
    return np.stack(windows)


def eligible_scores(zone, episodes):
    scores = []
    for episode in episodes:
        zone.end_episode()
        for observation in episode[zone.agent_id]:
            score = zone.evaluate_state(observation)["score"]
            if zone.step_count > zone.history_len:
                scores.append(score)
    return np.asarray(scores)


def run_calibration(output, device="cpu", episodes=12, steps=30, seed=41001):
    if episodes < 1 or steps < 7:
        raise ValueError("Calibration needs at least one episode per split and seven steps.")
    torch.set_num_threads(1)
    splits = [list(range(seed + offset * episodes, seed + (offset + 1) * episodes))
              for offset in range(3)]
    fit, calibration, check = (nominal_episodes(seeds, steps) for seeds in splits)
    team = CAGE4CyberJEPADefender.from_checkpoints(calibration_path=output, device=device)
    result, counts = {}, {}
    for agent, zone in team.zone_defenders.items():
        traces = [episode[agent] for episode in fit]
        flat = np.concatenate(traces).astype(np.float32)
        zone.normalizer_mean = flat.mean(axis=0)
        zone.normalizer_std = flat.std(axis=0)
        zone.normalizer_std[zone.normalizer_std < 1e-4] = 1.0
        zone.velocity_weight = 0.25
        latents = [zone.encode_window(normalized_windows(zone, trace)) for trace in traces]
        unit = [z / np.maximum(1e-12, np.linalg.norm(z, axis=1, keepdims=True)) for z in latents]
        eligible = np.concatenate([z[zone.history_len:] for z in unit])
        centers = KMeans(n_clusters=min(6, len(np.unique(eligible, axis=0))),
                         random_state=42, n_init=10).fit(eligible).cluster_centers_
        zone.clean_centroids = centers / np.maximum(1e-12, np.linalg.norm(centers, axis=1, keepdims=True))
        velocity = np.concatenate([
            np.clip(1 - (z[1:] * z[:-1]).sum(axis=1)[zone.history_len - 1:], 0, 2)
            for z in unit
        ])
        zone.clean_mean_velocity = max(1e-4, float(velocity.mean()))
        scores = eligible_scores(zone, calibration)
        # Online alerts use >=. A threshold just above the quantile excludes tied scores.
        quantile = np.quantile(scores, 0.95, method="higher")
        zone.alert_threshold = float(np.nextafter(quantile, np.inf))
        measured = eligible_scores(zone, check)
        counts[agent] = {
            "threshold": zone.alert_threshold,
            "calibration_alerts": int((scores >= zone.alert_threshold).sum()),
            "calibration_decisions": len(scores),
            "check_alerts": int((measured >= zone.alert_threshold).sum()),
            "check_decisions": len(measured),
        }
        result[agent] = {
            "normalizer_mean": zone.normalizer_mean,
            "normalizer_std": zone.normalizer_std,
            "target_dim": zone.obs_dim,
            "clean_centroids": zone.clean_centroids,
            "clean_mean_velocity": zone.clean_mean_velocity,
            "velocity_weight": zone.velocity_weight,
            "alert_threshold": zone.alert_threshold,
        }

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(result, output)
    metrics = {"fit_seeds": splits[0], "calibration_seeds": splits[1],
               "check_seeds": splits[2], "agents": counts}
    output.with_suffix(".json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path("experiments/cage_eval/revision/cage4_calibration.pt"))
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()
    run_calibration(args.output, args.device)
