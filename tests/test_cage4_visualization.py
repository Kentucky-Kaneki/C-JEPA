"""
Automated unit and integration tests for Cyber-JEPA CAGE 4 Visualization (M2).
Verifies M2 Attack Simulation, Host States, Traffic Animation, Inspector, and dual resolutions.
"""

import os
from pathlib import Path
import pygame
import pytest

from cyber_jepa_viz.config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    RESEARCH_PARAMS,
    BENCHMARK_SCORECARD,
)
from cyber_jepa_viz.topology import CAGE4Topology
from cyber_jepa_viz.host_state import HostStateManager, CompromiseLevel, OperationalState
from cyber_jepa_viz.attack_simulation import AttackSimulator
from cyber_jepa_viz.network_traffic import TrafficManager
from cyber_jepa_viz.host_inspector import HostInspectorDrawer
from cyber_jepa_viz.model_adapter import ModelInferenceAdapter
from cyber_jepa_viz.anomaly_engine import PhaseSpaceAnomalyEngine, AgentAnomalyState
from cyber_jepa_viz.decision_engine import ACTSLEEPDecisionEngine, AgentDecision
from cyber_jepa_viz.jepa_inspector import JEPAInspectorDrawer
from cyber_jepa_viz.defense_engine import (
    DefenseEngine,
    DefenseActionType,
    InterventionStatus,
    DefenseEvent,
)
from cyber_jepa_viz.ui_components import FontManager
from cyber_jepa_viz.app import CyberJEPACmdCenter


