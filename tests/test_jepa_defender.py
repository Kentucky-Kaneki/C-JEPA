"""
Unit and integration tests for CyberJEPADefender agent.
"""

from pathlib import Path
import numpy as np
import pytest
import torch

from CybORG import CybORG
from CybORG.Agents import B_lineAgent, RedMeanderAgent
from CybORG.Agents.Wrappers import ChallengeWrapper
from CybORG.Simulator.Actions import Action, Remove, Restore, Sleep
from CybORG.Simulator.Scenarios import FileReaderScenarioGenerator

from cyber_jepa.agents.jepa_defender import CyberJEPADefender, TIER_PRIORITY
from cyber_jepa.data.collector import get_scenario1b_path
from cyber_jepa.env.action_mapper import ActionMapper
from cyber_jepa.models.jepa import CyberJEPA
from cyber_jepa.representations.flat import FlatVectorRepresentation



@pytest.fixture
def mock_model():
    """Create lightweight mock CyberJEPA model."""
    rep = FlatVectorRepresentation(obs_dim=52, hidden_dim=32, history_len=4)
    model = CyberJEPA(online_encoder=rep, hidden_dim=32, max_horizon=4)
    model.eval()
    return model


@pytest.fixture
def action_mapper():
    """Create ActionMapper from Scenario1b actions."""
    sc_path = get_scenario1b_path()
    sg = FileReaderScenarioGenerator(sc_path)
    cyborg = CybORG(scenario_generator=sg, agents={"Red": B_lineAgent()}, seed=42)
    env = ChallengeWrapper(agent_name="Blue", env=cyborg, max_steps=10)
    return ActionMapper(env.env.possible_actions)


def test_defender_initialization_defaults():
    agent = CyberJEPADefender(name="TestDefender", obs_dim=52, alert_threshold=0.50)
    assert agent.name == "TestDefender"
    assert agent.obs_dim == 52
    assert agent.alert_threshold == 0.50
    assert len(agent.obs_buffer) == 0
    assert agent.step_count == 0
    assert agent.clean_centroids is None
    assert agent.cooldowns == {}


def test_observation_ingestion_and_rolling(mock_model):
    agent = CyberJEPADefender(model=mock_model, obs_dim=52, history_len=4)

    # Initial ingestion should duplicate 4 times
    obs0 = np.ones(52, dtype=np.float32)
    agent._ingest_observation(obs0)
    assert len(agent.obs_buffer) == 4
    for item in agent.obs_buffer:
        assert np.allclose(item, obs0)

    # Subsequent ingestion should roll window
    obs1 = np.ones(52, dtype=np.float32) * 2.0
    agent._ingest_observation(obs1)
    assert len(agent.obs_buffer) == 4
    assert np.allclose(agent.obs_buffer[-1], obs1)
    assert np.allclose(agent.obs_buffer[0], obs0)


def test_phase_space_anomaly_scoring(mock_model):
    clean_centroids = np.random.randn(2, 32).astype(np.float32)
    probes = {
        "Op_Server0": (np.random.randn(32).astype(np.float32), 0.0),
        "User1": (np.random.randn(32).astype(np.float32), -1.0),
    }

    agent = CyberJEPADefender(
        model=mock_model,
        obs_dim=52,
        clean_centroids=clean_centroids,
        host_probes=probes,
        alert_threshold=0.50,
        velocity_weight=0.25,
    )

    obs = np.zeros(52, dtype=np.float32)
    diag = agent.evaluate_state(obs)

    assert "score" in diag
    assert "d_cluster" in diag
    assert "v_anomaly" in diag
    assert "host_probs" in diag
    assert "Op_Server0" in diag["host_probs"]
    assert 0.0 <= diag["host_probs"]["Op_Server0"] <= 1.0


def test_tactical_action_selection_logic():
    # Test action selection without running neural net (injecting diag)
    agent = CyberJEPADefender(alert_threshold=0.50, min_probe_prob=0.30)

    # Case 1: Below threshold -> Sleep
    agent.last_diagnostics = {"score": 0.30, "host_probs": {"Op_Server0": 0.8}}
    # Override evaluate_state to return this diag
    agent.evaluate_state = lambda obs: agent.last_diagnostics
    act_type, target = agent.select_action(np.zeros(52))
    assert act_type == "Sleep"
    assert target is None

    # Case 2: Above threshold with Op_Server0 breach -> Restore Op_Server0
    agent.last_diagnostics = {"score": 0.75, "host_probs": {"Op_Server0": 0.65, "User1": 0.90}}
    act_type, target = agent.select_action(np.zeros(52))
    assert act_type == "Restore"
    assert target == "Op_Server0"

    # Case 3: Above threshold with User breach only -> Remove User1
    agent.last_diagnostics = {"score": 0.60, "host_probs": {"User1": 0.80, "Op_Server0": 0.05}}
    act_type, target = agent.select_action(np.zeros(52))
    assert act_type == "Remove"
    assert target == "User1"


