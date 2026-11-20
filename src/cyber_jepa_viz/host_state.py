"""
Host operational state and compromise management system for Cyber-JEPA Visualization.
Decouples state tracking, history logging, and privilege levels from rendering.
"""

from enum import Enum
from dataclasses import dataclass, field
from typing import Any


class CompromiseLevel(str, Enum):
    """Adversary privilege access level."""
    NONE = "None"
    USER = "User"
    ROOT = "Root"


class OperationalState(str, Enum):
    """Operational security status of an enterprise host."""
    NORMAL = "Normal"
    SUSPICIOUS = "Suspicious"
    USER_COMPROMISED = "User Compromised"
    ROOT_COMPROMISED = "Root Compromised"
    UNDER_ATTACK = "Under Attack"
    CONTAINED = "Contained"
    REMEDIATED = "Remediated"


@dataclass
class HostRuntimeState:
    """Dynamic state attributes of a single host in the simulation."""
    host_id: str
    operational_state: OperationalState = OperationalState.NORMAL
    compromise_level: CompromiseLevel = CompromiseLevel.NONE
    attacker_present: bool = False
    targeted: bool = False
    is_contained: bool = False
    last_defense_action: str | None = None
    last_defense_agent: str | None = None
    last_defense_step: int | None = None
    last_defense_outcome: str | None = None
    history: list[str] = field(default_factory=list)
    defense_history: list[str] = field(default_factory=list)

    def reset(self) -> None:
        """Reset host back to clean nominal state."""
        self.operational_state = OperationalState.NORMAL
        self.compromise_level = CompromiseLevel.NONE
        self.attacker_present = False
        self.targeted = False
        self.is_contained = False
        self.last_defense_action = None
        self.last_defense_agent = None
        self.last_defense_step = None
        self.last_defense_outcome = None
        self.history.clear()
        self.defense_history.clear()

    def record_event(self, step: int, event_desc: str) -> None:
        """Add timestamped event to host audit trail."""
        self.history.append(f"Step {step:02d}: {event_desc}")

    def record_defense_event(self, step: int, agent_id: str, action: str, outcome: str) -> None:
        """Add timestamped defensive intervention to host audit trail."""
        desc = f"Step {step:02d}: [{agent_id}] {action} -> {outcome}"
        self.defense_history.append(desc)
        self.history.append(desc)


class HostStateManager:
    """Central repository managing the states of all hosts in the network."""

    def __init__(self, host_ids: list[str]):
        self.states: dict[str, HostRuntimeState] = {
            h_id: HostRuntimeState(host_id=h_id) for h_id in host_ids
        }

    def reset_all(self) -> None:
        """Reset all hosts to clean initial states."""
        for state in self.states.values():
            state.reset()

    def get_state(self, host_id: str) -> HostRuntimeState:
        """Retrieve state for a specific host."""
        if host_id not in self.states:
            self.states[host_id] = HostRuntimeState(host_id=host_id)
        return self.states[host_id]

    def set_compromise(self, host_id: str, level: CompromiseLevel, step: int, reason: str = "") -> None:
        """Update compromise level and transition operational state."""
        st = self.get_state(host_id)
        st.compromise_level = level

        if level == CompromiseLevel.ROOT:
            st.operational_state = OperationalState.ROOT_COMPROMISED
            st.attacker_present = True
            st.record_event(step, f"Root escalation: {reason}" if reason else "Privilege escalated to Root")
        elif level == CompromiseLevel.USER:
            st.operational_state = OperationalState.USER_COMPROMISED
            st.attacker_present = True
            st.record_event(step, f"User breach: {reason}" if reason else "Initial user foothold established")
        else:
            st.operational_state = OperationalState.NORMAL
            st.attacker_present = False
            st.record_event(step, "Remediated to clean nominal state")

    def set_suspicious(self, host_id: str, step: int, reason: str) -> None:
        """Mark host as suspicious without confirmed compromise."""
        st = self.get_state(host_id)
        if st.compromise_level == CompromiseLevel.NONE:
            st.operational_state = OperationalState.SUSPICIOUS
            st.record_event(step, f"Suspicious activity: {reason}")

    def set_under_attack(self, host_id: str, step: int, attack_type: str) -> None:
        """Mark host as an active adversary target."""
        st = self.get_state(host_id)
        st.targeted = True
        st.record_event(step, f"Targeted probe: {attack_type}")

    def clear_target_flags(self) -> None:
        """Clear transient targeting markers across all hosts."""
        for st in self.states.values():
            st.targeted = False

    def restore_host(self, host_id: str, step: int, agent_id: str, reason: str = "Host restored to clean baseline") -> bool:
        """
        Execute defensive Restore action on target host.
        Re-images host, evicts attacker session, clears privileges, resets to clean nominal state.
        """
        st = self.get_state(host_id)
        st.compromise_level = CompromiseLevel.NONE
        st.operational_state = OperationalState.REMEDIATED
        st.attacker_present = False
        st.targeted = False
        st.is_contained = False
        st.last_defense_action = "Restore"
        st.last_defense_agent = agent_id
        st.last_defense_step = step
        st.last_defense_outcome = "SUCCESS (HOST RESTORED)"
        st.record_defense_event(step, agent_id, "Restore", reason)
        return True

    def remove_access(self, host_id: str, step: int, agent_id: str, reason: str = "Attacker session terminated") -> bool:
        """
        Execute defensive Remove action on target host.
        Terminates adversary session/process without full re-imaging.
        """
        st = self.get_state(host_id)
        st.compromise_level = CompromiseLevel.NONE
        st.operational_state = OperationalState.NORMAL
        st.attacker_present = False
        st.last_defense_action = "Remove"
        st.last_defense_agent = agent_id
        st.last_defense_step = step
        st.last_defense_outcome = "SUCCESS (SESSION CLEARED)"
        st.record_defense_event(step, agent_id, "Remove", reason)
        return True

    def contain_host(self, host_id: str, step: int, agent_id: str, reason: str = "Conduit isolated via containment") -> bool:
        """
        Execute defensive Contain action on target host.
        Isolates conduits, preventing attacker lateral movement through the host.
        """
        st = self.get_state(host_id)
        st.is_contained = True
        st.operational_state = OperationalState.CONTAINED
        st.last_defense_action = "Contain"
        st.last_defense_agent = agent_id
        st.last_defense_step = step
        st.last_defense_outcome = "SUCCESS (HOST CONTAINED)"
        st.record_defense_event(step, agent_id, "Contain", reason)
        return True
