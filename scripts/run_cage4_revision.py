"""Evaluate CAGE 4 host localization and closed-loop defense on disjoint seed splits."""

import argparse
from collections import deque
from concurrent.futures import ProcessPoolExecutor
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import random
import warnings

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score
from sklearn.exceptions import ConvergenceWarning
from sklearn.neural_network import MLPRegressor
import torch

from run_cage4_multiagent_benchmark import (
    CAGE4CyberJEPADefender, CAGE4ReactiveDefender, CAGE4SleepDefender,
    CybORG, EnterpriseGreenAgent, EnterpriseMAE, EnterpriseScenarioGenerator,
    FiniteStateRedAgent, SleepAgent,
)
from CybORG.Agents import DiscoveryFSRed, RandomSelectRedAgent
from cyber_jepa.agents.cage4_defender import RESTORE_DURATION

FAMILIES = {"finite_state": FiniteStateRedAgent, "discovery": DiscoveryFSRed,
            "random_select": RandomSelectRedAgent}
RANKERS = ("raw", "autoencoder", "jepa")
HISTORY = 4
RESTORES_PER_ZONE = 2
OPERATIONAL_PREFIXES = ("operational_zone_a_subnet_server_host_",
                        "operational_zone_b_subnet_server_host_")
_WORKER_STATE = None


@dataclass
class ObservationWindow:
    zone: int
    step: int
    wide: np.ndarray
    local: np.ndarray
    targets: dict
    compromised: np.ndarray | None = None


def compromised_hosts(controller):
    state = controller.state
    return {session.hostname for agent, sessions in state.sessions.items()
            if agent.startswith("red_agent_") for session in sessions.values() if session.active}


def operational_servers(hosts):
    return {host for host in hosts if host == "operational_server_host"
            or any(host.startswith(prefix) and host[len(prefix):].isdigit()
                   for prefix in OPERATIONAL_PREFIXES)}


class HostObservations:
    def __init__(self, env, agents):
        self.history = {agent: deque(maxlen=HISTORY) for agent in agents}
        self.slots = {}
        for agent in agents:
            slots = {}
            for subnet_idx, subnet in enumerate(env.subnets(agent)):
                hosts = [host for host in env.hosts(agent)
                         if host.startswith(subnet + "_") and "router" not in host]
                if len(hosts) != 16:
                    raise ValueError("Unexpected CAGE 4 host-slot schema.")
                for host_idx, host in enumerate(hosts):
                    process = 28 + 59 * subnet_idx + host_idx
                    slots[host] = (process, process + 16)
            self.slots[agent] = slots

    def get(self, agent, obs, labels, mask, step):
        self.history[agent].append(obs.copy())
        if step <= HISTORY:
            return None
        targets = {label[8:]: idx for idx, (label, valid) in enumerate(zip(labels, mask))
                   if valid and label.startswith("Restore ")}
        if not targets:
            return None
        window = np.stack(self.history[agent])
        local = np.asarray([window[:, self.slots[agent][host]].ravel()
                            for host in targets], dtype=np.float32)
        zone = int(agent.rsplit("_", 1)[-1])
        roles = np.array([["_server_host_" in host, zone in (1, 3), zone == 4]
                          for host in targets])
        return ObservationWindow(zone, step, window, np.column_stack((local, roles)), targets)


