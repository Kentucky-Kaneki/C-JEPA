"""
Cyber-JEPA Intelligence and Phase-Space World Model Inspector.
Renders the conceptual intelligence pipeline and live kinematic anomaly gauge:
    OBSERVE (H=4) -> ENCODE -> AGGREGATE -> ACTION EMBED -> PREDICT -> EVALUATE
Visualizes:
    - Current score S_t vs calibrated threshold tau = 0.35
    - Component breakdown: Cluster Distance (75%) + Velocity Anomaly (25%)
    - Behavioral status pill: NOMINAL (SLEEP) / MONITORING / ACT (ALERT)
    - Prominent scientific integrity disclaimer badge.
"""

import pygame

from cyber_jepa_viz.config import (
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_CYAN_GLOW,
    COLOR_CYAN_DIM,
    COLOR_BLUE_AGENT,
    COLOR_BLUE_ACCENT,
    COLOR_RED_ATTACK,
    COLOR_GREEN_USER,
    COLOR_AMBER_WARN,
    COLOR_PURPLE_CROWN,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    RESEARCH_PARAMS,
)
from cyber_jepa_viz.ui_components import (
    FontManager,
    draw_panel,
    draw_status_pill,
)
from cyber_jepa_viz.anomaly_engine import PhaseSpaceAnomalyEngine