def test_cooldown_mechanism():
    agent = CyberJEPADefender(alert_threshold=0.50, min_probe_prob=0.30, restore_cooldown_steps=2)
    agent.last_diagnostics = {"score": 0.70, "host_probs": {"Op_Server0": 0.80, "Enterprise1": 0.70}}
    agent.evaluate_state = lambda obs: agent.last_diagnostics

    # First trigger targets Op_Server0 and sets cooldown
    act1, host1 = agent.select_action(np.zeros(52))
    assert act1 == "Restore"
    assert host1 == "Op_Server0"
    assert agent.cooldowns["Op_Server0"] == 2

    # Second trigger: Op_Server0 is on cooldown, should target Enterprise1
    act2, host2 = agent.select_action(np.zeros(52))
    assert act2 == "Restore"
    assert host2 == "Enterprise1"


def test_episode_boundary_reset():
    agent = CyberJEPADefender(obs_dim=52)
    agent.obs_buffer.append(np.zeros(52))
    agent.cooldowns["Op_Server0"] = 2
    agent.step_count = 15
    agent.prev_norm_z = np.ones(32)

    agent.end_episode()

    assert len(agent.obs_buffer) == 0
    assert len(agent.cooldowns) == 0
    assert agent.step_count == 0
    assert agent.prev_norm_z is None


def test_action_mapper_integration(action_mapper):
    agent = CyberJEPADefender(action_mapper=action_mapper, alert_threshold=0.50)
    agent.last_diagnostics = {"score": 0.70, "host_probs": {"Op_Server0": 0.90}}
    agent.evaluate_state = lambda obs: agent.last_diagnostics

    idx = agent.get_action_index(np.zeros(52))
    assert 0 <= idx < action_mapper.num_actions

    spec = action_mapper.resolve(idx)
    assert spec.action_type == "Restore"
    assert spec.target_host == "Op_Server0"

    action_obj = agent.get_action(np.zeros(52))
    assert isinstance(action_obj, Action)
    assert getattr(action_obj, "hostname", "") == "Op_Server0"


def test_from_checkpoint_and_calibration():
    ckpt_path = Path("experiments/phase6b/scale_13_flat/best.pt")
    calib_path = Path("experiments/cage_eval/defender_calibration_scale_13.pt")

    if not ckpt_path.exists() or not calib_path.exists():
        pytest.skip("Checkpoint or calibration file not present for live integration test.")

    agent = CyberJEPADefender.from_checkpoint(
        checkpoint_path=ckpt_path,
        calibration_path=calib_path,
    )
    assert agent.model is not None
    assert agent.clean_centroids is not None
    assert agent.clean_centroids.shape == (2, 64)
    assert len(agent.host_probes) > 0
    assert agent.clean_mean_velocity > 0.0


def test_single_ingestion_guard_per_step(mock_model):
    agent = CyberJEPADefender(model=mock_model, obs_dim=52, history_len=4)
    obs = np.ones(52, dtype=np.float32)

    # Initial ingestion populates buffer with 4 copies, step_count = 1
    diag1 = agent.evaluate_state(obs)
    assert agent.step_count == 1
    assert len(agent.obs_buffer) == 4

    # Calling evaluate_state again without an intervening action must not re-ingest
    diag2 = agent.evaluate_state(obs)
    assert agent.step_count == 1
    assert diag1 == diag2

    # Calling select_action also reuses the existing evaluation
    act_type, target = agent.select_action(obs)
    assert agent.step_count == 1

    # Calling get_action_index marks the step completed
    idx = agent.get_action_index(obs)
    assert agent._step_evaluated is False

    # Next observation should now advance step_count to 2
    obs2 = np.ones(52, dtype=np.float32) * 2.0
    diag3 = agent.evaluate_state(obs2)
    assert agent.step_count == 2


def test_missing_calibration_file_raises():
    with pytest.raises(FileNotFoundError, match="Calibration file not found"):
        CyberJEPADefender.from_checkpoint(
            checkpoint_path="experiments/phase6b/scale_13_flat/best.pt",
            calibration_path="non_existent_calibration_file.pt",
        )


@pytest.mark.parametrize("red_agent_cls", [B_lineAgent, RedMeanderAgent])
def test_closed_loop_cyborg_smoke(action_mapper, red_agent_cls):
    sc_path = get_scenario1b_path()
    sg = FileReaderScenarioGenerator(sc_path)
    cyborg = CybORG(scenario_generator=sg, agents={"Red": red_agent_cls()}, seed=42)
    env = ChallengeWrapper(agent_name="Blue", env=cyborg, max_steps=5)

    agent = CyberJEPADefender(
        action_mapper=action_mapper,
        alert_threshold=0.50,
        obs_dim=52,
    )
    agent.end_episode()

    obs = env.reset()
    for _ in range(5):
        act_idx = agent.get_action_index(obs)
        assert 0 <= act_idx < env.action_space.n
        obs, reward, done, info = env.step(act_idx)
        assert isinstance(reward, (int, float))
        if done:
            break