def run_episode(seed, steps, family, team=None, models=None, variant=None, threshold=None,
                collect=False):
    random.seed(seed)
    np.random.seed(seed)
    scenario = EnterpriseScenarioGenerator(
        blue_agent_class=SleepAgent, green_agent_class=EnterpriseGreenAgent,
        red_agent_class=FAMILIES[family], steps=steps,
    )
    cyborg = CybORG(scenario, "sim", seed=seed)
    env = EnterpriseMAE(cyborg)
    controller = cyborg.environment_controller
    observations, info = env.reset()
    agents = list(observations)
    labels = {agent: env.action_labels(agent) for agent in agents}
    spaces = {agent: env.action_space(agent) for agent in agents}
    sleep = {agent: labels[agent].index("Sleep") for agent in agents}
    duration = {agent: [action.duration for action in env.actions(agent)] for agent in agents}
    observed = HostObservations(env, agents) if models or collect else None
    if team:
        team.end_episode()
    ready = dict.fromkeys(agents, 1)
    requested = dict.fromkeys(agents, 0)
    windows = []
    metrics = dict(seed=seed, family=family, steps=0, native_return=0., requests=0,
                   accepted=0, executions=0, requests_targeting_compromise=0,
                   executed_targeting_compromise=0, observed_clearances=0, dwell=0,
                   operational_dwell=0, operational_server_compromised=False)
    before = compromised_hosts(controller)
    for step in range(1, steps + 1):
        frames = {}
        if observed:
            for agent in agents:
                frame = observed.get(agent, observations[agent], labels[agent],
                                     info[agent]["action_mask"], step)
                if frame is not None:
                    frames[agent] = frame
        if team:
            actions = team.get_actions(observations, spaces, labels, info)
        else:
            actions = sleep.copy()
            eligible = [(agent, frame) for agent, frame in frames.items()
                        if step >= ready[agent] and requested[agent] < RESTORES_PER_ZONE]
            if eligible:
                for (agent, frame), scores in zip(eligible, models.score(
                        variant, [frame for _, frame in eligible])):
                    index = int(np.argmax(scores))
                    if scores[index] >= threshold:
                        actions[agent] = list(frame.targets.values())[index]
        for agent, frame in frames.items():
            if collect:
                frame.compromised = np.array([host in before for host in frame.targets])
                windows.append(frame)
        for agent, index in actions.items():
            label = labels[agent][index]
            if label.startswith("Restore "):
                metrics["requests"] += 1
                metrics["requests_targeting_compromise"] += int(label[8:] in before)
                if step >= ready[agent]:
                    metrics["accepted"] += 1
                    requested[agent] += 1
            if step >= ready[agent]:
                ready[agent] = step + duration[agent][index]
        observations, rewards, terminated, truncated, info = env.step(actions)
        after = compromised_hosts(controller)
        for agent in agents:
            for action in controller.action[agent]:
                if type(action).__name__ == "Restore":
                    metrics["executions"] += 1
                    metrics["executed_targeting_compromise"] += int(action.hostname in before)
                    metrics["observed_clearances"] += int(
                        action.hostname in before and action.hostname not in after)
        servers = operational_servers(after)
        metrics["native_return"] += rewards[agents[0]]
        metrics["dwell"] += len(after)
        metrics["operational_dwell"] += len(servers)
        metrics["operational_server_compromised"] |= bool(servers)
        metrics["steps"] = step
        before = after
        if all(terminated.values()) or all(truncated.values()):
            break
    return metrics, windows


class HostRankers:
    def __init__(self, zones):
        self.zones = [zones[f"blue_agent_{i}"] for i in range(5)]
        self.autoencoders = {}
        self.rankers = {}

    def context(self, variant, frames):
        result = np.empty((len(frames), 64), dtype=np.float32)
        for zone_index in {frame.zone for frame in frames}:
            indices = [i for i, frame in enumerate(frames) if frame.zone == zone_index]
            zone = self.zones[zone_index]
            windows = np.stack([[zone._normalize_and_pad(obs) for obs in frames[i].wide]
                                for i in indices])
            if variant == "jepa":
                result[indices] = zone.encode_window(windows)
            else:
                autoencoder = self.autoencoders[zone.obs_dim]
                flat = windows.reshape(len(indices), -1)
                result[indices] = np.tanh(flat @ autoencoder.coefs_[0] + autoencoder.intercepts_[0])
        return result

    def design(self, variant, frames):
        local = np.concatenate([frame.local for frame in frames])
        if variant == "raw":
            return local
        counts = [len(frame.targets) for frame in frames]
        return np.column_stack((local, np.repeat(self.context(variant, frames), counts, axis=0)))

    def fit(self, frames):
        training = {}
        for frame in frames:
            zone = self.zones[frame.zone]
            window = np.concatenate([zone._normalize_and_pad(obs) for obs in frame.wide])
            training.setdefault(zone.obs_dim, []).append(window)
        for width, windows in training.items():
            data = np.stack(windows)
            model = MLPRegressor(hidden_layer_sizes=(64,), activation="tanh", max_iter=35,
                                 random_state=42, batch_size=128)
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", category=ConvergenceWarning)
                model.fit(data, data)
            self.autoencoders[width] = model
        labels = np.concatenate([frame.compromised for frame in frames])
        for variant in RANKERS:
            model = HistGradientBoostingClassifier(
                max_iter=75, max_leaf_nodes=15, l2_regularization=1, random_state=42)
            model.fit(self.design(variant, frames), labels)
            self.rankers[variant] = model

    def score(self, variant, frames):
        scores = self.rankers[variant].predict_proba(self.design(variant, frames))[:, 1]
        boundaries = np.cumsum([len(frame.targets) for frame in frames[:-1]])
        return np.split(scores, boundaries)


