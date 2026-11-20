"""
Phase-Space Anomaly Scoring Engine for Cyber-JEPA CAGE 4.
Implements the exact research mathematical formulation from cage4_defender.py:
    S_t = (1 - w_v) * d_cluster(z_norm) + w_v * v_anomaly(v_t)
with:
    - Hyperspherical L2 normalization onto S^(Dz-1) (Dz = 64)
    - Multi-centroid cluster distance d_cluster = clip(1.0 - max(sims), 0.0, 2.0)
    - Latent angular velocity v_t = clip(1.0 - dot(z_t, z_{t-1}), 0.0, 2.0)
    - Kinematic anomaly v_anomaly = clip(|v_t / v_clean - 1.0| / 2.0, 0.0, 1.0)
    - Research parameters: w_v = 0.25, v_clean = 0.12, tau = 0.35, H = 4
Explicitly labeled: ILLUSTRATIVE PHASE-SPACE PROFILE — NOT TRAINED-MODEL INFERENCE.
"""

from dataclasses import dataclass, field
import math
from typing import Any
import numpy as np

from cyber_jepa_viz.config import RESEARCH_PARAMS


@dataclass
class AgentAnomalyState:
    """Live phase-space metrics for a single decentralized blue zone agent."""
    agent_id: str
    zone_id: int
    zone_name: str
    step: int = 0
    score: float = 0.0
    d_cluster: float = 0.0
    v_t: float = 0.0
    v_anomaly: float = 0.0
    z_norm: np.ndarray = field(default_factory=lambda: np.zeros(64, dtype=np.float32))
    prev_z_norm: np.ndarray | None = None
    has_phase_alert: bool = False
    status_label: str = "NOMINAL (SLEEP)"
    status_color_type: str = "sleep"  # "sleep", "warn", "act"
    candidate_target_host: str | None = None
    alert_reason: str = "NOMINAL ENTERPRISE MANIFOLD"
    is_live_inference: bool = False
    mode_label: str = "ILLUSTRATIVE PHASE-SPACE PROFILE — NOT TRAINED-MODEL INFERENCE"


