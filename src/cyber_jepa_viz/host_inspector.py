"""
Interactive Host Inspector Modal for Cyber-JEPA Visualization (M2).

Provides in-depth security inspection for clicked hosts, displaying
operational status, privilege levels, network identity, and audit event logs.
"""

from typing import Any
import pygame

from cyber_jepa_viz.config import (
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_HEADER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_CYAN_GLOW,
    COLOR_RED_ATTACK,
    COLOR_GREEN_USER,
    COLOR_AMBER_WARN,
    COLOR_PURPLE_CROWN,
)
from cyber_jepa_viz.host_state import HostStateManager, OperationalState, CompromiseLevel
from cyber_jepa_viz.topology import HostNode
from cyber_jepa_viz.ui_components import FontManager, Button, render_wrapped_text


class HostInspectorDrawer:
    """Renders a detailed security inspection card for a selected host."""

    def __init__(self, font_mgr: FontManager):
        self.font_mgr = font_mgr
        self.close_btn: Button | None = None

    def draw(
        self,
        surface: pygame.Surface,
        host: HostNode,
        state_mgr: HostStateManager,
        bounds: pygame.Rect,
        is_compact: bool = False,
        anomaly_engine: Any = None,
        defense_engine: Any = None,
    ) -> pygame.Rect:
        """Render the inspector overlay anchored inside the network map area."""
        st = state_mgr.get_state(host.id)

        # Dimension calculation
        w = min(420, bounds.width - 40)
        h = min(480, bounds.height - 40)
        x = bounds.right - w - 16
        y = bounds.y + 16

        inspector_rect = pygame.Rect(x, y, w, h)

        # Background with border and drop shadow
        pygame.draw.rect(surface, (12, 18, 30), inspector_rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_CYAN_GLOW, inspector_rect, width=1, border_radius=6)

        # Header Bar
        header_h = 32
        h_rect = pygame.Rect(x, y, w, header_h)
        pygame.draw.rect(surface, COLOR_PANEL_HEADER, h_rect, border_top_left_radius=6, border_top_right_radius=6)
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (x, y + header_h), (x + w, y + header_h), 1)

        font_title = self.font_mgr.get(12 if is_compact else 13, bold=True, mono=True)
        t_surf = font_title.render(f"INSPECTOR: {host.id}", True, COLOR_TEXT_PRIMARY)
        surface.blit(t_surf, (x + 10, y + 8))

        # Close button [X]
        btn_w, btn_h = 24, 20
        self.close_btn = Button(
            pygame.Rect(x + w - btn_w - 6, y + 6, btn_w, btn_h),
            "✕",
        )
        self.close_btn.draw(surface, self.font_mgr, font_size=10)

        # Body details
        curr_y = y + header_h + 10
        font_sz = 8 if is_compact else 9
        font_lbl = self.font_mgr.get(font_sz, bold=True, mono=True)
        font_val = self.font_mgr.get(font_sz, bold=False, mono=True)

        # Color mapping for operational state
        if st.operational_state == OperationalState.ROOT_COMPROMISED:
            state_color = COLOR_RED_ATTACK
        elif st.operational_state == OperationalState.USER_COMPROMISED:
            state_color = COLOR_AMBER_WARN
        elif st.operational_state == OperationalState.CONTAINED:
            state_color = (245, 158, 11)
        elif st.operational_state == OperationalState.REMEDIATED:
            state_color = (52, 211, 153)
        elif st.operational_state == OperationalState.SUSPICIOUS:
            state_color = (255, 200, 50)
        elif st.operational_state == OperationalState.UNDER_ATTACK:
            state_color = (255, 80, 80)
        else:
            state_color = COLOR_GREEN_USER

        details = [
            ("Host Name", host.name, COLOR_TEXT_PRIMARY),
            ("Role", host.host_type.upper(), COLOR_CYAN_GLOW),
            ("Zone", f"Zone {host.zone_id} ({host.zone_name})", COLOR_TEXT_PRIMARY),
            ("Blue Agent", host.agent_id, (41, 121, 255)),
            ("IP Address", host.ip, COLOR_TEXT_PRIMARY),
            ("Subnet CIDR", host.subnet, COLOR_TEXT_MUTED),
            ("Operational State", st.operational_state.value.upper(), state_color),
            ("Privilege Level", st.compromise_level.value.upper(), state_color),
            ("Attacker Session", "ACTIVE ON HOST" if st.attacker_present else "NONE (CLEAN)", COLOR_RED_ATTACK if st.attacker_present else COLOR_GREEN_USER),
            ("Containment", "CONTAINED (ISOLATED)" if st.is_contained else "NORMAL (UNCONTAINED)", (245, 158, 11) if st.is_contained else COLOR_TEXT_MUTED),
            ("Last Defense Action", f"{st.last_defense_action} ({st.last_defense_agent})" if st.last_defense_action else "None (Monitoring)", COLOR_CYAN_GLOW if st.last_defense_action else COLOR_TEXT_MUTED),
            ("Defense Outcome", st.last_defense_outcome or "N/A", (52, 211, 153) if "SUCCESS" in (st.last_defense_outcome or "") else COLOR_TEXT_MUTED),
        ]

        if defense_engine and host.agent_id in defense_engine.agent_states:
            a_def = defense_engine.agent_states[host.agent_id]
            cd = a_def.cooldowns.get(host.id, 0)
            step_word = "1 step" if cd == 1 else f"{cd} steps"
            details.append(("Cooldown Status", f"ACTIVE ({step_word} remaining)" if cd > 0 else "READY / EXPIRED", (245, 158, 11) if cd > 0 else (52, 211, 153)))

        if anomaly_engine and host.agent_id in anomaly_engine.agent_states:
            a_st = anomaly_engine.agent_states[host.agent_id]
            s_col = COLOR_RED_ATTACK if a_st.has_phase_alert else (COLOR_AMBER_WARN if a_st.score >= 0.28 else (52, 211, 153))
            details.append(("Phase S_t / tau", f"{a_st.score:.3f} (tau={anomaly_engine.alert_threshold:.2f})", s_col))
            details.append(("Agent Decision", a_st.status_label, s_col))

        row_gap = 14 if is_compact else 16
        for label, val, val_color in details:
            s_l = font_lbl.render(f"{label:19s}: ", True, COLOR_TEXT_SECONDARY)
            s_v = font_val.render(val, True, val_color)
            surface.blit(s_l, (x + 12, curr_y))
            surface.blit(s_v, (x + 12 + s_l.get_width(), curr_y))
            curr_y += row_gap

        # Audit history section
        curr_y += 4
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (x + 10, curr_y), (x + w - 10, curr_y), 1)
        curr_y += 6

        s_hist_title = font_lbl.render("CHRONOLOGICAL AUDIT TRAIL:", True, COLOR_CYAN_GLOW)
        surface.blit(s_hist_title, (x + 12, curr_y))
        curr_y += 14

        hist_box = pygame.Rect(x + 10, curr_y, w - 20, inspector_rect.bottom - curr_y - 8)
        pygame.draw.rect(surface, (8, 12, 20), hist_box, border_radius=4)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, hist_box, width=1, border_radius=4)

        if not st.history:
            font_dim = self.font_mgr.get(8 if is_compact else 9, bold=False, mono=True)
            s_empty = font_dim.render("No events recorded.", True, COLOR_TEXT_MUTED)
            surface.blit(s_empty, (hist_box.x + 8, hist_box.y + 8))
        else:
            hy = hist_box.y + 4
            font_hist = self.font_mgr.get(8 if is_compact else 9, bold=False, mono=True)
            for entry in st.history[-7:]:  # show recent 7 events
                if hy + font_hist.get_linesize() > hist_box.bottom - 4:
                    break
                col = (52, 211, 153) if "Restore" in entry or "SUCCESS" in entry else ((245, 158, 11) if "Contain" in entry else COLOR_TEXT_SECONDARY)
                s_entry = font_hist.render(entry, True, col)
                surface.blit(s_entry, (hist_box.x + 6, hy))
                hy += font_hist.get_linesize() + 1
                s_entry = font_hist.render(entry, True, COLOR_TEXT_PRIMARY if "escalated" in entry.lower() or "breach" in entry.lower() else COLOR_TEXT_MUTED)
                surface.blit(s_entry, (hist_box.x + 8, hy))
                hy += font_hist.get_linesize() + 2

        return inspector_rect