def score_threshold(scored_episodes, goal):
    values = np.concatenate([scores for _, scores in scored_episodes])
    candidates = np.unique(np.r_[np.quantile(values, np.linspace(0, 1, 201)),
                                np.nextafter(values.max(), np.inf)])
    def achieved(threshold):
        total = 0
        for frames, scores in scored_episodes:
            ready = [0] * 5
            budget = [0] * 5
            for frame, score in zip(frames, scores):
                zone = frame.zone
                if score >= threshold and frame.step >= ready[zone] and budget[zone] < RESTORES_PER_ZONE:
                    total += 1
                    ready[zone] = frame.step + RESTORE_DURATION
                    budget[zone] += 1
        return total / len(scored_episodes)
    return min(((float(t), achieved(t)) for t in candidates),
               key=lambda pair: (abs(pair[1] - goal), -pair[0]))


def _summarize_cohort(records):
    fields = ("native_return", "dwell", "operational_dwell", "operational_server_compromised",
              "requests", "accepted", "executions", "executed_targeting_compromise", "observed_clearances")
    policies = {policy: sorted([record for record in records if record["policy"] == policy],
                               key=lambda r: (r["family"], int(r["seed"])))
                for policy in sorted({record["policy"] for record in records})}
    keys = [(r["family"], int(r["seed"])) for r in policies["sleep"]]
    assert all([(r["family"], int(r["seed"])) for r in rows] == keys for rows in policies.values())
    indices = np.random.default_rng(42).integers(len(keys), size=(4000, len(keys)))
    means = {key: {field: float(np.mean([r[field] for r in rows])) for field in fields}
             for key, rows in policies.items()}
    paired = {}
    for candidate, baseline in (("busy_guard", "original"), ("recalibrated", "sleep"),
                                ("jepa", "sleep"), ("jepa", "raw"), ("jepa", "autoencoder"),
                                ("raw", "sleep"), ("autoencoder", "sleep")):
        key = f"{candidate}_vs_{baseline}"
        paired[key] = {}
        for field in ("native_return", "dwell", "executions", "operational_dwell"):
            delta = np.array([a[field] - b[field] for a, b in
                              zip(policies[candidate], policies[baseline])])
            paired[key][field] = {"mean": float(delta.mean()), "ci95": np.quantile(
                delta[indices].mean(axis=1), [0.025, 0.975]).tolist()}
    return {"episodes_per_policy": len(keys), "means": means, "paired": paired}


def summarize(records):
    families = sorted({record["family"] for record in records})
    summary = {
        family: _summarize_cohort([record for record in records if record["family"] == family])
        for family in families
    }
    if len(families) > 1:
        summary["pooled"] = _summarize_cohort(records)
    return summary


def summarize_from_csv(output_dir):
    episodes_path = output_dir / "cage4_episodes.csv"
    summary_path = output_dir / "cage4_summary.json"
    int_fields = {
        "seed", "steps", "requests", "accepted", "executions",
        "requests_targeting_compromise", "executed_targeting_compromise",
        "observed_clearances", "dwell", "operational_dwell",
    }
    records = []
    with episodes_path.open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            record = dict(row)
            for field in int_fields:
                record[field] = int(record[field])
            record["native_return"] = float(record["native_return"])
            record["operational_server_compromised"] = (
                record["operational_server_compromised"].strip().lower() in ("1", "true", "yes")
            )
            records.append(record)
    report = json.loads(summary_path.read_text(encoding="utf-8"))
    report["closed_loop"] = summarize(records)
    summary_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def initialize_worker(calibration, models=None, thresholds=None):
    global _WORKER_STATE
    torch.set_num_threads(1)
    from_checkpoints = CAGE4CyberJEPADefender.from_checkpoints
    policies = {"sleep": CAGE4SleepDefender(), "reactive": CAGE4ReactiveDefender(),
                "original": from_checkpoints(suppress_busy_restores=False),
                "busy_guard": from_checkpoints(),
                "recalibrated": from_checkpoints(calibration_path=calibration)}
    if isinstance(models, tuple):
        autoencoders, rankers = models
        models = HostRankers(policies["recalibrated"].zone_defenders)
        models.autoencoders = autoencoders
        models.rankers = rankers
    _WORKER_STATE = policies, models, thresholds


def collect_episode(job):
    seed, steps, policy = job
    policies, _, _ = _WORKER_STATE
    return run_episode(seed, steps, "finite_state", team=policies[policy], collect=True)[1]


def evaluate_seed(job):
    seed, steps, family = job
    policies, models, thresholds = _WORKER_STATE
    results = []
    for policy, team in {**policies, **dict.fromkeys(RANKERS)}.items():
        result, frames = run_episode(
            seed, steps, family, team=team, models=models if policy in RANKERS else None,
            variant=policy, threshold=thresholds.get(policy, (None,))[0], collect=policy == "sleep",
        )
        result["policy"] = policy
        results.append((result, frames))
    return results


