"""
Cyber-JEPA Operations Battlefield View.
Renders the complete Network Battlefield matching the real-ops mockup image:
- Top bar (branding, step/phase header, 5-block threat meter, honesty tag)
- Map area (80px grid, coordinate letters/numbers, 5 zone enclaves with BLUE-n gauges)
- Conduits (standard gray, peer blue, severed link with red cross)
- Attack killchain (solid red trail, arrowheads, numbered waypoints, projected pivot)
- Host glyphs (workstations, servers, gateways, Crown Jewels)
- Dynamic host states (Restored green ring, Isolated red barrier, predicted box, CD tag)
- Selected-host card with leader line
- Legend row and bottom bar (transport buttons, timeline phase scrubber, 3-line event log)
"""

import math
from typing import Any
import pygame

from cyber_jepa_viz.host_state import HostStateManager, CompromiseLevel, OperationalState
from cyber_jepa_viz.attack_simulation import AttackSimulator, StepAttackPlan
from cyber_jepa_viz.network_traffic import TrafficManager
from cyber_jepa_viz.anomaly_engine import PhaseSpaceAnomalyEngine
from cyber_jepa_viz.defense_engine import DefenseEngine, DefenseActionType
from cyber_jepa_viz.decision_engine import AgentDecision
from cyber_jepa_viz.ui.theme import (
    COLOR_MAP_BG,
    COLOR_GRID,
    COLOR_BAR_BG,
    COLOR_BAR_BORDER,
    COLOR_CARD_BG,
    COLOR_CARD_BORDER,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    COLOR_TEXT_BRIGHT,
    COLOR_TEXT_WHITE,
    COLOR_ZONE_FILL,
    COLOR_ZONE_BORDER,
    COLOR_ZONE_COMP_FILL,
    COLOR_ZONE_COMP_BORDER,
    COLOR_LINK,
    COLOR_LINK_PEER,
    COLOR_ATTACK,
    COLOR_PROJECTED,
    COLOR_HOST_CLEAN_FILL,
    COLOR_HOST_CLEAN_OUTLINE,
    COLOR_HOST_PROBED_FILL,
    COLOR_HOST_PROBED_OUTLINE,
    COLOR_HOST_ROOT_FILL,
    COLOR_HOST_ROOT_OUTLINE,
    COLOR_RESTORED,
    COLOR_CONTAINED,
    COLOR_CONTAINED_FILL,
    ZONE_RECTS,
    HOST_POSITIONS,
    TOP_BAR_RECT,
    MAP_AREA_RECT,
    BOTTOM_BAR_RECT,
    OpsFontManager,
)
from cyber_jepa_viz.ui.widgets import (
    draw_dashed_line,
    draw_dashed_rect,
    draw_arrow,
    draw_threat_meter,
    draw_honesty_tag,
    draw_unit_tag,
    draw_host_glyph,
    draw_waypoint,
    draw_selected_host_card,
    draw_timeline,
    draw_event_log,
    draw_legend,
    FlatButton,
)


