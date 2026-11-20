"""
Deterministic Red Team Attack Simulation for Cyber-JEPA Visualization (M2).

Models a realistic, multi-stage 29-step adversary killchain along verified
topological network conduits, demonstrating reconnaissance, initial foothold,
privilege escalation, lateral movement, and mission infrastructure exposure.
"""

from dataclasses import dataclass, field
from typing import Any

from cyber_jepa_viz.host_state import HostStateManager, CompromiseLevel, OperationalState


@dataclass
class StepAttackPlan:
    """Deterministic adversary actions and state transitions for a single step."""
    step: int
    phase_name: str
    phase_id: int                    # 1..5
    narrative: str
    attacker_pos_host: str | None    # Host where adversary currently holds execution
    active_attack_conduits: list[tuple[str, str]] = field(default_factory=list)
    targeted_host: str | None = None
    affected_zone_id: int | None = None
    affected_agent_id: str | None = None
    crown_jewels_safe: bool = True


class AttackSimulator:
    """Manages the deterministic 29-step illustrative adversary progression."""

    def __init__(self, state_mgr: HostStateManager):
        self.state_mgr = state_mgr
        self.plans: dict[int, StepAttackPlan] = {}
        self._build_29_step_plan()

    def _build_29_step_plan(self) -> None:
        """Construct the 29-step killchain aligned with valid topology edges."""
        # -------------------------------------------------------------
        # Phase 1: Reconnaissance (Steps 0–6)
        # External probing of Public Web Server and Ingress Gateway
        # -------------------------------------------------------------
        self.plans[0] = StepAttackPlan(
            step=0,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="Nominal baseline operations. External adversary scans perimeter port surface.",
            attacker_pos_host=None,
            active_attack_conduits=[],
            affected_zone_id=4,
            affected_agent_id="blue_agent_4",
        )
        self.plans[1] = StepAttackPlan(
            step=1,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="Adversary issues HTTP vulnerability probe against HQ Public Web Portal (10.3.2.10).",
            attacker_pos_host=None,
            active_attack_conduits=[("GW_HQ", "HQ_WebServer")],
            targeted_host="HQ_WebServer",
            affected_zone_id=4,
            affected_agent_id="blue_agent_4",
        )
        self.plans[2] = StepAttackPlan(
            step=2,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="HQ Web Server port scan completed. Service responses reveal web application version.",
            attacker_pos_host=None,
            active_attack_conduits=[],
            targeted_host="HQ_WebServer",
            affected_zone_id=4,
            affected_agent_id="blue_agent_4",
        )
        self.plans[3] = StepAttackPlan(
            step=3,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="Adversary shifts reconnaissance to Net A Operational Ingress via WAN backbone conduit.",
            attacker_pos_host=None,
            active_attack_conduits=[("GW_HQ", "GW_A_Oper")],
            targeted_host="GW_A_Oper",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[4] = StepAttackPlan(
            step=4,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="Subnet sweep of Net A Operational (10.1.2.0/24). Probing Workstation User_A0.",
            attacker_pos_host=None,
            active_attack_conduits=[("GW_A_Oper", "User_A0")],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[5] = StepAttackPlan(
            step=5,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="User_A0 identified running vulnerable client daemon. Adversary prepares exploit vector.",
            attacker_pos_host=None,
            active_attack_conduits=[("GW_A_Oper", "User_A0")],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[6] = StepAttackPlan(
            step=6,
            phase_name="Reconnaissance & Pre-Attack",
            phase_id=1,
            narrative="Reconnaissance phase concludes. All hosts remain uncompromised. Blue agents in nominal monitor.",
            attacker_pos_host=None,
            active_attack_conduits=[],
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )

        # -------------------------------------------------------------
        # Phase 2: Initial Foothold (Steps 7–12)
        # Exploit delivered to User_A0; User privilege session established
        # -------------------------------------------------------------
        self.plans[7] = StepAttackPlan(
            step=7,
            phase_name="Initial Foothold & Breach",
            phase_id=2,
            narrative="Exploit payload transmitted through Net A Operational Gateway to User_A0.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[("GW_A_Oper", "User_A0")],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[8] = StepAttackPlan(
            step=8,
            phase_name="Initial Foothold & Breach",
            phase_id=2,
            narrative="INITIAL BREACH: User privilege shell spawned on User_A0. Adversary foothold active.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[9] = StepAttackPlan(
            step=9,
            phase_name="Initial Foothold & Breach",
            phase_id=2,
            narrative="Adversary runs local host discovery on User_A0 (querying active processes and network routes).",
            attacker_pos_host="User_A0",
            active_attack_conduits=[],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[10] = StepAttackPlan(
            step=10,
            phase_name="Initial Foothold & Breach",
            phase_id=2,
            narrative="Adversary establishes persistence mechanism via user startup task on User_A0.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[11] = StepAttackPlan(
            step=11,
            phase_name="Initial Foothold & Breach",
            phase_id=2,
            narrative="Adversary tests outbound egress beaconing from User_A0 to external command server.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[("User_A0", "GW_A_Oper")],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[12] = StepAttackPlan(
            step=12,
            phase_name="Initial Foothold & Breach",
            phase_id=2,
            narrative="Foothold established. Staging local privilege escalation exploit binary on User_A0.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )

        # -------------------------------------------------------------
        # Phase 3: Privilege Escalation & Lateral Movement (Steps 13–18)
        # Root escalation on User_A0; lateral movement to User_A1
        # -------------------------------------------------------------
        self.plans[13] = StepAttackPlan(
            step=13,
            phase_name="Privilege Escalation & Lateral Pivot",
            phase_id=3,
            narrative="PRIVILEGE ESCALATION: Kernel exploit executed on User_A0. Access escalated to ROOT.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[],
            targeted_host="User_A0",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[14] = StepAttackPlan(
            step=14,
            phase_name="Privilege Escalation & Lateral Pivot",
            phase_id=3,
            narrative="Adversary harvests cached credentials from User_A0 memory and scans peer User_A1.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[("User_A0", "User_A1")],
            targeted_host="User_A1",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[15] = StepAttackPlan(
            step=15,
            phase_name="Privilege Escalation & Lateral Pivot",
            phase_id=3,
            narrative="LATERAL PIVOT: Lateral exploit transmitted across internal LAN conduit User_A0 -> User_A1.",
            attacker_pos_host="User_A0",
            active_attack_conduits=[("User_A0", "User_A1")],
            targeted_host="User_A1",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[16] = StepAttackPlan(
            step=16,
            phase_name="Privilege Escalation & Lateral Pivot",
            phase_id=3,
            narrative="User_A1 breached (User Privilege). Dual foothold established in Net A Operational zone.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            targeted_host="User_A1",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[17] = StepAttackPlan(
            step=17,
            phase_name="Privilege Escalation & Lateral Pivot",
            phase_id=3,
            narrative="Adversary leverages User_A1 to probe Net A Operational Gateway towards the Restricted enclave.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("User_A1", "GW_A_Oper")],
            targeted_host="GW_A_Oper",
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[18] = StepAttackPlan(
            step=18,
            phase_name="Privilege Escalation & Lateral Pivot",
            phase_id=3,
            narrative="Gateway routing table inspected. Adversary discovers inter-zone backbone to Restricted Mission Servers.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("GW_A_Oper", "GW_A_Restr")],
            targeted_host="GW_A_Restr",
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )

        # -------------------------------------------------------------
        # Phase 4: Threat Exposure & Mission Perimeter Assault (Steps 19–24)
        # Attempted access to Restricted Zone and Crown Jewel Alpha
        # -------------------------------------------------------------
        self.plans[19] = StepAttackPlan(
            step=19,
            phase_name="Mission Perimeter Assault",
            phase_id=4,
            narrative="Adversary attempts routing crossing from GW_A_Oper to GW_A_Restr targeting Mission Server A1.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("GW_A_Oper", "GW_A_Restr")],
            targeted_host="Server_A1",
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )
        self.plans[20] = StepAttackPlan(
            step=20,
            phase_name="Mission Perimeter Assault",
            phase_id=4,
            narrative="Restricted zone boundary alert: Exploit probes hitting Auxiliary Mission Server A1 (10.1.1.11).",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("GW_A_Restr", "Server_A1")],
            targeted_host="Server_A1",
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )
        self.plans[21] = StepAttackPlan(
            step=21,
            phase_name="Mission Perimeter Assault",
            phase_id=4,
            narrative="THREAT EXPOSURE: Adversary scans Crown Jewel Alpha (10.1.1.10). Critical mission asset in line of sight.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("GW_A_Restr", "CrownJewel_A")],
            targeted_host="CrownJewel_A",
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )
        self.plans[22] = StepAttackPlan(
            step=22,
            phase_name="Mission Perimeter Assault",
            phase_id=4,
            narrative="Adversary attempts credential spraying against Crown Jewel Alpha authentication daemon.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("Server_A1", "CrownJewel_A")],
            targeted_host="CrownJewel_A",
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )
        self.plans[23] = StepAttackPlan(
            step=23,
            phase_name="Mission Perimeter Assault",
            phase_id=4,
            narrative="Crown Jewel perimeter firewall drops unauthorized RPC connections. Ingress foothold stalled.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            targeted_host="CrownJewel_A",
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )
        self.plans[24] = StepAttackPlan(
            step=24,
            phase_name="Mission Perimeter Assault",
            phase_id=4,
            narrative="Adversary attempts secondary lateral probe to Net B Restricted. Boundary router filters drop packet.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[("GW_A_Restr", "GW_B_Restr")],
            targeted_host="GW_B_Restr",
            affected_zone_id=2,
            affected_agent_id="blue_agent_2",
        )

        # -------------------------------------------------------------
        # Phase 5: Scenario Conclusion (Steps 25–29)
        # Threat exposure summarized; Crown Jewels intact
        # -------------------------------------------------------------
        self.plans[25] = StepAttackPlan(
            step=25,
            phase_name="Scenario Conclusion & State Summary",
            phase_id=5,
            narrative="Adversary attack stalls at restricted boundary. Lateral movement contained within Operational zone.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[26] = StepAttackPlan(
            step=26,
            phase_name="Scenario Conclusion & State Summary",
            phase_id=5,
            narrative="Compromised host status: User_A0 (Root), User_A1 (User). Zero mission data exfiltrated.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[27] = StepAttackPlan(
            step=27,
            phase_name="Scenario Conclusion & State Summary",
            phase_id=5,
            narrative="Crown Jewel Alpha (Zone 0) and Crown Jewel Bravo (Zone 2) remain 100% UNCOMPROMISED.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            affected_zone_id=0,
            affected_agent_id="blue_agent_0",
        )
        self.plans[28] = StepAttackPlan(
            step=28,
            phase_name="Scenario Conclusion & State Summary",
            phase_id=5,
            narrative="Adversary sessions idle. Telemetry exhibits clear anomalous departure from nominal manifold.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            affected_zone_id=1,
            affected_agent_id="blue_agent_1",
        )
        self.plans[29] = StepAttackPlan(
            step=29,
            phase_name="Scenario Conclusion & State Summary",
            phase_id=5,
            narrative="SCENARIO COMPLETE: Crown Jewels preserved. Network state ready for M3 Cyber-JEPA anomaly evaluation.",
            attacker_pos_host="User_A1",
            active_attack_conduits=[],
            affected_zone_id=None,
            affected_agent_id=None,
        )

    def apply_single_step(self, s: int, defense_engine: Any = None) -> StepAttackPlan:
        """Apply deterministic state transitions for a single step s onto HostStateManager."""
        clamped_step = max(0, min(29, s))
        p = self.plans[clamped_step]
        self.state_mgr.clear_target_flags()

        if defense_engine is None:
            # Baseline unmitigated attack killchain (M2 replay)
            if s == 1:
                self.state_mgr.set_suspicious("HQ_WebServer", s, "External HTTP vulnerability scan detected")
            elif s in (4, 5):
                self.state_mgr.set_suspicious("User_A0", s, "Port scanning and service enumeration probe")

            if s >= 8 and s < 13:
                self.state_mgr.set_compromise("User_A0", CompromiseLevel.USER, s, "Vulnerable daemon exploited")
            elif s >= 13:
                self.state_mgr.set_compromise("User_A0", CompromiseLevel.ROOT, 13, "Local kernel privilege escalation")

            if s in (14, 15):
                self.state_mgr.set_suspicious("User_A1", s, "Lateral probe from User_A0")
            elif s >= 16:
                self.state_mgr.set_compromise("User_A1", CompromiseLevel.USER, 16, "Remote credential reuse exploit")

            if s in (20,):
                self.state_mgr.set_under_attack("Server_A1", s, "Lateral exploit sweep")
            elif s in (21, 22):
                self.state_mgr.set_under_attack("CrownJewel_A", s, "Unauthorized authentication spray")
            elif s == 24:
                self.state_mgr.set_under_attack("GW_B_Restr", s, "WAN router sweep")

            if p.targeted_host:
                self.state_mgr.set_under_attack(p.targeted_host, s, p.narrative)

            return p

        # Closed-loop defense mode (M4):
        st_a0 = self.state_mgr.get_state("User_A0")
        st_a1 = self.state_mgr.get_state("User_A1")
        st_gw = self.state_mgr.get_state("GW_A_Restr")

        if s == 1:
            self.state_mgr.set_suspicious("HQ_WebServer", s, "External HTTP vulnerability scan detected")
        elif s in (4, 5):
            self.state_mgr.set_suspicious("User_A0", s, "Port scanning and service enumeration probe")

        # Breach on User_A0 only occurs if User_A0 has NOT been restored
        if st_a0.operational_state != OperationalState.REMEDIATED:
            if s >= 8 and s < 13:
                self.state_mgr.set_compromise("User_A0", CompromiseLevel.USER, s, "Vulnerable daemon exploited")
            elif s == 13:
                self.state_mgr.set_compromise("User_A0", CompromiseLevel.ROOT, 13, "Local kernel privilege escalation")

        # If User_A0 was restored at step 14, adversary attempts pivot to User_A1 at step 15
        if s == 15 and st_a0.operational_state == OperationalState.REMEDIATED:
            self.state_mgr.set_suspicious("User_A1", s, "Residual lateral probe detected; launchpad on User_A0 severed")

        # Restricted perimeter probe: stopped if GW_A_Restr is contained
        if s in (19, 20):
            if not st_gw.is_contained:
                self.state_mgr.set_under_attack("GW_A_Restr", s, "Adversary WAN routing crossing probe")
                self.state_mgr.set_suspicious("Server_A1", s, "Perimeter boundary probe")

        # If GW_A_Restr is contained, Crown Jewels are protected:
        if s in (21, 22):
            if not st_gw.is_contained:
                self.state_mgr.set_under_attack("CrownJewel_A", s, "Unauthorized authentication spray")

        if s == 24:
            self.state_mgr.set_under_attack("GW_B_Restr", s, "Dropped WAN sweep")

        closed_loop_narratives = {
            14: "AUTONOMOUS DEFENSE: blue_agent_1 detects S_t=0.52 (>= tau) and RESTORES User_A0. Root revoked, attacker session terminated.",
            15: "Adversary launchpad on User_A0 neutralized. Lateral probe deflected to User_A1. User_A0 on cooldown (1 step remaining).",
            16: "AUTONOMOUS DEFENSE: blue_agent_1 CONTAINS User_A1. Lateral LAN conduit severed. Foothold eradicated.",
            17: "Net A Operational zone secured. User_A0 clean, User_A1 contained. blue_agent_1 relaxes to SLEEP.",
            20: "Restricted perimeter alert: Adversary WAN probe at GW_A_Restr. blue_agent_0 enters ACT state.",
            21: "AUTONOMOUS DEFENSE: blue_agent_0 CONTAINS GW_A_Restr. Restricted boundary locked down. Crown Jewel Alpha protected.",
            22: "Adversary probes against Crown Jewel Alpha dropped by contained gateway. Zero unauthorized access.",
            24: "Adversary secondary probe against GW_B_Restr dropped by boundary filter. Crown Jewel Bravo remains unattacked.",
            25: "Scenario recovery: All adversary footholds eliminated. Cooldowns expiring. Agents returning to SLEEP.",
            29: "CLOSED-LOOP DEFENSE COMPLETE: Crown Jewel Alpha preserved via proactive containment; Crown Jewel Bravo intact (unattacked). Legitimate enterprise communications sustained on unaffected conduits.",
        }

        active_narrative = closed_loop_narratives.get(clamped_step, p.narrative)
        return StepAttackPlan(
            step=p.step,
            phase_name=p.phase_name,
            phase_id=p.phase_id,
            narrative=active_narrative,
            attacker_pos_host=None if (clamped_step >= 14 and st_a0.operational_state == OperationalState.REMEDIATED) else p.attacker_pos_host,
            active_attack_conduits=[] if (clamped_step >= 21 and st_gw.is_contained) else p.active_attack_conduits,
            targeted_host=None if clamped_step >= 25 else p.targeted_host,
            affected_zone_id=p.affected_zone_id,
            affected_agent_id=p.affected_agent_id,
            crown_jewels_safe=True,
        )

    def apply_step(self, step: int, defense_engine: Any = None) -> StepAttackPlan:
        """
        Apply deterministic state transitions for the given step onto HostStateManager.
        If defense_engine is None, executes the baseline unmitigated attack scenario.
        """
        clamped_step = max(0, min(29, step))
        self.state_mgr.reset_all()
        for s in range(clamped_step + 1):
            p = self.apply_single_step(s, defense_engine=defense_engine)
        return p