def evaluate(args):
    if min(args.train, args.development, args.episodes, args.workers) < 1:
        raise ValueError("Every split and the worker pool need at least one member.")
    if args.steps <= HISTORY + 1 or not 0 <= args.restores <= 5 * RESTORES_PER_ZONE:
        raise ValueError("The horizon and intervention target must permit valid host decisions.")
    torch.set_num_threads(1)
    args.output.mkdir(parents=True, exist_ok=True)
    calibration = args.output / "cage4_calibration.pt"
    if not calibration.is_file():
        raise FileNotFoundError(calibration)
    train_seeds = range(51001, 51001 + args.train)
    development_seeds = range(52001, 52001 + args.development)
    train_jobs = [(seed, args.steps, ("sleep", "busy_guard", "reactive")[i % 3])
                  for i, seed in enumerate(train_seeds)]
    development_jobs = [(seed, args.steps, "sleep") for seed in development_seeds]
    initialize_worker(calibration)
    if args.workers == 1:
        episodes = list(map(collect_episode, train_jobs + development_jobs))
    else:
        with ProcessPoolExecutor(args.workers, initializer=initialize_worker,
                                 initargs=(calibration,)) as executor:
            episodes = list(executor.map(collect_episode, train_jobs + development_jobs))
    frames = [frame for episode in episodes[:args.train] for frame in episode]
    print(f"Fitting on {len(frames)} zone windows from {args.train} episodes.", flush=True)
    policies, _, _ = _WORKER_STATE
    models = HostRankers(policies["recalibrated"].zone_defenders)
    models.fit(frames)
    development = episodes[args.train:]
    thresholds = {}
    for variant in RANKERS:
        scored = [(episode, np.array([s.max() for s in models.score(variant, episode)]))
                  for episode in development]
        thresholds[variant] = score_threshold(scored, args.restores)
    print(f"Development thresholds and restores per episode {thresholds}", flush=True)
    initialize_worker(calibration, models, thresholds)

    records, localization = [], {}
    with ProcessPoolExecutor(args.workers, initializer=initialize_worker,
                             initargs=(calibration, (models.autoencoders, models.rankers),
                                       thresholds)) as executor, (
        args.output / "cage4_episodes.csv"
    ).open("w", newline="", encoding="utf-8") as file:
        writer = None
        for family in args.families:
            test_windows = []
            first_seed = 61001 + 1000 * list(FAMILIES).index(family)
            jobs = [(seed, args.steps, family) for seed in range(first_seed, first_seed + args.episodes)]
            batches = (map(evaluate_seed, jobs) if args.workers == 1
                       else executor.map(evaluate_seed, jobs))
            for batch in batches:
                for result, episode in batch:
                    test_windows.extend(episode)
                    if writer is None:
                        writer = csv.DictWriter(file, fieldnames=list(result))
                        writer.writeheader()
                    writer.writerow(result)
                    records.append(result)
                file.flush()
                print(f"{family} seed {batch[0][0]['seed']} complete", flush=True)
            labels = [frame.compromised for frame in test_windows]
            positives = np.array([label.any() for label in labels])
            localization[family] = {}
            for variant in RANKERS:
                scores = models.score(variant, test_windows)
                hits = [label[np.argmax(score)] for score, label in zip(scores, labels)]
                flat_labels = np.concatenate(labels)
                localization[family][variant] = {
                    "windows_with_eligible_compromised_host": int(positives.sum()),
                    "top_host_recall_on_those_windows": float(np.mean(np.array(hits)[positives]))
                    if positives.any() else None,
                    "candidate_average_precision": float(average_precision_score(
                        flat_labels, np.concatenate(scores))) if flat_labels.any() else None,
                }
            report = {"train_seeds": list(train_seeds), "development_seeds": list(development_seeds),
                      "training_candidate_rows": sum(len(frame.targets) for frame in frames),
                      "training_positive_rows": sum(int(frame.compromised.sum()) for frame in frames),
                      "steps_configured": args.steps, "thresholds_and_development_rates": thresholds,
                      "per_zone_budget": RESTORES_PER_ZONE, "localization_on_sleep_traces": localization,
                      "closed_loop": summarize(records)}
            (args.output / "cage4_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("--output", type=Path, default=Path("experiments/cage_eval/revision"))
    command.add_argument("--train", type=int, default=36)
    command.add_argument("--development", type=int, default=14)
    command.add_argument("--episodes", type=int, default=30)
    command.add_argument("--steps", type=int, default=30)
    command.add_argument("--restores", type=float, default=3)
    command.add_argument("--workers", type=int, default=1)
    command.add_argument("--families", choices=FAMILIES, nargs="+", default=list(FAMILIES))
    command.add_argument("--summarize-only", action="store_true",
                         help="Recompute closed_loop per-family and pooled summaries from cage4_episodes.csv.")
    args = command.parse_args()
    if args.summarize_only:
        summarize_from_csv(args.output)
    else:
        evaluate(args)