class JEPAInspectorDrawer:
    """Renders the Cyber-JEPA Latent World Model & Kinematic Anomaly Inspector."""

    def __init__(self, font_mgr: FontManager):
        self.font_mgr = font_mgr

    def draw(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        engine: PhaseSpaceAnomalyEngine,
        is_compact: bool = False,
    ) -> None:
        """Render the complete intelligence panel."""
        draw_panel(
            surface,
            rect,
            title="JEPA WORLD MODEL",
            badge="PHASE-SPACE",
            badge_color=COLOR_CYAN_GLOW,
            font_manager=self.font_mgr,
            font_size=9 if is_compact else 10,
        )

        bx = rect.x + 10
        by = rect.y + 28
        font_sz = 8 if is_compact else 9
        font_mono = self.font_mgr.get(font_sz, bold=False, mono=True)
        font_bold = self.font_mgr.get(font_sz, bold=True, mono=True)
        font_title = self.font_mgr.get(font_sz, bold=True, mono=True)

        # 1. Pipeline Flow Banner (OBSERVE -> PREDICT -> EVALUATE -> DECIDE)
        pipe_h = 16 if is_compact else 18
        pipe_rect = pygame.Rect(bx, by, rect.width - 20, pipe_h)
        pygame.draw.rect(surface, (12, 18, 32), pipe_rect, border_radius=3)
        pygame.draw.rect(surface, (25, 40, 65), pipe_rect, width=1, border_radius=3)

        stages = [
            ("OBS", "H=4"),
            ("ENC", "f_θ"),
            ("AGG", "Attn"),
            ("ACT", "e_a"),
            ("PRED", "g_ϕ"),
            ("EVAL", "S_t"),
        ]
        col_w = pipe_rect.width / len(stages)
        for i, (stg, sub) in enumerate(stages):
            cx = bx + int(i * col_w)
            txt = f"{stg}:{sub}"
            if i < len(stages) - 1:
                txt += " →"
            col = COLOR_CYAN_GLOW if i == 5 else (COLOR_BLUE_ACCENT if i in (1, 4) else COLOR_TEXT_SECONDARY)
            s_p = font_mono.render(txt, True, col)
            surface.blit(s_p, (cx + 3, by + 2))

        by += pipe_h + 6

        # 2. Key Verified Model Parameters
        lines = [
            ("Context H / Dz", f"{RESEARCH_PARAMS['context_window_h']} frames | {RESEARCH_PARAMS['latent_dim_dz']}d S^63"),
            ("Kinematics (wv / v_clean)", f"wv={RESEARCH_PARAMS['velocity_weight_wv']:.2f} | v_clean={RESEARCH_PARAMS['clean_mean_vel']:.2f}"),
            ("Threshold (tau)", f"{RESEARCH_PARAMS['alert_threshold_tau']:.2f} (Calibrated Q95)"),
        ]

        row_gap = 13 if is_compact else 15
        for lbl, val in lines:
            s_l = font_mono.render(f"{lbl:22s}: ", True, COLOR_TEXT_SECONDARY)
            s_v = font_bold.render(val, True, COLOR_TEXT_PRIMARY)
            surface.blit(s_l, (bx, by))
            surface.blit(s_v, (bx + s_l.get_width(), by))
            by += row_gap

        by += 4

        # 3. Live Primary Anomaly Gauge
        score = engine.global_anomaly_score
        d_cluster = engine.global_d_cluster
        v_anom = engine.global_v_anomaly
        v_t = engine.global_v_t
        tau = RESEARCH_PARAMS["alert_threshold_tau"]

        # Gauge Title & Values
        s_gtitle = font_title.render(f"PHASE S_t: {score:.3f}  [tau={tau:.2f}]", True, COLOR_TEXT_PRIMARY)
        surface.blit(s_gtitle, (bx, by))

        # Status Pill on same line
        if engine.active_alert:
            p_text = "ACT: ALERT"
            p_type = "act"
        elif score >= (tau - 0.07):
            p_text = "WARN: DRIFT"
            p_type = "warn"
        else:
            p_text = "SLEEP: NOMINAL"
            p_type = "sleep"

        pill_w = 95 if is_compact else 105
        draw_status_pill(
            surface,
            rect.right - pill_w - 10,
            by - 2,
            p_text,
            pill_type=p_type,
            font_manager=self.font_mgr,
            font_size=8 if is_compact else 9,
        )

        by += 15

        # Combined Score Bar
        bar_w = rect.width - 20
        bar_h = 7 if is_compact else 8
        pygame.draw.rect(surface, (20, 30, 48), (bx, by, bar_w, bar_h), border_radius=3)

        max_scale = 0.80
        fill_pct = min(1.0, max(0.0, score / max_scale))
        fill_col = COLOR_RED_ATTACK if score >= tau else (COLOR_AMBER_WARN if score >= (tau - 0.07) else COLOR_CYAN_GLOW)
        pygame.draw.rect(surface, fill_col, (bx, by, int(bar_w * fill_pct), bar_h), border_radius=3)

        # Calibrated Threshold Marker Line (tau = 0.35)
        thresh_x = bx + int(bar_w * (tau / max_scale))
        pygame.draw.line(surface, COLOR_AMBER_WARN, (thresh_x, by - 2), (thresh_x, by + bar_h + 2), 2)

        by += bar_h + 5

        # 4. Mathematical Decomposition Breakdown (Cluster Distance 75% + Kinematic Velocity 25%)
        # Sub-bar 1: Cluster Distance
        s_c = font_mono.render(f"d_cluster ({1.0 - RESEARCH_PARAMS['velocity_weight_wv']:.2f}): {d_cluster:.3f}", True, COLOR_TEXT_MUTED)
        surface.blit(s_c, (bx, by))
        c_bar_w = int(bar_w * 0.46)
        c_fill = min(1.0, max(0.0, d_cluster / 1.0))
        c_by = by + 12
        pygame.draw.rect(surface, (20, 30, 48), (bx, c_by, c_bar_w, 4), border_radius=2)
        pygame.draw.rect(surface, COLOR_BLUE_ACCENT, (bx, c_by, int(c_bar_w * c_fill), 4), border_radius=2)

        # Sub-bar 2: Kinematic Velocity Anomaly
        vx = bx + int(bar_w * 0.52)
        s_v = font_mono.render(f"v_anom ({RESEARCH_PARAMS['velocity_weight_wv']:.2f}): {v_anom:.3f} (vt={v_t:.2f})", True, COLOR_TEXT_MUTED)
        surface.blit(s_v, (vx, by))
        v_bar_w = int(bar_w * 0.46)
        v_fill = min(1.0, max(0.0, v_anom / 1.0))
        pygame.draw.rect(surface, (20, 30, 48), (vx, c_by, v_bar_w, 4), border_radius=2)
        pygame.draw.rect(surface, COLOR_PURPLE_CROWN if v_anom > 0.4 else COLOR_CYAN_DIM, (vx, c_by, int(v_bar_w * v_fill), 4), border_radius=2)

        by = c_by + 10

        # 5. Scientific Disclaimer Badge (Guarantees zero confusion about model checkpoint)
        badge_rect = pygame.Rect(bx, rect.bottom - (20 if is_compact else 22), rect.width - 20, 16 if is_compact else 18)
        pygame.draw.rect(surface, (24, 18, 12), badge_rect, border_radius=3)
        pygame.draw.rect(surface, (120, 70, 20), badge_rect, width=1, border_radius=3)

        s_disc = font_mono.render("ILLUSTRATIVE PHASE-SPACE PROFILE • NOT TRAINED-MODEL INFERENCE", True, (255, 180, 80))
        surface.blit(s_disc, (badge_rect.x + (badge_rect.width - s_disc.get_width()) // 2, badge_rect.y + 2))