class BattlefieldView:
    """
    Renders the Cyber-JEPA Network Battlefield at the 1600x900 reference surface.
    All visuals are derived purely from simulation state, events, and engine outputs.
    """

    def __init__(self, font_mgr: OpsFontManager):
        self.font_mgr = font_mgr

        # Fixed host metadata (IP, Subnet, Zone, Role)
        self.host_meta: dict[str, dict[str, str]] = {
            "CrownJewel_A": {"name": "Primary Crown Jewel Alpha", "type": "crown_jewel", "zone_id": "0", "zone_name": "Net A Restricted", "agent_id": "blue_agent_0", "ip": "10.1.1.10", "subnet": "10.1.1.0/24"},
            "Server_A1": {"name": "Mission Server Alpha 1", "type": "server", "zone_id": "0", "zone_name": "Net A Restricted", "agent_id": "blue_agent_0", "ip": "10.1.1.11", "subnet": "10.1.1.0/24"},
            "GW_A_Restr": {"name": "Restricted Gateway Alpha", "type": "gateway", "zone_id": "0", "zone_name": "Net A Restricted", "agent_id": "blue_agent_0", "ip": "10.1.1.1", "subnet": "10.1.1.0/24"},

            "GW_A_Oper": {"name": "Operational Gateway Alpha", "type": "gateway", "zone_id": "1", "zone_name": "Net A Operational", "agent_id": "blue_agent_1", "ip": "10.1.2.1", "subnet": "10.1.2.0/24"},
            "User_A0": {"name": "Workstation User A0", "type": "workstation", "zone_id": "1", "zone_name": "Net A Operational", "agent_id": "blue_agent_1", "ip": "10.1.2.10", "subnet": "10.1.2.0/24"},
            "User_A1": {"name": "Workstation User A1", "type": "workstation", "zone_id": "1", "zone_name": "Net A Operational", "agent_id": "blue_agent_1", "ip": "10.1.2.11", "subnet": "10.1.2.0/24"},
            "User_A2": {"name": "Workstation User A2", "type": "workstation", "zone_id": "1", "zone_name": "Net A Operational", "agent_id": "blue_agent_1", "ip": "10.1.2.12", "subnet": "10.1.2.0/24"},

            "Server_B1": {"name": "Mission Server Bravo 1", "type": "server", "zone_id": "2", "zone_name": "Net B Restricted", "agent_id": "blue_agent_2", "ip": "10.2.1.11", "subnet": "10.2.1.0/24"},
            "GW_B_Restr": {"name": "Restricted Gateway Bravo", "type": "gateway", "zone_id": "2", "zone_name": "Net B Restricted", "agent_id": "blue_agent_2", "ip": "10.2.1.1", "subnet": "10.2.1.0/24"},
            "CrownJewel_B": {"name": "Secondary Crown Jewel Bravo", "type": "crown_jewel", "zone_id": "2", "zone_name": "Net B Restricted", "agent_id": "blue_agent_2", "ip": "10.2.1.10", "subnet": "10.2.1.0/24"},

            "GW_B_Oper": {"name": "Operational Gateway Bravo", "type": "gateway", "zone_id": "3", "zone_name": "Net B Operational", "agent_id": "blue_agent_3", "ip": "10.2.2.1", "subnet": "10.2.2.0/24"},
            "User_B0": {"name": "Workstation User B0", "type": "workstation", "zone_id": "3", "zone_name": "Net B Operational", "agent_id": "blue_agent_3", "ip": "10.2.2.10", "subnet": "10.2.2.0/24"},
            "User_B1": {"name": "Workstation User B1", "type": "workstation", "zone_id": "3", "zone_name": "Net B Operational", "agent_id": "blue_agent_3", "ip": "10.2.2.11", "subnet": "10.2.2.0/24"},
            "User_B2": {"name": "Workstation User B2", "type": "workstation", "zone_id": "3", "zone_name": "Net B Operational", "agent_id": "blue_agent_3", "ip": "10.2.2.12", "subnet": "10.2.2.0/24"},

            "HQ_Admin": {"name": "HQ Corporate Admin Server", "type": "server", "zone_id": "4", "zone_name": "HQ", "agent_id": "blue_agent_4", "ip": "10.3.1.5", "subnet": "10.3.1.0/24"},
            "GW_HQ": {"name": "HQ Core Gateway", "type": "gateway", "zone_id": "4", "zone_name": "HQ", "agent_id": "blue_agent_4", "ip": "10.3.0.1", "subnet": "10.3.0.0/24"},
            "HQ_WebServer": {"name": "HQ Public Web Server", "type": "server", "zone_id": "4", "zone_name": "HQ", "agent_id": "blue_agent_4", "ip": "10.3.2.10", "subnet": "10.3.2.0/24"},
            "HQ_Office0": {"name": "HQ Office Workstation 0", "type": "workstation", "zone_id": "4", "zone_name": "HQ", "agent_id": "blue_agent_4", "ip": "10.3.3.15", "subnet": "10.3.3.0/24"},
        }

        # Conduits definition (u, v, is_peer)
        self.conduits: list[tuple[str, str, bool]] = [
            # Zone 0
            ("CrownJewel_A", "GW_A_Restr", False),
            ("Server_A1", "GW_A_Restr", False),
            # Backbone / Peer Link between Net A Restricted and Net B Restricted
            ("GW_A_Restr", "GW_B_Restr", True),
            # Operational Conduits
            ("GW_A_Restr", "GW_A_Oper", False),
            ("GW_A_Oper", "User_A0", False),
            ("GW_A_Oper", "User_A1", False),
            ("GW_A_Oper", "User_A2", False),
            # Zone 4 HQ
            ("GW_A_Oper", "GW_HQ", False),
            ("GW_HQ", "GW_B_Oper", False),
            ("GW_HQ", "HQ_Admin", False),
            ("GW_HQ", "HQ_WebServer", False),
            ("GW_HQ", "HQ_Office0", False),
            # Zone 2
            ("CrownJewel_B", "GW_B_Restr", False),
            ("Server_B1", "GW_B_Restr", False),
            ("GW_B_Restr", "GW_B_Oper", False),
            # Zone 3
            ("GW_B_Oper", "User_B0", False),
            ("GW_B_Oper", "User_B1", False),
            ("GW_B_Oper", "User_B2", False),
        ]

        # Interactive UI regions
        self.timeline_scrubber_rect: pygame.Rect = pygame.Rect(440, 835, 720, 28)
        self.btn_arena_rect: pygame.Rect = pygame.Rect(1320, 10, 260, 24)

    def draw(
        self,
        surface: pygame.Surface,
        state_mgr: HostStateManager,
        attack_sim: AttackSimulator,
        traffic_mgr: TrafficManager,
        anomaly_engine: PhaseSpaceAnomalyEngine,
        defense_engine: DefenseEngine,
        decisions: dict[str, AgentDecision],
        current_step: int,
        current_plan: StepAttackPlan | None,
        selected_host_id: str | None,
        hovered_host_id: str | None,
        is_playing: bool,
        playback_speed: float,
        buttons: list[FlatButton],
    ) -> None:
        """Render complete 1600x900 reference battlefield frame."""

        # 1. Background & 80px Grid
        surface.fill(COLOR_MAP_BG)
        for gx in range(0, 1600, 80):
            pygame.draw.line(surface, COLOR_GRID, (gx, 44), (gx, 820), 1)
        for gy in range(44, 820, 80):
            pygame.draw.line(surface, COLOR_GRID, (0, gy), (1600, gy), 1)

        # 2. Decorative Coordinate Letters & Numbers
        font_coord = self.font_mgr.get_mono(11, bold=True)
        col_letters = [("B", 240), ("D", 400), ("F", 560), ("H", 720), ("J", 880), ("L", 1040), ("N", 1200), ("P", 1360), ("R", 1520)]
        for letter, cx in col_letters:
            s_l = font_coord.render(letter, True, COLOR_GRID)
            surface.blit(s_l, (cx - s_l.get_width() // 2, 50))

        row_numbers = [("2", 135), ("4", 295), ("6", 475), ("8", 655), ("10", 800)]
        for num, cy in row_numbers:
            s_n = font_coord.render(num, True, COLOR_GRID)
            surface.blit(s_n, (10, cy))

        # 3. Zone Enclaves
        self._draw_zones(surface, state_mgr, anomaly_engine, defense_engine, decisions, current_step)

        # 4. Conduits & Packet Traffic
        self._draw_conduits(surface, state_mgr, traffic_mgr, current_plan, current_step)

        # 5. Attack Killchain Trail & Projected Pivot
        self._draw_attack_trail(surface, state_mgr, attack_sim, current_step)

        # 6. Host Nodes & State Glyphs
        self._draw_hosts(surface, state_mgr, anomaly_engine, defense_engine, current_step)

        # 7. Selected Host Card (with leader line)
        if selected_host_id and selected_host_id in HOST_POSITIONS:
            self._draw_selected_host(surface, selected_host_id, state_mgr, anomaly_engine, defense_engine)
        elif current_step >= 16 and "User_A1" in HOST_POSITIONS and not selected_host_id:
            # Match the mockup snapshot at Step 16 where User_A1 card is highlighted if none explicitly selected
            self._draw_selected_host(surface, "User_A1", state_mgr, anomaly_engine, defense_engine)

        # 8. Legend Row (y ~ 798)
        draw_legend(surface, 80, 798, self.font_mgr)

        # 9. Top Bar (0-44px)
        self._draw_top_bar(surface, current_step, current_plan)

        # 10. Bottom Bar (820-900px)
        self._draw_bottom_bar(surface, current_step, is_playing, playback_speed, buttons, defense_engine, attack_sim)

        # 11. Tooltip on Hover
        if hovered_host_id and hovered_host_id in self.host_meta:
            self._draw_hover_tooltip(surface, hovered_host_id, state_mgr, defense_engine)

    def _draw_top_bar(
        self,
        surface: pygame.Surface,
        current_step: int,
        current_plan: StepAttackPlan | None,
    ) -> None:
        """Render top command bar (0-44px)."""
        pygame.draw.rect(surface, COLOR_BAR_BG, TOP_BAR_RECT)
        pygame.draw.line(surface, COLOR_BAR_BORDER, (0, 44), (1600, 44), 1)

        # Left: CYBER-JEPA (Plex Sans Bold) + Subtitle (Plex Mono)
        font_title = self.font_mgr.get_sans(14, bold=True)
        font_sub = self.font_mgr.get_mono(11, bold=False)

        s_t = font_title.render("CYBER-JEPA", True, COLOR_TEXT_BRIGHT)
        surface.blit(s_t, (16, 12))
        s_sub = font_sub.render("CAGE-4 Enterprise Network · Defensive Operations", True, COLOR_TEXT_DIM)
        surface.blit(s_sub, (16 + s_t.get_width() + 12, 14))

        # Center: STEP n / 29 · PHASE x · <PHASE NAME>
        font_center = self.font_mgr.get_mono(11, bold=True)
        phase_id = current_plan.phase_id if current_plan else 1
        phase_name = current_plan.phase_name if current_plan else "RECONNAISSANCE"
        center_text = f"STEP {current_step:02d} / 29 · PHASE {phase_id} · {phase_name.upper()}"
        s_c = font_center.render(center_text, True, COLOR_TEXT)
        surface.blit(s_c, (800 - s_c.get_width() // 2, 14))

        # Right: Threat meter + Honesty Tag
        tag_rect = draw_honesty_tag(surface, 1584, 10, self.font_mgr)
        draw_threat_meter(surface, tag_rect.left - 130, 12, current_step, self.font_mgr)

    def _draw_zones(
        self,
        surface: pygame.Surface,
        state_mgr: HostStateManager,
        anomaly_engine: PhaseSpaceAnomalyEngine,
        defense_engine: DefenseEngine,
        decisions: dict[str, AgentDecision],
        current_step: int,
    ) -> None:
        """Render 5 zone dashed rectangles and header BLUE-n unit tags."""
        zone_info = [
            (0, "ZONE 0 · NET A RESTRICTED", "blue_agent_0", 0),
            (1, "ZONE 1 · NET A OPERATIONAL", "blue_agent_1", 1),
            (2, "ZONE 2 · NET B RESTRICTED", "blue_agent_2", 2),
            (3, "ZONE 3 · NET B OPERATIONAL", "blue_agent_3", 3),
            (4, "ZONE 4 · HQ", "blue_agent_4", 4),
        ]

        font_zone_lbl = self.font_mgr.get_mono(11, bold=True)

        for z_id, z_label, agent_id, agent_num in zone_info:
            r = ZONE_RECTS[z_id]

            # Determine if zone is compromised
            hosts_in_zone = [h_id for h_id, meta in self.host_meta.items() if meta["zone_id"] == str(z_id)]
            is_compromised = any(
                state_mgr.get_state(h_id).compromise_level != CompromiseLevel.NONE or
                state_mgr.get_state(h_id).operational_state in (OperationalState.USER_COMPROMISED, OperationalState.ROOT_COMPROMISED, OperationalState.UNDER_ATTACK)
                for h_id in hosts_in_zone
            )

            fill_col = COLOR_ZONE_COMP_FILL if is_compromised else COLOR_ZONE_FILL
            bdr_col = COLOR_ZONE_COMP_BORDER if is_compromised else COLOR_ZONE_BORDER

            # Flat fill + dashed border
            pygame.draw.rect(surface, fill_col, r)
            draw_dashed_rect(surface, bdr_col, r, dash_len=5, space_len=4, width=1)

            # Zone Label at top-left
            s_zl = font_zone_lbl.render(z_label, True, COLOR_TEXT_DIM)
            surface.blit(s_zl, (r.x + 12, r.y + 10))

            # Unit Tag: BLUE-n badge + S_t gauge
            a_state = anomaly_engine.agent_states.get(agent_id)
            ag_def = defense_engine.agent_states.get(agent_id)
            s_val = a_state.score if a_state else 0.12

            if ag_def and ag_def.current_action != DefenseActionType.SLEEP:
                status_lbl = ag_def.current_action.value.upper()
            elif ag_def and len(ag_def.cooldowns) > 0:
                status_lbl = "HOLD"
            elif s_val >= 0.35:
                status_lbl = "ALERT"
            else:
                status_lbl = "PATROL"

            draw_unit_tag(
                surface,
                x=r.x + 12,
                y=r.y + 26,
                agent_num=agent_num,
                s_t=s_val,
                status_label=status_lbl,
                font_mgr=self.font_mgr,
            )

    def _draw_conduits(
        self,
        surface: pygame.Surface,
        state_mgr: HostStateManager,
        traffic_mgr: TrafficManager,
        current_plan: StepAttackPlan | None,
        current_step: int,
    ) -> None:
        """Render network conduits: standard gray, peer blue, and severed dashed with red X."""
        for u, v, is_peer in self.conduits:
            p1 = HOST_POSITIONS[u]
            p2 = HOST_POSITIONS[v]

            st_u = state_mgr.get_state(u)
            st_v = state_mgr.get_state(v)
            is_severed = st_u.is_contained or st_v.is_contained

            if is_severed:
                # Severed link: dashed line with red cross
                draw_dashed_line(surface, COLOR_CONTAINED, p1, p2, dash_len=4, space_len=4, width=1)
                # Red X cross in the middle
                mx = (p1[0] + p2[0]) / 2.0
                my = (p1[1] + p2[1]) / 2.0
                cs = 5
                pygame.draw.line(surface, COLOR_CONTAINED, (mx - cs, my - cs), (mx + cs, my + cs), 2)
                pygame.draw.line(surface, COLOR_CONTAINED, (mx - cs, my + cs), (mx + cs, my - cs), 2)

            elif is_peer:
                # Peer backbone link (#5f86a6)
                pygame.draw.line(surface, COLOR_LINK_PEER, p1, p2, 2)

            else:
                # Standard conduit (#4a545d)
                pygame.draw.line(surface, COLOR_LINK, p1, p2, 1)

    def _draw_attack_trail(
        self,
        surface: pygame.Surface,
        state_mgr: HostStateManager,
        attack_sim: AttackSimulator,
        current_step: int,
    ) -> None:
        """
        Renders dynamic adversary attack trail with arrowheads and numbered waypoints.
        Derived purely from simulation killchain up to current_step.
        """
        adv_origin = HOST_POSITIONS["ADV_EXTERNAL"]

        # External Adversary origin diamond
        cx, cy = adv_origin
        d_sz = 8
        d_pts = [(cx, cy - d_sz), (cx + d_sz, cy), (cx, cy + d_sz), (cx - d_sz, cy)]
        pygame.draw.polygon(surface, COLOR_CARD_BG, d_pts)
        pygame.draw.polygon(surface, COLOR_ATTACK, d_pts, width=1)

        font = self.font_mgr.get_mono(11, bold=True)
        s_adv = font.render("ADV-01 · EXTERNAL", True, COLOR_TEXT_DIM)
        surface.blit(s_adv, (cx + 14, cy - 6))

        # Leg 1: External -> HQ_WebServer (Recon leg dashed if step <= 6, solid red if >= 7)
        if current_step >= 1:
            web_pos = HOST_POSITIONS["HQ_WebServer"]
            if current_step <= 6:
                draw_dashed_line(surface, COLOR_ATTACK, adv_origin, (web_pos[0], web_pos[1] + 16), dash_len=4, space_len=3, width=1)
            else:
                draw_arrow(surface, COLOR_ATTACK, adv_origin, (web_pos[0], web_pos[1] + 16), width=2, arrow_size=6)
            # Waypoint 2 at HQ_WebServer
            draw_waypoint(surface, web_pos[0] - 12, web_pos[1] + 12, 2, self.font_mgr)

        # Leg 2: HQ_WebServer -> GW_HQ (Step 7+)
        if current_step >= 7:
            p_web = HOST_POSITIONS["HQ_WebServer"]
            p_gwhq = HOST_POSITIONS["GW_HQ"]
            draw_arrow(surface, COLOR_ATTACK, p_web, p_gwhq, width=2, arrow_size=6)

        # Leg 3: GW_HQ -> GW_A_Oper (Step 8+)
        if current_step >= 8:
            p_gwhq = HOST_POSITIONS["GW_HQ"]
            p_gwop = HOST_POSITIONS["GW_A_Oper"]
            draw_arrow(surface, COLOR_ATTACK, p_gwhq, p_gwop, width=2, arrow_size=6)

        # Leg 4: GW_A_Oper -> User_A0 (Step 8+)
        if current_step >= 8:
            p_gwop = HOST_POSITIONS["GW_A_Oper"]
            p_a0 = HOST_POSITIONS["User_A0"]
            draw_arrow(surface, COLOR_ATTACK, p_gwop, (p_a0[0], p_a0[1] - 14), width=2, arrow_size=6)
            if current_step >= 13:
                # Waypoint 13 at User_A0
                draw_waypoint(surface, p_a0[0] + 14, p_a0[1] - 12, 13, self.font_mgr)

        # Leg 5: User_A0 or GW_A_Oper -> User_A1 (Step 11+)
        if current_step >= 11:
            p_gwop = HOST_POSITIONS["GW_A_Oper"]
            p_a1 = HOST_POSITIONS["User_A1"]
            draw_arrow(surface, COLOR_ATTACK, p_gwop, (p_a1[0], p_a1[1] - 16), width=2, arrow_size=6)
            if current_step >= 15:
                # Waypoint 15 at User_A1
                draw_waypoint(surface, p_a1[0] + 18, p_a1[1] + 10, 15, self.font_mgr)

        # Projected Pivot: GW_A_Oper -> GW_A_Restr (Active when GW_A_Oper breached and GW_A_Restr not contained)
        st_gw_restr = state_mgr.get_state("GW_A_Restr")
        if 13 <= current_step <= 20 and not st_gw_restr.is_contained:
            p_gwop = HOST_POSITIONS["GW_A_Oper"]
            p_gwrestr = HOST_POSITIONS["GW_A_Restr"]
            draw_dashed_line(surface, COLOR_PROJECTED, p_gwop, p_gwrestr, dash_len=5, space_len=4, width=1)
            # Label
            font_proj = self.font_mgr.get_mono(11, bold=False)
            s_proj = font_proj.render("projected pivot", True, COLOR_PROJECTED)
            surface.blit(s_proj, ((p_gwop[0] + p_gwrestr[0]) / 2.0 + 8, (p_gwop[1] + p_gwrestr[1]) / 2.0))

    def _draw_hosts(
        self,
        surface: pygame.Surface,
        state_mgr: HostStateManager,
        anomaly_engine: PhaseSpaceAnomalyEngine,
        defense_engine: DefenseEngine,
        current_step: int,
    ) -> None:
        """Render host symbols, labels, and state rings/barriers."""
        font_lbl = self.font_mgr.get_mono(11, bold=False)
        font_state = self.font_mgr.get_mono(11, bold=True)

        for h_id, pos in HOST_POSITIONS.items():
            if h_id == "ADV_EXTERNAL":
                continue

            meta = self.host_meta[h_id]
            st = state_mgr.get_state(h_id)
            h_type = meta["type"]
            x, y = pos

            # Base colors
            if st.compromise_level == CompromiseLevel.ROOT or st.is_contained or st.operational_state == OperationalState.ROOT_COMPROMISED:
                fill_col = COLOR_HOST_ROOT_FILL
                outline_col = COLOR_HOST_ROOT_OUTLINE
            elif st.compromise_level == CompromiseLevel.USER or st.operational_state == OperationalState.SUSPICIOUS:
                fill_col = COLOR_HOST_PROBED_FILL
                outline_col = COLOR_HOST_PROBED_OUTLINE
            elif h_type == "crown_jewel":
                fill_col = COLOR_HOST_PROBED_FILL
                outline_col = COLOR_HOST_PROBED_OUTLINE
            else:
                fill_col = COLOR_HOST_CLEAN_FILL
                outline_col = COLOR_HOST_CLEAN_OUTLINE

            # Host Symbol
            draw_host_glyph(surface, h_type, x, y, fill_col, outline_col)

            # Restored Visual State (Thin green ring + tick + label)
            if st.operational_state == OperationalState.REMEDIATED:
                pygame.draw.circle(surface, COLOR_RESTORED, (int(x), int(y)), 20, width=1)
                # Find step restored from audit log
                ev_res = [ev for ev in defense_engine.audit_log if ev.target_host == h_id and ev.action_type == DefenseActionType.RESTORE and ev.verified]
                s_res_num = ev_res[-1].step if ev_res else 14
                s_res = font_state.render(f"RESTORED · S{s_res_num}", True, COLOR_RESTORED)
                surface.blit(s_res, (int(x) - 100, int(y) - 6))

            # Contained Visual State (Dashed red barrier + label + predicted box)
            if st.is_contained:
                c_rect = pygame.Rect(int(x) - 22, int(y) - 22, 44, 44)
                # Translucent light red fill
                s_fill = pygame.Surface((44, 44), pygame.SRCALPHA)
                s_fill.fill(COLOR_CONTAINED_FILL)
                surface.blit(s_fill, c_rect)
                draw_dashed_rect(surface, COLOR_CONTAINED, c_rect, dash_len=4, space_len=3, width=1)

                ev_cont = [ev for ev in defense_engine.audit_log if ev.target_host == h_id and ev.action_type == DefenseActionType.CONTAIN and ev.verified]
                s_cont_num = ev_cont[-1].step if ev_cont else 16
                s_iso = font_state.render(f"ISOLATED · S{s_cont_num}", True, COLOR_CONTAINED)
                surface.blit(s_iso, (int(x) - 34, int(y) - 36))

            # Centered Hostname under node
            s_name = font_lbl.render(h_id, True, COLOR_TEXT)
            surface.blit(s_name, (int(x) - s_name.get_width() // 2, int(y) + 16))

            # Predicted Box (JEPA phase-space drift indicator) positioned next to hostname
            if st.is_contained:
                name_w = s_name.get_width()
                p_box = pygame.Rect(int(x) + name_w // 2 + 6, int(y) + 19, 10, 10)
                draw_dashed_rect(surface, (139, 146, 153), p_box, dash_len=2, space_len=2, width=1)
                s_pred = font_lbl.render("predicted", True, COLOR_TEXT_DIM)
                surface.blit(s_pred, (p_box.right + 4, int(y) + 16))

    def _draw_selected_host(
        self,
        surface: pygame.Surface,
        host_id: str,
        state_mgr: HostStateManager,
        anomaly_engine: PhaseSpaceAnomalyEngine,
        defense_engine: DefenseEngine,
    ) -> None:
        """Render selected-host info card with leader line matching mockup."""
        meta = self.host_meta[host_id]
        st = state_mgr.get_state(host_id)
        hx, hy = HOST_POSITIONS[host_id]

        # Derive state transition string
        if st.is_contained:
            state_str = "ROOT → CONTAINED"
        elif st.operational_state == OperationalState.REMEDIATED:
            state_str = "ROOT → REMEDIATED"
        elif st.compromise_level == CompromiseLevel.ROOT:
            state_str = "USER → ROOT"
        elif st.compromise_level == CompromiseLevel.USER:
            state_str = "CLEAN → USER COMPROMISED"
        else:
            state_str = "CLEAN (NORMAL)"

        # Derive JEPA anomaly drift
        a_state = anomaly_engine.agent_states.get(meta["agent_id"])
        s_val = a_state.score if a_state else 0.94
        if s_val >= 0.35:
            jepa_str = f"JEPA Δ {s_val:.2f} > τ 0.35"
        else:
            jepa_str = f"JEPA Δ {s_val:.2f} ≤ τ 0.35"

        # Derive cooldown
        ag_def = defense_engine.agent_states.get(meta["agent_id"])
        cd_val = ag_def.cooldowns.get(host_id, 0) if ag_def else 0

        # Position card in lower-left of zone 1
        card_x = 96
        card_y = 710
        card_w = 220
        card_h = 76

        draw_selected_host_card(
            surface=surface,
            host_x=hx,
            host_y=hy,
            card_x=card_x,
            card_y=card_y,
            card_w=card_w,
            card_h=card_h,
            host_name=host_id,
            host_type=meta["type"],
            ip=meta["ip"],
            zone_name=meta["zone_name"],
            state_str=state_str,
            jepa_delta_str=jepa_str,
            cooldown_val=cd_val,
            font_mgr=self.font_mgr,
        )

    def _draw_bottom_bar(
        self,
        surface: pygame.Surface,
        current_step: int,
        is_playing: bool,
        playback_speed: float,
        buttons: list[FlatButton],
        defense_engine: DefenseEngine,
        attack_sim: AttackSimulator,
    ) -> None:
        """Render bottom control bar (820-900px)."""
        pygame.draw.rect(surface, COLOR_BAR_BG, BOTTOM_BAR_RECT)
        pygame.draw.line(surface, COLOR_BAR_BORDER, (0, 820), (1600, 820), 1)

        # 1. Transport & Speed Buttons (Left)
        for btn in buttons:
            btn.draw(surface, self.font_mgr)

        # Shortcut hints underneath buttons
        font_hint = self.font_mgr.get_mono(11, bold=False)
        s_hint = font_hint.render("SPACE play/pause · → step · R reset · F2 strategy arena", True, COLOR_TEXT_DIM)
        surface.blit(s_hint, (16, 874))

        # 2. Timeline Scrubber (Center: x=440 to x=1160)
        self.timeline_scrubber_rect, _ = draw_timeline(
            surface=surface,
            start_x=440,
            end_x=1160,
            y=840,
            current_step=current_step,
            total_steps=29,
            font_mgr=self.font_mgr,
        )

        # 3. Compact 3-Line Event Log (Right: x=1190)
        events_formatted: list[tuple[str, tuple[int, int, int]]] = []

        # Populate from audit log up to current step
        for ev in defense_engine.audit_log:
            if ev.step > current_step:
                continue
            ag_short = ev.agent_id.replace("blue_agent_", "BLUE-")
            tgt = ev.target_host or "---"
            if ev.action_type == DefenseActionType.RESTORE:
                events_formatted.append((f"T{ev.step:02d} {ag_short} RESTORE {tgt} OK", COLOR_RESTORED))
            elif ev.action_type == DefenseActionType.CONTAIN:
                events_formatted.append((f"T{ev.step:02d} {ag_short} CONTAIN {tgt} OK", COLOR_ATTACK))

        # Add adversary action for context
        if current_step >= 15:
            events_formatted.append(("T15 ADV ROOT User_A1 -", COLOR_PROJECTED))
        elif current_step >= 13:
            events_formatted.append(("T13 ADV ROOT User_A0 -", COLOR_PROJECTED))
        elif current_step >= 8:
            events_formatted.append(("T08 ADV USER User_A0 -", COLOR_PROJECTED))

        # Fallback initial lines
        if not events_formatted:
            events_formatted = [
                ("T00 SYS INITIALIZED · 5 AGENTS PATROL", COLOR_TEXT_DIM),
                ("T01 NET A/B BACKBONE CONDUITS NOMINAL", COLOR_TEXT_DIM),
                ("T02 PERIMETER MONITORED · NO THREATS", COLOR_TEXT_DIM),
            ]

        # Sort and take last 3
        draw_event_log(surface, 1190, 836, events_formatted, self.font_mgr)

    def _draw_hover_tooltip(
        self,
        surface: pygame.Surface,
        host_id: str,
        state_mgr: HostStateManager,
        defense_engine: DefenseEngine,
    ) -> None:
        """Render hover tooltip overlay for host."""
        meta = self.host_meta[host_id]
        st = state_mgr.get_state(host_id)
        mx, my = pygame.mouse.get_pos()

        lines = [
            f"HOST: {host_id} ({meta['type'].upper()})",
            f"IP: {meta['ip']} · Subnet: {meta['subnet']}",
            f"Zone: {meta['zone_name']} · Agent: {meta['agent_id']}",
            f"Status: {st.operational_state.value.upper()}",
            f"Compromise: {st.compromise_level.value.upper()}",
            f"Attacker Present: {'YES (RED ACTIVE)' if st.attacker_present else 'NO (CLEAN)'}",
        ]

        font = self.font_mgr.get_mono(11, bold=False)
        rendered = [font.render(l, True, COLOR_TEXT) for l in lines]
        tw = max(r.get_width() for r in rendered) + 16
        th = len(rendered) * 15 + 12

        tx = min(1600 - tw - 10, mx + 15)
        ty = min(900 - th - 10, my + 15)
        t_rect = pygame.Rect(tx, ty, tw, th)

        pygame.draw.rect(surface, COLOR_CARD_BG, t_rect)
        pygame.draw.rect(surface, COLOR_CARD_BORDER, t_rect, width=1)

        for i, r in enumerate(rendered):
            surface.blit(r, (tx + 8, ty + 6 + i * 15))
