"""
CAGE 4 Enterprise 5-Zone Network Topology Schema and Graph Model.

Models the 5 enterprise security enclaves, hosts, IP addresses, subnets, and conduits
derived from the AAAI 2025 TTCP CAGE Challenge 4 Dec-POMDP specification.
Fully responsive to both 1600x900 and 1280x720 display canvas boundaries.
"""

from dataclasses import dataclass, field
import math
import random
import pygame


@dataclass
class HostNode:
    """Represents an individual enterprise computing host."""
    id: str
    name: str
    host_type: str        # 'crown_jewel', 'server', 'workstation', 'gateway'
    zone_id: int          # 0..4
    zone_name: str
    agent_id: str         # blue_agent_0 .. blue_agent_4
    ip: str
    subnet: str
    x: float
    y: float
    radius: float = 14.0

    # Operational status
    compromised: bool = False
    compromise_level: str = "None"   # 'None', 'User', 'Root'
    green_activity: bool = True       # Legitimate enterprise traffic
    blue_cooldown: int = 0            # Defensive cooldown counter
    last_action: str = "Sleep"        # Most recent defensive action

    # Visual animation states
    pulse_phase: float = field(default_factory=lambda: random.uniform(0.0, math.pi * 2))
    alert_flash: float = 0.0

    def contains_point(self, px: int, py: int) -> bool:
        """Hit test for mouse hover or selection."""
        dx = self.x - px
        dy = self.y - py
        return (dx * dx + dy * dy) <= (self.radius + 6) ** 2


@dataclass
class NetworkConduit:
    """Represents a physical or virtual routing link between hosts."""
    u: str
    v: str
    conduit_type: str = "intra_zone"   # 'intra_zone' or 'backbone'
    activity_level: float = 0.2        # 0.0 (idle) to 1.0 (heavy traffic)
    is_compromised_path: bool = False  # Highlights active adversary lateral movement


@dataclass
class EnterpriseZone:
    """Represents one of the 5 partitioned security enclaves."""
    zone_id: int
    name: str
    short_name: str
    agent_id: str
    role_description: str
    short_role: str
    rect: pygame.Rect
    color: tuple[int, int, int]
    host_ids: list[str] = field(default_factory=list)


