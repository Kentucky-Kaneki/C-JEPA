from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from run_cage4_revision import operational_servers, summarize
from cyber_jepa.agents.cage4_defender import (
    CAGE4ReactiveDefender,
    RESTORE_DURATION,
    ZoneJEPADefender,
)
from CybORG.Simulator.Actions import Restore


def test_restore_guard_matches_simulator_and_resets_between_episodes():
    labels = ["Sleep", "Restore operational_zone_a_subnet_user_host_0"]
    observation = np.zeros(92, dtype=np.float32)
    zone = ZoneJEPADefender("test", "blue_agent_1", alert_threshold=0, history_len=1)
    restore = Restore(session=0, agent="blue_agent_1", hostname=labels[1].split()[1])
    assert restore.duration == RESTORE_DURATION
    assert [zone.get_action(observation, action_labels=labels)
            for _ in range(RESTORE_DURATION + 3)] == [0, 1, 0, 0, 0, 0, 1, 0]
    zone.end_episode()
    assert zone.get_action(observation, action_labels=labels) == 0
    assert zone.get_action(observation, action_labels=labels) == 1


def test_reactive_guard_sends_sleep_during_restore():
    agent = "blue_agent_1"
    obs = np.zeros(92, dtype=np.float32)
    obs[44] = 1
    policy = CAGE4ReactiveDefender()
    labels = ["Sleep", "Restore operational_zone_a_subnet_user_host_0"]
    assert [policy.get_actions({agent: obs}, action_labels_dict={agent: labels})[agent]
            for _ in range(RESTORE_DURATION + 1)] == [1, 0, 0, 0, 0, 1]


def test_operational_server_matching_requires_a_complete_hostname():
    hosts = {"operational_server_host", "operational_zone_a_subnet_server_host_0",
             "operational_zone_b_subnet_server_host_12", "public_access_zone_subnet_server_host_0",
             "operational_zone_a_subnet_server_host_0_extra",
             "operational_zone_a_subnet_user_host_0"}
    assert operational_servers(hosts) == {
        "operational_server_host", "operational_zone_a_subnet_server_host_0",
        "operational_zone_b_subnet_server_host_12",
    }


def test_summarize_adds_pooled_bootstrap_sorted_by_family_and_seed():
    policies = ("sleep", "reactive", "original", "busy_guard",
                "recalibrated", "raw", "autoencoder", "jepa")
    records = []
    for family, offset in (("finite_state", 1.0), ("discovery", 2.0)):
        for seed in (2, 1):
            for policy in policies:
                ret = float(offset + seed) if policy == "busy_guard" else float(seed)
                records.append({
                    "family": family, "seed": seed, "policy": policy,
                    "native_return": ret, "dwell": 10.0, "operational_dwell": 0.0,
                    "operational_server_compromised": False, "requests": 0,
                    "accepted": 0, "executions": 0,
                    "executed_targeting_compromise": 0, "observed_clearances": 0,
                })
    out = summarize(records)
    assert set(out) == {"discovery", "finite_state", "pooled"}
    assert out["pooled"]["episodes_per_policy"] == 4
    pooled = out["pooled"]["paired"]["busy_guard_vs_original"]["native_return"]
    assert pooled["mean"] == 1.5
    deltas = np.array([2.0, 2.0, 1.0, 1.0])
    idx = np.random.default_rng(42).integers(4, size=(4000, 4))
    assert pooled["ci95"] == np.quantile(deltas[idx].mean(axis=1), [0.025, 0.975]).tolist()
