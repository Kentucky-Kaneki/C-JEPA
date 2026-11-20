"""
ACT/SLEEP Decision Engine for Cyber-JEPA CAGE 4.
Implements the decision gating mechanism from cage4_defender.py:
    has_phase_alert = (score >= alert_threshold) and (step_count > history_len)
    - If False -> SLEEP (Enforces zero operational disruption on benign green traffic)
    - If True  -> ACT (Flags targeted host for tactical intervention priority)

CRITICAL M3 CONSTRAINT:
    In Milestone 3, this module evaluates and flags the decision ONLY.
    No actual host restorations, quarantines, or attacker evictions are executed.
    Defensive remediations are strictly reserved for Milestone 4 (M4).
"""

from dataclasses import dataclass
from typing import Any

from cyber_jepa_viz.config import RESEARCH_PARAMS
from cyber_jepa_viz.anomaly_engine import AgentAnomalyState


@dataclass
class AgentDecision:
    """Decision output for a single decentralized blue defender at a simulation step."""
    agent_id: str
    zone_id: int
    decision: str                # "SLEEP" or "ACT"
    decision_reason: str         # "NOMINAL ENTERPRISE MANIFOLD", "LATERAL ANOMALY DRIFT", etc.
    anomaly_score: float
    threshold: float
    target_host: str | None
    cooldown_active: bool = False
    disruption_incurred: bool = False  # Always False in M3


class ACTSLEEPDecisionEngine:
    """
    Decentralized Blue Agent ACT/SLEEP Decision Coordinator.
    Applies calibrated research threshold (tau = 0.35) after context warmup (H = 4).
    """

    def __init__(
        self,
        alert_threshold: float = RESEARCH_PARAMS["alert_threshold_tau"],  # 0.35
        history_len: int = RESEARCH_PARAMS["context_window_h"],          # 4
        cooldown_steps: int = RESEARCH_PARAMS["cooldown_steps"],          # 2
    ):
        self.alert_threshold = alert_threshold
        self.history_len = history_len
        self.cooldown_steps = cooldown_steps
        self.cooldowns: dict[str, int] = {}
        self.decisions: dict[str, AgentDecision] = {}

    def reset(self) -> None:
        """Reset internal cooldowns and decision registers."""
        self.cooldowns.clear()
        self.decisions.clear()

    def evaluate_agents(
        self,
        agent_states: dict[str, AgentAnomalyState],
        step: int,
    ) -> dict[str, AgentDecision]:
        """
        Evaluate all 5 agents against the verified gating criteria:
            has_phase_alert = (S_t >= tau) and (step > H)
        """
        # Decrement cooldowns
        for h in list(self.cooldowns.keys()):
            self.cooldowns[h] -= 1
            if self.cooldowns[h] <= 0:
                del self.cooldowns[h]

        self.decisions.clear()
        for a_id, st in agent_states.items():
            # Warmup check
            in_warmup = (step <= self.history_len)

            if in_warmup:
                decision = "SLEEP"
                reason = f"CONTEXT WARMUP (Step {step} <= H={self.history_len})"
                target_host = None
            elif st.score < self.alert_threshold:
                decision = "SLEEP"
                reason = "NOMINAL ENTERPRISE MANIFOLD (GREEN TRAFFIC UNIMPEDED)"
                target_host = None
            else:
                decision = "ACT"
                reason = st.alert_reason or "PHASE-SPACE ANOMALY DRIFT (S_t >= tau)"
                target_host = st.candidate_target_host

            self.decisions[a_id] = AgentDecision(
                agent_id=a_id,
                zone_id=st.zone_id,
                decision=decision,
                decision_reason=reason,
                anomaly_score=st.score,
                threshold=self.alert_threshold,
                target_host=target_host,
                cooldown_active=False,
                disruption_incurred=False,
            )

        return self.decisions