class PhaseSpaceAnomalyEngine:
    """
    Decentralized 5-Agent Phase-Space Anomaly Scoring Engine.
    Executes the exact mathematical formulation from Cyber-JEPA research code.
    Generates deterministic illustrative latent trajectories tied to the M2 scenario.
    """

    def __init__(
        self,
        latent_dim: int = RESEARCH_PARAMS["latent_dim_dz"],  # 64
        history_len: int = RESEARCH_PARAMS["context_window_h"],  # 4
        velocity_weight: float = RESEARCH_PARAMS["velocity_weight_wv"],  # 0.25
        clean_mean_vel: float = RESEARCH_PARAMS["clean_mean_vel"],  # 0.12
        alert_threshold: float = RESEARCH_PARAMS["alert_threshold_tau"],  # 0.35
        num_centroids: int = 6,
    ):
        self.latent_dim = latent_dim
        self.history_len = history_len
        self.velocity_weight = velocity_weight
        self.clean_mean_vel = clean_mean_vel
        self.alert_threshold = alert_threshold
        self.num_centroids = num_centroids

        # Initialize clean nominal centroids on unit hypersphere
        # Synthesized from a deterministic orthogonal basis to ensure spherical geometry
        rng = np.random.RandomState(4201)
        raw_centroids = rng.randn(num_centroids, latent_dim).astype(np.float32)
        norms = np.linalg.norm(raw_centroids, axis=1, keepdims=True)
        self.clean_centroids = raw_centroids / np.maximum(1e-12, norms)

        # Agent configurations
        self.agents_info = [
            {"agent_id": "blue_agent_0", "zone_id": 0, "zone_name": "Net A Restricted"},
            {"agent_id": "blue_agent_1", "zone_id": 1, "zone_name": "Net A Operational"},
            {"agent_id": "blue_agent_2", "zone_id": 2, "zone_name": "Net B Restricted"},
            {"agent_id": "blue_agent_3", "zone_id": 3, "zone_name": "Net B Operational"},
            {"agent_id": "blue_agent_4", "zone_id": 4, "zone_name": "Headquarters"},
        ]

        self.agent_states: dict[str, AgentAnomalyState] = {}
        self.global_anomaly_score: float = 0.0
        self.global_d_cluster: float = 0.0
        self.global_v_anomaly: float = 0.0
        self.global_v_t: float = 0.0
        self.active_alert: bool = False
        self.primary_alert_agent: str | None = None
        self.primary_target_host: str | None = None

        self.reset()

    def reset(self) -> None:
        """Reset internal metrics and agent buffers to step 0."""
        self.agent_states.clear()
        for info in self.agents_info:
            a_id = info["agent_id"]
            init_z = self._generate_nominal_latent(a_id, step=0)
            self.agent_states[a_id] = AgentAnomalyState(
                agent_id=a_id,
                zone_id=info["zone_id"],
                zone_name=info["zone_name"],
                step=0,
                score=0.10,
                d_cluster=0.10,
                v_t=self.clean_mean_vel,
                v_anomaly=0.0,
                z_norm=init_z,
                prev_z_norm=None,
                has_phase_alert=False,
                status_label="NOMINAL (SLEEP)",
                status_color_type="sleep",
                candidate_target_host=None,
                alert_reason="NOMINAL ENTERPRISE MANIFOLD",
                is_live_inference=False,
                mode_label="ILLUSTRATIVE PHASE-SPACE PROFILE — NOT TRAINED-MODEL INFERENCE",
            )
        self.global_anomaly_score = 0.10
        self.global_d_cluster = 0.10
        self.global_v_anomaly = 0.0
        self.global_v_t = self.clean_mean_vel
        self.active_alert = False
        self.primary_alert_agent = None
        self.primary_target_host = None

    def compute_anomaly(
        self,
        z_norm: np.ndarray,
        prev_z_norm: np.ndarray | None,
        step_count: int,
    ) -> dict[str, float]:
        """
        Exact mathematical calculation from cage4_defender.py lines 140-169.
        Returns:
            dict containing:
                score: Combined anomaly score S_t
                d_cluster: Distance to nearest nominal cluster
                v_t: Angular step velocity
                v_anomaly: Kinematic anomaly score
        """
        # Ensure unit hypersphere norm
        norm_z = z_norm / max(1e-12, float(np.linalg.norm(z_norm)))

        # 1. Cluster Distance: complement of max cosine similarity to nominal centroids
        if self.clean_centroids is not None and len(self.clean_centroids) > 0:
            sims = np.dot(self.clean_centroids, norm_z)
            d_cluster = float(np.clip(1.0 - np.max(sims), 0.0, 2.0))
        else:
            d_cluster = 0.0

        # 2. Latent Kinematics: directional velocity & ratio to clean mean
        if prev_z_norm is not None:
            norm_prev = prev_z_norm / max(1e-12, float(np.linalg.norm(prev_z_norm)))
            v_t = float(np.clip(1.0 - np.dot(norm_z, norm_prev), 0.0, 2.0))
            v_ref = max(1e-4, self.clean_mean_vel)
            v_ratio = v_t / v_ref
            v_anomaly = float(np.clip(abs(v_ratio - 1.0) / 2.0, 0.0, 1.0))
        else:
            v_t = self.clean_mean_vel
            v_anomaly = 0.0

        # 3. Combined score
        w_v = self.velocity_weight
        score = float((1.0 - w_v) * d_cluster + w_v * v_anomaly)

        return {
            "score": score,
            "d_cluster": d_cluster,
            "v_t": v_t,
            "v_anomaly": v_anomaly,
        }

    def _generate_nominal_latent(self, agent_id: str, step: int) -> np.ndarray:
        """Deterministic latent vector residing comfortably on nominal manifold."""
        agent_idx = int(agent_id.split("_")[-1])
        base_c = self.clean_centroids[agent_idx % self.num_centroids].copy()
        # Add small deterministic perturbation representing benign enterprise variance
        noise = np.zeros(self.latent_dim, dtype=np.float32)
        noise[0] = 0.05 * math.sin(step * 0.4 + agent_idx)
        noise[1] = 0.04 * math.cos(step * 0.3 + agent_idx * 2)
        z = base_c + noise
        return z / np.linalg.norm(z)

    def _generate_agent_latent(self, agent_id: str, step: int, plan: Any) -> tuple[np.ndarray, str | None, str]:
        """
        Generate deterministic illustrative latent vector and contextual metadata.
        Faithfully reflects scenario progression:
        - Unattacked agents (Net B: agent_2, agent_3) remain nominal throughout.
        - Attacked agents (agent_1 in Net A Oper, agent_0 in Net A Restr) exhibit
          measurable cluster drift and velocity acceleration during breach phases.
        """
        agent_idx = int(agent_id.split("_")[-1])
        affected_zone = getattr(plan, "affected_zone_id", -1) if plan else -1
        phase_id = getattr(plan, "phase_id", 1) if plan else 1
        target_h = getattr(plan, "targeted_host", None) if plan else None

        # Base nominal vector
        z = self._generate_nominal_latent(agent_id, step)

        target_candidate = None
        alert_reason = "NOMINAL ENTERPRISE MANIFOLD"

        # Case A: Net B Agents (Zone 2 & 3) — ZERO threat activity throughout scenario
        if agent_idx in (2, 3):
            return z, None, "NOMINAL ENTERPRISE MANIFOLD (GREEN TRAFFIC ONLY)"

        # Case B: Headquarters (Zone 4, blue_agent_4)
        if agent_idx == 4:
            if phase_id == 1 and step in (1, 2):
                # Light reconnaissance sweep on HQ_WebServer
                drift_dir = -self.clean_centroids[0]
                z = z * 0.85 + drift_dir * 0.15
                target_candidate = "HQ_WebServer"
                alert_reason = "PERIMETER RECONNAISSANCE PROBE"
            return z / np.linalg.norm(z), target_candidate, alert_reason

        # Case C: Net A Operational (Zone 1, blue_agent_1)
        if agent_idx == 1:
            if phase_id == 1:
                # Early ingress sweep (Steps 0-6)
                if step >= 4:
                    drift_dir = -self.clean_centroids[1]
                    z = z * 0.88 + drift_dir * 0.12
                    target_candidate = "User_A0"
                    alert_reason = "OPERATIONAL INGRESS PROBE"
            elif phase_id == 2:
                # Initial Foothold (Steps 7-12)
                drift_dir = -self.clean_centroids[1]
                mag = 0.22 + (step - 7) * 0.03
                z = z * (1.0 - mag) + drift_dir * mag
                target_candidate = "User_A0"
                alert_reason = "USER PROCESS ANOMALY (FOOTHOLD)"
            elif phase_id in (3, 4):
                # Escalation & Lateral Pivot (Steps 13-24)
                if step == 13:
                    # Exploit in-flight; latent drift begins accelerating but alert fires upon confirmation at Step 14
                    drift_dir = -self.clean_centroids[1].copy()
                    mag = 0.28
                    z = z * (1.0 - mag) + drift_dir * mag
                    target_candidate = "User_A0"
                    alert_reason = "USER KERNEL EXPLOIT ACTIVITY (IN-FLIGHT)"
                else:
                    # Step 14+: Confirmed phase-space breach
                    drift_dir = -self.clean_centroids[1].copy()
                    mag = 0.48 + min(0.18, (step - 14) * 0.02)
                    # Introduce kinematic jump component
                    drift_dir[step % self.latent_dim] += 0.4
                    z = z * (1.0 - mag) + drift_dir * mag
                    target_candidate = "User_A0" if step < 16 else "User_A1"
                    alert_reason = "LATERAL DRIFT: PRIVILEGE ESCALATION" if step < 16 else "LATERAL DRIFT: LAN EXPANSION"
            else:
                # Phase 5: Stalled adversary
                drift_dir = -self.clean_centroids[1]
                mag = 0.32
                z = z * (1.0 - mag) + drift_dir * mag
                target_candidate = "User_A1"
                alert_reason = "DAMPED RESIDUAL DRIFT"
            return z / np.linalg.norm(z), target_candidate, alert_reason

        # Case D: Net A Restricted (Zone 0, blue_agent_0)
        if agent_idx == 0:
            if phase_id == 4:
                # Steps 19-24: Adversary probes across Gateway into Restricted perimeter
                drift_dir = -self.clean_centroids[0]
                mag = 0.42 + (step - 19) * 0.025
                drift_dir[(step * 3) % self.latent_dim] += 0.35
                z = z * (1.0 - mag) + drift_dir * mag
                target_candidate = "Server_A1" if step < 22 else "GW_A_Restr"
                alert_reason = "RESTRICTED WAN CONDUIT PROBE"
            elif phase_id == 5:
                # Stalled at firewall
                drift_dir = -self.clean_centroids[0]
                mag = 0.25
                z = z * (1.0 - mag) + drift_dir * mag
                target_candidate = "Server_A1"
                alert_reason = "FIREWALL BLOCKED PERIMETER PROBE"
            return z / np.linalg.norm(z), target_candidate, alert_reason

        return z / np.linalg.norm(z), None, "NOMINAL ENTERPRISE MANIFOLD"

    def update_step(self, step: int, plan: Any) -> None:
        """Advance anomaly engine for all 5 agents at the given scenario step."""
        max_score = 0.0
        alert_agent = None
        target_host = None
        highest_diag: dict[str, float] = {}

        for info in self.agents_info:
            a_id = info["agent_id"]
            curr_state = self.agent_states[a_id]

            new_z, cand_host, reason = self._generate_agent_latent(a_id, step, plan)
            diag = self.compute_anomaly(
                z_norm=new_z,
                prev_z_norm=curr_state.z_norm,
                step_count=step,
            )

            score = diag["score"]
            # Research thresholding condition: score >= tau AND step > H (history warmup)
            has_alert = (score >= self.alert_threshold) and (step > self.history_len)

            if has_alert:
                status_label = "ACT (PHASE ALERT)"
                status_color = "act"
            elif score >= (self.alert_threshold - 0.07):
                status_label = "MONITORING (TRANSITION)"
                status_color = "warn"
            else:
                status_label = "NOMINAL (SLEEP)"
                status_color = "sleep"

            # Update agent state
            curr_state.step = step
            curr_state.score = score
            curr_state.d_cluster = diag["d_cluster"]
            curr_state.v_t = diag["v_t"]
            curr_state.v_anomaly = diag["v_anomaly"]
            curr_state.prev_z_norm = curr_state.z_norm.copy()
            curr_state.z_norm = new_z.copy()
            curr_state.has_phase_alert = has_alert
            curr_state.status_label = status_label
            curr_state.status_color_type = status_color
            curr_state.candidate_target_host = cand_host if has_alert or status_color == "warn" else None
            curr_state.alert_reason = reason

            if score > max_score:
                max_score = score
                highest_diag = diag
                if has_alert:
                    alert_agent = a_id
                    target_host = cand_host

        # Update global command center summary
        self.global_anomaly_score = max_score
        self.global_d_cluster = highest_diag.get("d_cluster", 0.10)
        self.global_v_anomaly = highest_diag.get("v_anomaly", 0.0)
        self.global_v_t = highest_diag.get("v_t", self.clean_mean_vel)
        self.active_alert = (max_score >= self.alert_threshold and step > self.history_len)
        self.primary_alert_agent = alert_agent
        self.primary_target_host = target_host
