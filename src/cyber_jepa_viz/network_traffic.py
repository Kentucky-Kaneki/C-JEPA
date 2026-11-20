"""
Network Traffic Animation Manager for Cyber-JEPA Visualization (M2).

Simulates simultaneous Green Team legitimate enterprise communications and
Red Team adversary exploit/probe packets along valid topological graph conduits.
"""

from dataclasses import dataclass, field
import math
import random
import pygame

from cyber_jepa_viz.config import (
    COLOR_GREEN_USER,
    COLOR_RED_ATTACK,
    COLOR_CYAN_GLOW,
    COLOR_AMBER_WARN,
)


@dataclass
class PacketParticle:
    """An animated telemetry packet moving along a network edge."""
    id: int
    traffic_type: str         # 'green' (legitimate) or 'red' (adversary)
    u: str                    # Source host ID
    v: str                    # Destination host ID
    progress: float = 0.0     # 0.0 to 1.0 along the edge
    speed: float = 0.6        # Traversal speed (progress per second)
    color: tuple[int, int, int] = COLOR_GREEN_USER
    radius: float = 3.5
    label: str = ""

    def update(self, dt: float) -> bool:
        """Advance packet along conduit. Returns True if packet is still active."""
        self.progress += self.speed * dt
        return self.progress < 1.0


class TrafficManager:
    """Orchestrates concurrent Green and Red animated packet traffic."""

    def __init__(self, valid_conduits: list[tuple[str, str]]):
        self.valid_conduits = valid_conduits
        self.packets: list[PacketParticle] = []
        self._next_id = 0

        # Legitimate Green communication routes (bidirectional)
        self.green_routes = [
            ("HQ_Office0", "HQ_WebServer"),
            ("HQ_Office0", "GW_HQ"),
            ("HQ_Admin", "GW_HQ"),
            ("User_B0", "User_B1"),
            ("User_B1", "GW_B_Oper"),
            ("User_A2", "GW_A_Oper"),
            ("GW_B_Oper", "GW_HQ"),
            ("CrownJewel_A", "Server_A1"),
            ("CrownJewel_B", "Server_B1"),
        ]

        # Spawn timers
        self.green_spawn_timer = 0.0
        self.green_spawn_interval = 0.35   # Spawn a legitimate packet every ~350ms
        self.red_spawn_timer = 0.0
        self.red_spawn_interval = 0.22     # Spawn exploit packets faster when attack is active

        # Live simulation counters for illustrative traffic observations
        self.delivered_green_packets: int = 0
        self.blocked_green_packets: int = 0

    def clear(self) -> None:
        """Clear all active packets."""
        self.packets.clear()

    def reset(self) -> None:
        """Reset all active packets and simulation traffic counters."""
        self.packets.clear()
        self.delivered_green_packets = 0
        self.blocked_green_packets = 0
        self.green_spawn_timer = 0.0
        self.red_spawn_timer = 0.0

    def is_route_available(
        self,
        u: str,
        v: str,
        contained_hosts: set[str] | None = None,
        restoring_hosts: set[str] | None = None,
    ) -> bool:
        """Check whether conduit between u and v is open for legitimate traffic."""
        contained = contained_hosts or set()
        restoring = restoring_hosts or set()
        return not (u in contained or v in contained or u in restoring or v in restoring)

    def update(
        self,
        dt: float,
        active_attack_conduits: list[tuple[str, str]],
        playback_speed: float = 1.0,
        contained_hosts: set[str] | None = None,
        restoring_hosts: set[str] | None = None,
    ) -> None:
        """
        Advance existing packets and spawn new Green and Red packets.
        Enforces conduit severance: contained and restoring hosts drop all transit traffic.
        """
        effective_dt = dt * playback_speed
        contained = contained_hosts or set()
        restoring = restoring_hosts or set()

        # 1. Update existing packets; drop any packets hitting newly contained or restoring hosts
        surviving_packets: list[PacketParticle] = []
        for p in self.packets:
            if p.u in contained or p.v in contained or p.u in restoring or p.v in restoring:
                if p.traffic_type == "green":
                    self.blocked_green_packets += 1
                continue  # Packet dropped at isolation boundary
            if p.update(effective_dt):
                surviving_packets.append(p)
            elif p.traffic_type == "green":
                self.delivered_green_packets += 1
        self.packets = surviving_packets

        # 2. Spawn Green legitimate enterprise traffic
        self.green_spawn_timer += effective_dt
        if self.green_spawn_timer >= self.green_spawn_interval:
            self.green_spawn_timer = 0.0
            u, v = random.choice(self.green_routes)
            if random.random() < 0.5:
                u, v = v, u

            # Check if chosen route traverses an isolated or restoring host
            if not self.is_route_available(u, v, contained, restoring):
                self.blocked_green_packets += 1
            else:
                speed = random.uniform(0.45, 0.75)
                self._spawn_packet("green", u, v, speed, COLOR_GREEN_USER, radius=3.2)

        # 3. Spawn Red adversary exploit/probe packets if attack conduits are active
        # Conduits entering a contained gateway or host are blocked
        valid_red_conduits = [
            (cu, cv) for (cu, cv) in active_attack_conduits
            if cv not in contained and cu not in contained
        ]
        if valid_red_conduits:
            self.red_spawn_timer += effective_dt
            if self.red_spawn_timer >= self.red_spawn_interval:
                self.red_spawn_timer = 0.0
                u, v = random.choice(valid_red_conduits)
                speed = random.uniform(0.70, 1.10)
                self._spawn_packet("red", u, v, speed, COLOR_RED_ATTACK, radius=4.5)

    def _spawn_packet(
        self,
        traffic_type: str,
        u: str,
        v: str,
        speed: float,
        color: tuple[int, int, int],
        radius: float = 3.5,
    ) -> None:
        """Internal helper to instantiate a packet."""
        pkt = PacketParticle(
            id=self._next_id,
            traffic_type=traffic_type,
            u=u,
            v=v,
            progress=0.0,
            speed=speed,
            color=color,
            radius=radius,
        )
        self._next_id += 1
        self.packets.append(pkt)

    def draw(
        self,
        surface: pygame.Surface,
        host_positions: dict[str, tuple[float, float]],
    ) -> None:
        """Render all active packet particles with trailing glow onto the canvas."""
        for p in self.packets:
            if p.u not in host_positions or p.v not in host_positions:
                continue

            x1, y1 = host_positions[p.u]
            x2, y2 = host_positions[p.v]

            # Current position
            px = x1 + (x2 - x1) * p.progress
            py = y1 + (y2 - y1) * p.progress

            pos_curr = (int(px), int(py))

            # Draw outer glow ring for visibility
            if p.traffic_type == "red":
                glow_col = (255, 80, 80)
                pygame.draw.circle(surface, glow_col, pos_curr, int(p.radius + 3), width=1)
                pygame.draw.circle(surface, p.color, pos_curr, int(p.radius))
            else:
                glow_col = (80, 255, 160)
                pygame.draw.circle(surface, glow_col, pos_curr, int(p.radius + 2), width=1)
                pygame.draw.circle(surface, p.color, pos_curr, int(p.radius))

            # Draw a subtle trailing particle
            trail_progress = max(0.0, p.progress - 0.05)
            tx = x1 + (x2 - x1) * trail_progress
            ty = y1 + (y2 - y1) * trail_progress
            pygame.draw.circle(surface, p.color, (int(tx), int(ty)), int(max(1.5, p.radius - 1.5)))