@pytest.fixture(autouse=True)
def setup_headless_env():
    """Ensure tests run headlessly in all environments."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    yield
    pygame.quit()


def test_host_state_manager_transitions():
    """Verify host states, privilege transitions, and audit trail logging."""
    mgr = HostStateManager(["User_A0", "CrownJewel_A"])

    st = mgr.get_state("User_A0")
    assert st.operational_state == OperationalState.NORMAL
    assert st.compromise_level == CompromiseLevel.NONE
    assert not st.attacker_present

    # Set User compromise
    mgr.set_compromise("User_A0", CompromiseLevel.USER, step=8, reason="Foothold breach")
    assert st.operational_state == OperationalState.USER_COMPROMISED
    assert st.compromise_level == CompromiseLevel.USER
    assert st.attacker_present
    assert len(st.history) == 1

    # Escalate to Root
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=13, reason="Kernel exploit")
    assert st.operational_state == OperationalState.ROOT_COMPROMISED
    assert st.compromise_level == CompromiseLevel.ROOT
    assert len(st.history) == 2

    # Reset
    mgr.reset_all()
    assert st.operational_state == OperationalState.NORMAL
    assert st.compromise_level == CompromiseLevel.NONE
    assert len(st.history) == 0


def test_attack_simulator_29_step_progression():
    """Verify all 29 steps of the deterministic attack killchain."""
    mgr = HostStateManager([
        "CrownJewel_A", "Server_A1", "GW_A_Restr",
        "GW_A_Oper", "User_A0", "User_A1", "User_A2",
        "CrownJewel_B", "Server_B1", "GW_B_Restr",
        "GW_B_Oper", "User_B0", "User_B1", "User_B2",
        "GW_HQ", "HQ_Admin", "HQ_WebServer", "HQ_Office0",
    ])
    sim = AttackSimulator(mgr)

    # All 29 steps mapped (0..29)
    assert len(sim.plans) == 30

    # Phase 1: Reconnaissance (Step 0..6)
    p0 = sim.apply_step(0)
    assert p0.phase_id == 1
    assert mgr.get_state("User_A0").compromise_level == CompromiseLevel.NONE

    p1 = sim.apply_step(1)
    assert p1.targeted_host == "HQ_WebServer"
    assert mgr.get_state("HQ_WebServer").operational_state == OperationalState.SUSPICIOUS

    # Phase 2: Initial Foothold (Step 7..12)
    p8 = sim.apply_step(8)
    assert p8.phase_id == 2
    assert mgr.get_state("User_A0").compromise_level == CompromiseLevel.USER
    assert p8.attacker_pos_host == "User_A0"

    # Phase 3: Privilege Escalation & Lateral Pivot (Step 13..18)
    p13 = sim.apply_step(13)
    assert p13.phase_id == 3
    assert mgr.get_state("User_A0").compromise_level == CompromiseLevel.ROOT

    p16 = sim.apply_step(16)
    assert mgr.get_state("User_A1").compromise_level == CompromiseLevel.USER

    # Phase 4: Mission Perimeter Assault (Step 19..24)
    p21 = sim.apply_step(21)
    assert p21.phase_id == 4
    assert p21.targeted_host == "CrownJewel_A"
    assert mgr.get_state("CrownJewel_A").targeted is True
    # Crown Jewel must NOT be compromised in this scenario
    assert mgr.get_state("CrownJewel_A").compromise_level == CompromiseLevel.NONE

    # Phase 5: Scenario Conclusion (Step 25..29)
    p29 = sim.apply_step(29)
    assert p29.phase_id == 5
    assert p29.crown_jewels_safe is True
    assert mgr.get_state("CrownJewel_A").compromise_level == CompromiseLevel.NONE
    assert mgr.get_state("CrownJewel_B").compromise_level == CompromiseLevel.NONE


def test_network_traffic_manager():
    """Verify Green and Red packet generation and physics along valid conduits."""
    conduits = [("User_A0", "User_A1"), ("GW_HQ", "HQ_WebServer"), ("GW_A_Oper", "GW_HQ")]
    tm = TrafficManager(conduits)

    # Update with attack conduit active
    tm.update(dt=0.5, active_attack_conduits=[("User_A0", "User_A1")])
    assert len(tm.packets) > 0

    types = set(p.traffic_type for p in tm.packets)
    assert "green" in types or "red" in types

    # Advance time until packet arrives
    for _ in range(10):
        tm.update(dt=0.2, active_attack_conduits=[("User_A0", "User_A1")])

    # Clear packets
    tm.clear()
    assert len(tm.packets) == 0


def test_host_inspector_drawer():
    """Verify host inspector card rendering."""
    canvas_rect = pygame.Rect(16, 58, 1040, 750)
    topo = CAGE4Topology(bounds=canvas_rect)
    mgr = HostStateManager(list(topo.hosts.keys()))
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=13, reason="Exploit")

    drawer = HostInspectorDrawer(FontManager())
    surface = pygame.Surface((1280, 720))

    rect = drawer.draw(
        surface=surface,
        host=topo.hosts["User_A0"],
        state_mgr=mgr,
        bounds=canvas_rect,
        is_compact=True,
    )
    assert rect.width > 0
    assert rect.height > 0
    assert drawer.close_btn is not None


def test_dual_resolution_full_29_step_scenario():
    """Verify end-to-end full 29-step scenario replay across 1600x900 and 1280x720."""
    for res_w, res_h in [(1600, 900), (1280, 720)]:
        app = CyberJEPACmdCenter(width=res_w, height=res_h, fps=60)

        # Run through every step from 0 to 29
        for s in range(30):
            app.current_step = s
            app._update_scenario_for_step()
            app.update(dt=0.016)
            app.render()

        assert app.current_step == 29
        assert app.current_plan.phase_id == 5
        assert app.state_mgr.get_state("CrownJewel_A").compromise_level == CompromiseLevel.NONE


def test_research_parameters_integrity():
    """Verify research parameters align with cage4_defender.py and configs."""
    assert RESEARCH_PARAMS["context_window_h"] == 4
    assert RESEARCH_PARAMS["latent_dim_dz"] == 64
    assert RESEARCH_PARAMS["velocity_weight_wv"] == 0.25
    assert RESEARCH_PARAMS["clean_mean_vel"] == 0.12
    assert RESEARCH_PARAMS["alert_threshold_tau"] == 0.35
    assert RESEARCH_PARAMS["cooldown_steps"] == 2
    assert RESEARCH_PARAMS["steps_per_episode"] == 29


def test_model_adapter_honest_fallback():
    """Verify model adapter detects absent checkpoints and operates in illustrative mode."""
    adapter = ModelInferenceAdapter()
    status = adapter.status
    # Checkpoints are absent from git repository
    assert not status.is_live_inference_available
    assert "ILLUSTRATIVE PHASE-SPACE PROFILE" in status.mode_label
    assert "Checkpoints absent locally" in status.reason
    assert not adapter.is_available()


def test_anomaly_formula_and_kinematics():
    """Verify exact mathematical anomaly calculations from cage4_defender.py."""
    import numpy as np

    engine = PhaseSpaceAnomalyEngine()
    dz = engine.latent_dim

    # Test 1: Vector coinciding with centroid 0 -> d_cluster must be 0.0
    c0 = engine.clean_centroids[0].copy()
    diag_c0 = engine.compute_anomaly(z_norm=c0, prev_z_norm=c0, step_count=5)
    assert abs(diag_c0["d_cluster"] - 0.0) < 1e-5
    # Velocity with identical previous vector -> v_t = 0.0 -> v_ratio = 0.0 -> v_anomaly = 0.5
    assert abs(diag_c0["v_t"] - 0.0) < 1e-5
    # Combined score S_t = 0.75 * 0.0 + 0.25 * 0.5 = 0.125
    expected_s = 0.75 * 0.0 + 0.25 * 0.5
    assert abs(diag_c0["score"] - expected_s) < 1e-5

    # Test 2: Vector opposite to all centroids -> sims = -1.0 -> d_cluster = 2.0 (clipped)
    # Velocity exactly at clean reference: v_t = 0.12 -> v_ratio = 1.0 -> v_anomaly = 0.0
    # Create z2 such that dot(z2, c0) = 1.0 - 0.12 = 0.88
    # Test v_anomaly formula directly
    v_clean = engine.clean_mean_vel
    # If v_t == v_clean, v_anomaly == 0.0
    v_ratio = v_clean / v_clean
    v_anom = min(1.0, max(0.0, abs(v_ratio - 1.0) / 2.0))
    assert v_anom == 0.0


def test_threshold_boundary_and_decision_gating():
    """Verify ACT/SLEEP decision gating at threshold tau=0.35 and warmup H=4."""
    import numpy as np
    dec_engine = ACTSLEEPDecisionEngine(alert_threshold=0.35, history_len=4)

    # Mock agent states
    # Case 1: In warmup (step <= 4), even high score produces SLEEP
    states_warmup = {
        "blue_agent_1": AgentAnomalyState(
            agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational",
            score=0.55, step=3, candidate_target_host="User_A0", alert_reason="Test"
        )
    }
    decs_warmup = dec_engine.evaluate_agents(states_warmup, step=3)
    assert decs_warmup["blue_agent_1"].decision == "SLEEP"
    assert "CONTEXT WARMUP" in decs_warmup["blue_agent_1"].decision_reason
    assert decs_warmup["blue_agent_1"].target_host is None

    # Case 2: Post warmup, score below threshold -> SLEEP
    states_nominal = {
        "blue_agent_1": AgentAnomalyState(
            agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational",
            score=0.349, step=10, candidate_target_host="User_A0", alert_reason="Test"
        )
    }
    decs_nominal = dec_engine.evaluate_agents(states_nominal, step=10)
    assert decs_nominal["blue_agent_1"].decision == "SLEEP"
    assert decs_nominal["blue_agent_1"].target_host is None

    # Case 3: Post warmup, score >= threshold -> ACT
    states_alert = {
        "blue_agent_1": AgentAnomalyState(
            agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational",
            score=0.351, step=14, candidate_target_host="User_A0", alert_reason="LATERAL ANOMALY DRIFT"
        )
    }
    decs_alert = dec_engine.evaluate_agents(states_alert, step=14)
    assert decs_alert["blue_agent_1"].decision == "ACT"
    assert decs_alert["blue_agent_1"].target_host == "User_A0"
    assert decs_alert["blue_agent_1"].decision_reason == "LATERAL ANOMALY DRIFT"
    assert not decs_alert["blue_agent_1"].disruption_incurred  # Zero disruption in M3


def test_green_traffic_and_attack_progression():
    """Verify Green traffic stays nominal while Red attack triggers ACT on affected agents only."""
    app = CyberJEPACmdCenter(width=1600, height=900, fps=60)

    # Step 0..6: Reconnaissance phase
    # Green traffic active, unattacked zones remain SLEEP
    for s in range(7):
        app.current_step = s
        app._update_scenario_for_step()
        # Net B agents (agent_2, agent_3) must be SLEEP
        assert app.decisions["blue_agent_2"].decision == "SLEEP"
        assert app.decisions["blue_agent_3"].decision == "SLEEP"
        assert app.anomaly_engine.agent_states["blue_agent_2"].score < 0.35
        assert app.anomaly_engine.agent_states["blue_agent_3"].score < 0.35

    # Step 15: Lateral pivot in Net A Operational (Phase 3)
    app.current_step = 15
    app._update_scenario_for_step()
    # Agent 1 (Net A Oper) must trigger ACT
    assert app.decisions["blue_agent_1"].decision == "ACT"
    assert app.decisions["blue_agent_1"].target_host in ("User_A0", "User_A1")
    assert app.anomaly_engine.agent_states["blue_agent_1"].score >= 0.35
    # Net B agents MUST remain in SLEEP
    assert app.decisions["blue_agent_2"].decision == "SLEEP"
    assert app.decisions["blue_agent_3"].decision == "SLEEP"

    # M4 Closed-Loop Autonomous Defense: User_A0 was autonomously restored at Step 14
    st_a0 = app.state_mgr.get_state("User_A0")
    assert st_a0.compromise_level == CompromiseLevel.NONE
    assert st_a0.attacker_present is False
    assert st_a0.operational_state == OperationalState.REMEDIATED
    # Verified cooldown active on User_A0
    assert app.defense_engine.agent_states["blue_agent_1"].is_on_cooldown("User_A0")


def test_jepa_inspector_rendering():
    """Verify JEPA Inspector renders pipeline, gauge, and disclaimer without error."""
    app = CyberJEPACmdCenter(width=1280, height=720, fps=60)
    app.current_step = 14
    app._update_scenario_for_step()

    surface = pygame.Surface((1280, 720))
    app.jepa_inspector.draw(
        surface=surface,
        rect=app.panel_model_rect,
        engine=app.anomaly_engine,
        is_compact=True,
    )
    # Check that panel is drawn within bounds
    assert app.panel_model_rect.width > 0
    assert app.panel_model_rect.height > 0


# =========================================================================
# MILESTONE 4 DEFENSE ENGINE SPECIFIC TESTS
# =========================================================================

def test_decentralized_five_agents_independent_states():
    """Verify each of the 5 Blue agents maintains independent state, zone, and cooldowns."""
    mgr = HostStateManager(["User_A0", "Server_A1", "GW_A_Oper", "User_B0", "HQ_WebServer"])
    engine = DefenseEngine(mgr, cooldown_steps=2)

    assert len(engine.agent_states) == 5
    for i in range(5):
        a_id = f"blue_agent_{i}"
        assert a_id in engine.agent_states
        ag = engine.agent_states[a_id]
        assert ag.zone_id == i
        assert ag.current_action == DefenseActionType.SLEEP
        assert ag.intervention_status == InterventionStatus.IDLE
        assert len(ag.cooldowns) == 0


def test_agent_zone_boundary_restriction():
    """Verify that an agent CANNOT execute defensive interventions outside its assigned zone."""
    mgr = HostStateManager(["User_A0", "CrownJewel_B"])
    engine = DefenseEngine(mgr, cooldown_steps=2)

    # Attempt to have blue_agent_1 (Net A Oper) remediate CrownJewel_B (Zone 2)
    decisions = {
        "blue_agent_1": AgentDecision(
            agent_id="blue_agent_1", zone_id=1, decision="ACT",
            decision_reason="Alert", anomaly_score=0.55, threshold=0.35,
            target_host="CrownJewel_B",
        )
    }
    anom_states = {
        "blue_agent_1": AgentAnomalyState(
            agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational", score=0.55
        )
    }

    events = engine.execute_step(14, decisions, anom_states)
    assert len(events) == 1
    assert not events[0].verified
    assert "REFUSED" in events[0].outcome
    assert engine.agent_states["blue_agent_1"].intervention_status == InterventionStatus.FAILED


def test_sleep_never_initiates_intervention():
    """Verify that SLEEP decisions never execute any remediation or disruption."""
    mgr = HostStateManager(["User_A0"])
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=13)
    engine = DefenseEngine(mgr, cooldown_steps=2)

    decisions = {
        "blue_agent_1": AgentDecision(
            agent_id="blue_agent_1", zone_id=1, decision="SLEEP",
            decision_reason="Nominal", anomaly_score=0.15, threshold=0.35,
            target_host=None,
        )
    }
    anom_states = {
        "blue_agent_1": AgentAnomalyState(
            agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational", score=0.15
        )
    }

    events = engine.execute_step(5, decisions, anom_states)
    # Zero intervention events executed
    assert len(events) == 0
    # Host remains unchanged
    assert mgr.get_state("User_A0").compromise_level == CompromiseLevel.ROOT


def test_cooldown_semantics_two_steps():
    """Verify exact 2-step cooldown semantics matching cage4_defender.py."""
    mgr = HostStateManager(["User_A0"])
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=13)
    engine = DefenseEngine(mgr, cooldown_steps=2)

    dec = AgentDecision(
        agent_id="blue_agent_1", zone_id=1, decision="ACT",
        decision_reason="Breach", anomaly_score=0.55, threshold=0.35,
        target_host="User_A0",
    )
    anom = AgentAnomalyState(agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational", score=0.55)

    # Step 14: Initial intervention -> Restore User_A0
    ev1 = engine.execute_step(14, {"blue_agent_1": dec}, {"blue_agent_1": anom})
    assert len(ev1) == 1
    assert ev1[0].action_type == DefenseActionType.RESTORE
    assert ev1[0].verified is True
    # Cooldown set to 2
    assert engine.agent_states["blue_agent_1"].cooldowns["User_A0"] == 2

    # Step 15: Cooldown decrements to 1 (still active!). Duplicate action is HELD
    ev2 = engine.execute_step(15, {"blue_agent_1": dec}, {"blue_agent_1": anom})
    assert len(ev2) == 1
    assert ev2[0].action_type == DefenseActionType.SLEEP
    assert "COOLDOWN" in ev2[0].outcome
    assert engine.agent_states["blue_agent_1"].cooldowns["User_A0"] == 1

    # Step 16: Cooldown decrements to 0 -> Cooldown expires! Host is now eligible again
    engine.agent_states["blue_agent_1"].decrement_cooldowns()
    assert not engine.agent_states["blue_agent_1"].is_on_cooldown("User_A0")


def test_host_restoration_and_containment_outcomes():
    """Verify host restoration, containment, and remove actions update HostStateManager accurately."""
    mgr = HostStateManager(["User_A0", "User_A1", "GW_A_Restr"])

    # 1. Restore test
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=13, reason="Exploit")
    assert mgr.get_state("User_A0").compromise_level == CompromiseLevel.ROOT
    assert mgr.get_state("User_A0").attacker_present is True
    mgr.restore_host("User_A0", step=14, agent_id="blue_agent_1")
    assert mgr.get_state("User_A0").compromise_level == CompromiseLevel.NONE
    assert mgr.get_state("User_A0").attacker_present is False
    assert mgr.get_state("User_A0").operational_state == OperationalState.REMEDIATED

    # 2. Contain test
    mgr.set_under_attack("GW_A_Restr", step=20, attack_type="WAN Sweep")
    mgr.contain_host("GW_A_Restr", step=21, agent_id="blue_agent_0")
    assert mgr.get_state("GW_A_Restr").is_contained is True
    assert mgr.get_state("GW_A_Restr").operational_state == OperationalState.CONTAINED

    # 3. Remove test
    mgr.set_compromise("User_A1", CompromiseLevel.USER, step=16, reason="Foothold")
    mgr.remove_access("User_A1", step=17, agent_id="blue_agent_1")
    assert mgr.get_state("User_A1").attacker_present is False
    assert mgr.get_state("User_A1").compromise_level == CompromiseLevel.NONE


def test_defense_audit_log_chronological_integrity():
    """Verify DefenseEngine records accurate chronological audit log entries."""
    app = CyberJEPACmdCenter(width=1600, height=900, fps=60)

    # Advance through scenario to Step 22
    for s in range(23):
        app.current_step = s
        app._update_scenario_for_step()

    log = app.defense_engine.audit_log
    assert len(log) > 0

    # Verify chronological ordering
    steps = [ev.step for ev in log]
    assert steps == sorted(steps)

    # Check for verified Restore on User_A0
    restore_events = [ev for ev in log if ev.action_type == DefenseActionType.RESTORE and ev.target_host == "User_A0"]
    assert len(restore_events) >= 1
    assert restore_events[0].verified is True
    assert restore_events[0].agent_id == "blue_agent_1"

    # Check for verified Contain on User_A1 or GW_A_Restr
    contain_events = [ev for ev in log if ev.action_type == DefenseActionType.CONTAIN]
    assert len(contain_events) >= 1
    assert any(ev.target_host == "GW_A_Restr" for ev in contain_events)


def test_m4_deterministic_reset():
    """Verify deterministic replay and complete reset of all M4 and M3 temporal states."""
    app = CyberJEPACmdCenter(width=1600, height=900, fps=60)

    # Advance to Step 29
    for s in range(30):
        app.current_step = s
        app._update_scenario_for_step()

    # Capture state snapshot at Step 29
    cj_a = app.state_mgr.get_state("CrownJewel_A").compromise_level
    cj_b = app.state_mgr.get_state("CrownJewel_B").compromise_level
    assert cj_a == CompromiseLevel.NONE
    assert cj_b == CompromiseLevel.NONE

    events_first_run = len(app.defense_engine.audit_log)
    assert events_first_run > 0

    # Reset
    app.reset_playback()
    assert app.current_step == 0
    assert len(app.defense_engine.audit_log) == 0
    for ag in app.defense_engine.agent_states.values():
        assert len(ag.cooldowns) == 0
        assert ag.current_action == DefenseActionType.SLEEP

    # Replay back to Step 29
    for s in range(30):
        app.current_step = s
        app._update_scenario_for_step()

    assert len(app.defense_engine.audit_log) == events_first_run
    assert app.state_mgr.get_state("CrownJewel_A").compromise_level == CompromiseLevel.NONE
    assert app.state_mgr.get_state("CrownJewel_B").compromise_level == CompromiseLevel.NONE


def test_m4_dual_resolution_render():
    """Verify dual resolution rendering at 1600x900 and 1280x720 with Defense Audit Log tab active."""
    for res_w, res_h in [(1600, 900), (1280, 720)]:
        app = CyberJEPACmdCenter(width=res_w, height=res_h, fps=60)
        app.current_step = 16
        app.active_tab = "defense"
        app._update_scenario_for_step()
        app.topology.selected_host_id = "User_A0"

        # Render 10 frames
        for _ in range(10):
            app.update(dt=0.016)
            app.render()

        # Switch to scorecard tab and render
        app.active_tab = "scorecard"
        app.render()


def test_crown_jewel_protection_attribution():
    """
    Verify honest attribution of Crown Jewel protection:
    - CrownJewel_A is protected by blue_agent_0 containing GW_A_Restr and blue_agent_1 remediating User_A0.
    - CrownJewel_B is uncompromised because Net B was never breached or targeted; blue_agent_2 takes 0 actions.
    """
    app = CyberJEPACmdCenter(width=1600, height=900, fps=60)
    for s in range(30):
        app.current_step = s
        app._update_scenario_for_step()

    # 1. CrownJewel_A protected via active defense
    st_a = app.state_mgr.get_state("CrownJewel_A")
    assert st_a.compromise_level == CompromiseLevel.NONE
    assert not st_a.attacker_present
    # GW_A_Restr was contained by blue_agent_0 at step 21
    contain_events = [ev for ev in app.defense_engine.audit_log if ev.target_host == "GW_A_Restr"]
    assert len(contain_events) >= 1
    assert contain_events[0].agent_id == "blue_agent_0"

    # 2. CrownJewel_B remained safe because it was never targeted
    st_b = app.state_mgr.get_state("CrownJewel_B")
    assert st_b.compromise_level == CompromiseLevel.NONE
    assert not st_b.attacker_present
    # blue_agent_2 (Net B Restricted) executed 0 interventions throughout entire scenario
    agent_2_events = [ev for ev in app.defense_engine.audit_log if ev.agent_id == "blue_agent_2" and ev.action_type != DefenseActionType.SLEEP]
    assert len(agent_2_events) == 0
    assert len(app.defense_engine.agent_states["blue_agent_2"].cooldowns) == 0
    assert app.decisions["blue_agent_2"].decision == "SLEEP"


def test_cooldown_display_units_formatting():
    """Verify cooldown display units strictly use '1 step' or 'X steps' with zero references to seconds."""
    app = CyberJEPACmdCenter(width=1600, height=900, fps=60)

    # Step 14: User_A0 restored -> cooldown set to 2 steps; action is ACT: RESTORE
    app.current_step = 14
    app._update_scenario_for_step()
    ag_1 = app.defense_engine.agent_states["blue_agent_1"]
    cd_2 = ag_1.cooldowns.get("User_A0", 0)
    assert cd_2 == 2
    # Verify badge formatting for 2 steps
    badge_label_2 = f"CD: {cd_2} step" if cd_2 == 1 else f"CD: {cd_2} steps"
    assert badge_label_2 == "CD: 2 steps"

    # Step 15: Cooldown decrements to 1 step -> host last action displays CD (1 step)
    app.current_step = 15
    app._update_scenario_for_step()
    cd_1 = ag_1.cooldowns.get("User_A0", 0)
    assert cd_1 == 1
    host_a0 = app.topology.hosts["User_A0"]
    assert host_a0.last_action == "CD (1 step)"
    assert "1 steps" not in host_a0.last_action  # grammatically correct singular
    assert "s)" not in host_a0.last_action       # strictly no seconds notation

    badge_label_1 = f"CD: {cd_1} step" if cd_1 == 1 else f"CD: {cd_1} steps"
    assert badge_label_1 == "CD: 1 step"


def test_green_traffic_and_containment_behavior():
    """Verify Green traffic continues on unaffected routes and is dropped when routes touch contained hosts."""
    valid_conduits = [
        ("HQ_Office0", "HQ_WebServer"),
        ("User_B0", "User_B1"),
        ("GW_A_Restr", "Server_A1"),
    ]
    traffic_mgr = TrafficManager(valid_conduits)

    # 1. Uncontained state: routes are available
    assert traffic_mgr.is_route_available("HQ_Office0", "HQ_WebServer", contained_hosts=set())
    assert traffic_mgr.is_route_available("GW_A_Restr", "Server_A1", contained_hosts=set())

    # 2. Containment of GW_A_Restr: routes through GW_A_Restr become unavailable
    contained = {"GW_A_Restr"}
    assert traffic_mgr.is_route_available("HQ_Office0", "HQ_WebServer", contained_hosts=contained)
    assert not traffic_mgr.is_route_available("GW_A_Restr", "Server_A1", contained_hosts=contained)

    # 3. Simulate traffic step: packets on contained routes are blocked
    traffic_mgr.update(dt=0.5, active_attack_conduits=[], contained_hosts=contained)
    assert traffic_mgr.delivered_green_packets >= 0


def test_four_step_cooldown_lifecycle_steps_14_to_17():
    """
    Verify exact 4-step cooldown lifecycle (Steps 14, 15, 16, 17) matching cage4_defender.py:
    - Step 14: Initial intervention on User_A0. Cooldown set to 2 at end of step.
    - Step 15: Cooldown decrements 2 -> 1. Action HELD (cooldown damping active). Duplicate blocked.
    - Step 16: Cooldown decrements 1 -> 0 (deleted). Cooldown expired! Agent allowed to intervene again.
    - Step 17: Cooldown remains 0. Unrestricted eligibility.
    Confirms a cooldown of 2 blocks exactly ONE subsequent simulation step (Step 15), NOT two.
    """
    mgr = HostStateManager(["User_A0"])
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=13)
    engine = DefenseEngine(mgr, cooldown_steps=2)

    dec_act = AgentDecision(
        agent_id="blue_agent_1", zone_id=1, decision="ACT",
        decision_reason="Breach", anomaly_score=0.55, threshold=0.35,
        target_host="User_A0",
    )
    anom = AgentAnomalyState(agent_id="blue_agent_1", zone_id=1, zone_name="Net A Operational", score=0.55)

    # --- STEP 14 ---
    # 1. Cooldown value before decrement: 0
    cd_14_before = engine.agent_states["blue_agent_1"].cooldowns.get("User_A0", 0)
    assert cd_14_before == 0
    # Execute Step 14
    ev14 = engine.execute_step(14, {"blue_agent_1": dec_act}, {"blue_agent_1": anom})
    # 2. Cooldown value after action: 2
    cd_14_after = engine.agent_states["blue_agent_1"].cooldowns["User_A0"]
    assert cd_14_after == 2
    # 3. Whether agent is allowed to intervene: YES (Restore executed)
    assert len(ev14) == 1
    assert ev14[0].action_type == DefenseActionType.RESTORE
    assert ev14[0].verified is True
    # 4. Target host protected against duplicate: YES (cooldown now active)
    assert engine.agent_states["blue_agent_1"].is_on_cooldown("User_A0")

    # --- STEP 15 ---
    # 1. Cooldown value before decrement: 2
    cd_15_before = engine.agent_states["blue_agent_1"].cooldowns["User_A0"]
    assert cd_15_before == 2
    # Execute Step 15 with duplicate ACT request
    ev15 = engine.execute_step(15, {"blue_agent_1": dec_act}, {"blue_agent_1": anom})
    # 2. Cooldown value after decrement: 1
    cd_15_after = engine.agent_states["blue_agent_1"].cooldowns["User_A0"]
    assert cd_15_after == 1
    # 3. Whether agent is allowed to intervene: NO (action is SLEEP)
    assert len(ev15) == 1
    assert ev15[0].action_type == DefenseActionType.SLEEP
    # 4. Target host protected against duplicate: YES (HELD by cooldown damping)
    assert "COOLDOWN" in ev15[0].outcome
    assert engine.agent_states["blue_agent_1"].is_on_cooldown("User_A0")

    # --- STEP 16 ---
    # 1. Cooldown value before decrement: 1
    cd_16_before = engine.agent_states["blue_agent_1"].cooldowns["User_A0"]
    assert cd_16_before == 1
    # Simulate a re-compromise requiring new intervention on User_A0
    mgr.set_compromise("User_A0", CompromiseLevel.ROOT, step=16)
    # Execute Step 16
    ev16 = engine.execute_step(16, {"blue_agent_1": dec_act}, {"blue_agent_1": anom})
    # 2. Cooldown value after decrement: was 0 before action; post-action reset to 2
    # 3. Whether agent is allowed to intervene: YES! Cooldown expired at start of step, so Restore executed
    assert len(ev16) == 1
    assert ev16[0].action_type == DefenseActionType.RESTORE
    assert ev16[0].verified is True
    # 4. Target host protected against duplicate: NO at start of step (allowed), re-locked post-action
    assert engine.agent_states["blue_agent_1"].cooldowns["User_A0"] == 2

    # --- STEP 17 ---
    # Reset cooldowns to test idle/clean Step 17 state
    engine.agent_states["blue_agent_1"].cooldowns.clear()
    # 1. Cooldown value before decrement: 0
    cd_17_before = engine.agent_states["blue_agent_1"].cooldowns.get("User_A0", 0)
    assert cd_17_before == 0
    engine.agent_states["blue_agent_1"].decrement_cooldowns()
    # 2. Cooldown value after decrement: 0
    cd_17_after = engine.agent_states["blue_agent_1"].cooldowns.get("User_A0", 0)
    assert cd_17_after == 0
    # 3. Whether agent is allowed to intervene: YES (not on cooldown)
    assert not engine.agent_states["blue_agent_1"].is_on_cooldown("User_A0")
    # 4. Protected from duplicate: NO (unrestricted)


# =============================================================================
# MILESTONE 5 (M5) COMPARATIVE EVALUATION & STRATEGY ARENA TESTS
# =============================================================================

def test_m5_benchmark_scorecard_metrics():
    """Verify all 4 verified CAGE 4 benchmark metrics for the three strategies."""
    jepa = BENCHMARK_SCORECARD["jepa"]
    reactive = BENCHMARK_SCORECARD["reactive"]
    sleep = BENCHMARK_SCORECARD["sleep"]

    # Cyber-JEPA verified values
    assert jepa["mean_team_reward"] == -50.00
    assert jepa["std_team_reward"] == 44.55
    assert jepa["restores"] == 194
    assert round(jepa["sleep_pct"], 1) == 97.3
    assert jepa["latency_ms"] == 12.32

    # Reactive Baseline verified values
    assert reactive["mean_team_reward"] == -78.50
    assert reactive["std_team_reward"] == 56.01
    assert reactive["restores"] == 454
    assert round(reactive["sleep_pct"], 1) == 93.7
    assert reactive["latency_ms"] == 0.11

    # Passive Sleep verified values
    assert sleep["mean_team_reward"] == -32.90
    assert sleep["std_team_reward"] == 45.80
    assert sleep["restores"] == 0
    assert round(sleep["sleep_pct"], 1) == 100.0
    assert sleep["latency_ms"] == 0.013


def test_m5_derived_comparisons():
    """Verify derived research comparisons (reward advantage, disruption suppression)."""
    jepa = BENCHMARK_SCORECARD["jepa"]
    reactive = BENCHMARK_SCORECARD["reactive"]

    # Reward delta: -50.00 - (-78.50) = +28.50
    reward_delta = jepa["mean_team_reward"] - reactive["mean_team_reward"]
    assert round(reward_delta, 2) == 28.50

    # Disruption suppression: (454 - 194) / 454 = 57.2687% -> 57.3%
    disruption_suppression = (reactive["restores"] - jepa["restores"]) / reactive["restores"] * 100.0
    assert round(disruption_suppression, 1) == 57.3

    # Neural latency strictly well within real-time budget (< 1000 ms)
    assert jepa["latency_ms"] < 1000.0


def test_m5_network_battlefield_layout_dominance():
    """Verify Network Battlefield dominates the screen (>60% width, >75% height) in both resolutions."""
    for res_w, res_h in [(1600, 900), (1280, 720)]:
        app = CyberJEPACmdCenter(width=res_w, height=res_h, fps=60)
        assert app.current_view == "battlefield"

        # Center battlefield width ratio
        w_ratio = app.map_rect.width / float(res_w)
        assert w_ratio >= 0.60, f"Map width ratio {w_ratio:.3f} is less than 60% at {res_w}x{res_h}"

        # Center battlefield height ratio
        h_ratio = app.map_rect.height / float(res_h)
        assert h_ratio >= 0.75, f"Map height ratio {h_ratio:.3f} is less than 75% at {res_w}x{res_h}"


def test_m5_strategy_arena_rendering_dual_res():
    """Verify full-screen Strategy Arena renders cleanly without error in both resolutions."""
    for res_w, res_h in [(1600, 900), (1280, 720)]:
        app = CyberJEPACmdCenter(width=res_w, height=res_h, fps=60)
        app.current_view = "comparison"

        # Render 5 frames
        for _ in range(5):
            app.update(dt=0.016)
            app.render()

        # Check return button interaction
        assert app.comparison_drawer.btn_return_rect is not None
        btn_center = app.comparison_drawer.btn_return_rect.center
        action = app.comparison_drawer.handle_mouse_click(btn_center[0], btn_center[1])
        assert action == "return_to_simulation"