class CAGE4Topology:
    """Graph manager for the CAGE 4 Enterprise Network Topology."""

    def __init__(self, bounds: pygame.Rect):
        self.bounds = bounds
        self.hosts: dict[str, HostNode] = {}
        self.conduits: list[NetworkConduit] = []
        self.zones: dict[int, EnterpriseZone] = {}
        self.hovered_host_id: str | None = None
        self.selected_host_id: str | None = None
        self._build_topology()

    def resize(self, bounds: pygame.Rect) -> None:
        """Recompute topology layout when canvas rect changes."""
        self.bounds = bounds
        self.hosts.clear()
        self.conduits.clear()
        self.zones.clear()
        self._build_topology()

    def _build_topology(self) -> None:
        """Construct the 5 enterprise zones with responsive coordinates."""
        bx, by, bw, bh = self.bounds.x, self.bounds.y, self.bounds.width, self.bounds.height
        scale = min(bw / 1000.0, bh / 700.0)

        # Offsets to account for panel header at top (26px) and narrative bar at bottom (32px)
        top_offset = 26
        bottom_offset = 32
        content_y = by + top_offset
        content_h = bh - top_offset - bottom_offset

        pad_x = max(8, int(bw * 0.012))
        pad_y = max(6, int(content_h * 0.015))
        col_w = (bw - pad_x * 4) / 3.0
        row_h = (content_h - pad_y * 3) / 2.0

        r_zone0 = pygame.Rect(int(bx + pad_x), int(content_y + pad_y), int(col_w), int(row_h))
        r_zone1 = pygame.Rect(int(bx + pad_x), int(content_y + pad_y * 2 + row_h), int(col_w), int(row_h))
        r_zone2 = pygame.Rect(int(bx + pad_x * 2 + col_w), int(content_y + pad_y), int(col_w), int(row_h))
        r_zone3 = pygame.Rect(int(bx + pad_x * 2 + col_w), int(content_y + pad_y * 2 + row_h), int(col_w), int(row_h))
        r_zone4 = pygame.Rect(int(bx + pad_x * 3 + col_w * 2), int(content_y + pad_y), int(col_w), int(content_h - pad_y * 2))

        self.zones[0] = EnterpriseZone(
            zone_id=0,
            name="Deployed Net A: Restricted",
            short_name="Net A Restricted",
            agent_id="blue_agent_0",
            role_description="Mission Servers & Primary Crown Jewel",
            short_role="Crown Jewel Alpha Enclave",
            rect=r_zone0,
            color=(41, 121, 255),
        )
        self.zones[1] = EnterpriseZone(
            zone_id=1,
            name="Deployed Net A: Operational",
            short_name="Net A Operational",
            agent_id="blue_agent_1",
            role_description="User Workstations & Initial Ingress",
            short_role="User Endpoints & Ingress",
            rect=r_zone1,
            color=(0, 229, 255),
        )
        self.zones[2] = EnterpriseZone(
            zone_id=2,
            name="Deployed Net B: Restricted",
            short_name="Net B Restricted",
            agent_id="blue_agent_2",
            role_description="Redundant Mission Servers & Secondary Crown Jewel",
            short_role="Crown Jewel Bravo Enclave",
            rect=r_zone2,
            color=(179, 136, 255),
        )
        self.zones[3] = EnterpriseZone(
            zone_id=3,
            name="Deployed Net B: Operational",
            short_name="Net B Operational",
            agent_id="blue_agent_3",
            role_description="Tactical Workstations & Local Services",
            short_role="Tactical Workstations",
            rect=r_zone3,
            color=(56, 189, 248),
        )
        self.zones[4] = EnterpriseZone(
            zone_id=4,
            name="Headquarters Network",
            short_name="Headquarters",
            agent_id="blue_agent_4",
            role_description="Admin, Corporate Office & Public Web Subnets",
            short_role="HQ Admin, Web & Office",
            rect=r_zone4,
            color=(255, 171, 0),
        )

        def rel_pos(z_rect: pygame.Rect, rx: float, ry: float) -> tuple[float, float]:
            return (z_rect.x + z_rect.width * rx, z_rect.y + z_rect.height * ry)

        # Scale node radii smoothly
        r_gw = max(11.0, 16.0 * scale)
        r_cj = max(12.0, 18.0 * scale)
        r_srv = max(10.0, 14.0 * scale)
        r_ws = max(9.0, 12.5 * scale)

        # -------------------------------------------------------------
        # Zone 0: Net A Restricted (Agent 0)
        # -------------------------------------------------------------
        p_gw0 = rel_pos(r_zone0, 0.50, 0.80)
        p_s0a = rel_pos(r_zone0, 0.28, 0.40)
        p_s0b = rel_pos(r_zone0, 0.72, 0.40)

        self._add_host("GW_A_Restr", "Net A Restricted Gateway", "gateway", 0, "blue_agent_0", "10.1.1.1", "10.1.1.0/24", p_gw0, radius=r_gw)
        self._add_host("CrownJewel_A", "Mission Server Alpha (Crown Jewel)", "crown_jewel", 0, "blue_agent_0", "10.1.1.10", "10.1.1.0/24", p_s0a, radius=r_cj)
        self._add_host("Server_A1", "Auxiliary Mission Server A1", "server", 0, "blue_agent_0", "10.1.1.11", "10.1.1.0/24", p_s0b, radius=r_srv)

        self._add_conduit("CrownJewel_A", "GW_A_Restr")
        self._add_conduit("Server_A1", "GW_A_Restr")
        self._add_conduit("CrownJewel_A", "Server_A1")

        # -------------------------------------------------------------
        # Zone 1: Net A Operational (Agent 1)
        # -------------------------------------------------------------
        p_gw1 = rel_pos(r_zone1, 0.50, 0.24)
        p_u1a = rel_pos(r_zone1, 0.22, 0.68)
        p_u1b = rel_pos(r_zone1, 0.50, 0.75)
        p_u1c = rel_pos(r_zone1, 0.78, 0.68)

        self._add_host("GW_A_Oper", "Net A Operational Gateway", "gateway", 1, "blue_agent_1", "10.1.2.1", "10.1.2.0/24", p_gw1, radius=r_gw)
        self._add_host("User_A0", "Workstation User A0 (Staging)", "workstation", 1, "blue_agent_1", "10.1.2.10", "10.1.2.0/24", p_u1a, radius=r_ws)
        self._add_host("User_A1", "Workstation User A1", "workstation", 1, "blue_agent_1", "10.1.2.11", "10.1.2.0/24", p_u1b, radius=r_ws)
        self._add_host("User_A2", "Workstation User A2", "workstation", 1, "blue_agent_1", "10.1.2.12", "10.1.2.0/24", p_u1c, radius=r_ws)

        self._add_conduit("User_A0", "GW_A_Oper")
        self._add_conduit("User_A1", "GW_A_Oper")
        self._add_conduit("User_A2", "GW_A_Oper")
        self._add_conduit("User_A0", "User_A1")
        self._add_conduit("User_A1", "User_A2")
        self._add_conduit("GW_A_Restr", "GW_A_Oper", conduit_type="backbone")

        # -------------------------------------------------------------
        # Zone 2: Net B Restricted (Agent 2)
        # -------------------------------------------------------------
        p_gw2 = rel_pos(r_zone2, 0.50, 0.80)
        p_s2a = rel_pos(r_zone2, 0.28, 0.40)
        p_s2b = rel_pos(r_zone2, 0.72, 0.40)

        self._add_host("GW_B_Restr", "Net B Restricted Gateway", "gateway", 2, "blue_agent_2", "10.2.1.1", "10.2.1.0/24", p_gw2, radius=r_gw)
        self._add_host("CrownJewel_B", "Mission Server Bravo (Crown Jewel)", "crown_jewel", 2, "blue_agent_2", "10.2.1.10", "10.2.1.0/24", p_s2a, radius=r_cj)
        self._add_host("Server_B1", "Auxiliary Mission Server B1", "server", 2, "blue_agent_2", "10.2.1.11", "10.2.1.0/24", p_s2b, radius=r_srv)

        self._add_conduit("CrownJewel_B", "GW_B_Restr")
        self._add_conduit("Server_B1", "GW_B_Restr")
        self._add_conduit("CrownJewel_B", "Server_B1")

        # -------------------------------------------------------------
        # Zone 3: Net B Operational (Agent 3)
        # -------------------------------------------------------------
        p_gw3 = rel_pos(r_zone3, 0.50, 0.24)
        p_u3a = rel_pos(r_zone3, 0.22, 0.68)
        p_u3b = rel_pos(r_zone3, 0.50, 0.75)
        p_u3c = rel_pos(r_zone3, 0.78, 0.68)

        self._add_host("GW_B_Oper", "Net B Operational Gateway", "gateway", 3, "blue_agent_3", "10.2.2.1", "10.2.2.0/24", p_gw3, radius=r_gw)
        self._add_host("User_B0", "Workstation User B0", "workstation", 3, "blue_agent_3", "10.2.2.10", "10.2.2.0/24", p_u3a, radius=r_ws)
        self._add_host("User_B1", "Workstation User B1", "workstation", 3, "blue_agent_3", "10.2.2.11", "10.2.2.0/24", p_u3b, radius=r_ws)
        self._add_host("User_B2", "Workstation User B2", "workstation", 3, "blue_agent_3", "10.2.2.12", "10.2.2.0/24", p_u3c, radius=r_ws)

        self._add_conduit("User_B0", "GW_B_Oper")
        self._add_conduit("User_B1", "GW_B_Oper")
        self._add_conduit("User_B2", "GW_B_Oper")
        self._add_conduit("User_B0", "User_B1")
        self._add_conduit("User_B1", "User_B2")
        self._add_conduit("GW_B_Restr", "GW_B_Oper", conduit_type="backbone")

        # -------------------------------------------------------------
        # Zone 4: Headquarters Network (Agent 4)
        # -------------------------------------------------------------
        p_gwhq = rel_pos(r_zone4, 0.50, 0.50)
        p_admin = rel_pos(r_zone4, 0.50, 0.18)
        p_web   = rel_pos(r_zone4, 0.28, 0.80)
        p_hq0   = rel_pos(r_zone4, 0.72, 0.80)

        self._add_host("GW_HQ", "HQ Core Gateway", "gateway", 4, "blue_agent_4", "10.3.0.1", "10.3.0.0/16", p_gwhq, radius=r_gw)
        self._add_host("HQ_Admin", "HQ Domain Controller", "server", 4, "blue_agent_4", "10.3.1.5", "10.3.1.0/24", p_admin, radius=r_srv)
        self._add_host("HQ_WebServer", "HQ Public Web Portal", "server", 4, "blue_agent_4", "10.3.2.10", "10.3.2.0/24", p_web, radius=r_srv)
        self._add_host("HQ_Office0", "HQ Office Workstation", "workstation", 4, "blue_agent_4", "10.3.3.15", "10.3.3.0/24", p_hq0, radius=r_ws)

        self._add_conduit("HQ_Admin", "GW_HQ")
        self._add_conduit("HQ_WebServer", "GW_HQ")
        self._add_conduit("HQ_Office0", "GW_HQ")
        self._add_conduit("HQ_WebServer", "HQ_Office0")

        # Enterprise WAN Backbone Conduits
        self._add_conduit("GW_A_Oper", "GW_HQ", conduit_type="backbone")
        self._add_conduit("GW_B_Oper", "GW_HQ", conduit_type="backbone")
        self._add_conduit("GW_A_Restr", "GW_B_Restr", conduit_type="backbone")

        # Synchronize with 1600x900 reference coordinates for precise hit detection
        try:
            from cyber_jepa_viz.ui.theme import HOST_POSITIONS, ZONE_RECTS
            for z_id, z_rect in ZONE_RECTS.items():
                if z_id in self.zones:
                    self.zones[z_id].rect = z_rect
            for h_id, (hx, hy) in HOST_POSITIONS.items():
                if h_id in self.hosts:
                    self.hosts[h_id].x = hx
                    self.hosts[h_id].y = hy
                    self.hosts[h_id].radius = 16.0
        except ImportError:
            pass

    def _add_host(
        self,
        id: str,
        name: str,
        host_type: str,
        zone_id: int,
        agent_id: str,
        ip: str,
        subnet: str,
        pos: tuple[float, float],
        radius: float = 14.0,
    ) -> None:
        node = HostNode(
            id=id,
            name=name,
            host_type=host_type,
            zone_id=zone_id,
            zone_name=self.zones[zone_id].name,
            agent_id=agent_id,
            ip=ip,
            subnet=subnet,
            x=pos[0],
            y=pos[1],
            radius=radius,
        )
        self.hosts[id] = node
        self.zones[zone_id].host_ids.append(id)

    def _add_conduit(self, u: str, v: str, conduit_type: str = "intra_zone") -> None:
        self.conduits.append(NetworkConduit(u=u, v=v, conduit_type=conduit_type))

    def update_animations(self, dt: float) -> None:
        """Advance ambient pulse animations across nodes."""
        for host in self.hosts.values():
            host.pulse_phase = (host.pulse_phase + dt * 2.5) % (math.pi * 2)
            if host.alert_flash > 0.0:
                host.alert_flash = max(0.0, host.alert_flash - dt * 2.0)

    def handle_mouse_motion(self, px: int, py: int) -> None:
        """Check for hovered node."""
        self.hovered_host_id = None
        for host in self.hosts.values():
            if host.contains_point(px, py):
                self.hovered_host_id = host.id
                break

    def handle_mouse_click(self, px: int, py: int) -> str | None:
        """Select a node on click."""
        for host in self.hosts.values():
            if host.contains_point(px, py):
                self.selected_host_id = host.id
                return host.id
        self.selected_host_id = None
        return None
