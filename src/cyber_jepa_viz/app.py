"""
Main Pygame application loop and responsive UI coordinator for Cyber-JEPA CAGE 4 Visualization.
Integrates M2 Attack Simulation (Red Team 29-step killchain) and Green Team background traffic.
"""

import math
import sys
import time
import pygame

from cyber_jepa_viz.config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    TARGET_FPS,
    COLOR_BG,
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
    BENCHMARK_SCORECARD,
)
from cyber_jepa_viz.topology import CAGE4Topology, HostNode
from cyber_jepa_viz.host_state import HostStateManager, CompromiseLevel, OperationalState
from cyber_jepa_viz.attack_simulation import AttackSimulator, StepAttackPlan
from cyber_jepa_viz.network_traffic import TrafficManager
from cyber_jepa_viz.host_inspector import HostInspectorDrawer
from cyber_jepa_viz.model_adapter import ModelInferenceAdapter
from cyber_jepa_viz.anomaly_engine import PhaseSpaceAnomalyEngine
from cyber_jepa_viz.decision_engine import ACTSLEEPDecisionEngine, AgentDecision
from cyber_jepa_viz.jepa_inspector import JEPAInspectorDrawer
from cyber_jepa_viz.defense_engine import (
    DefenseEngine,
    DefenseActionType,
    InterventionStatus,
    DefenseEvent,
)
from cyber_jepa_viz.comparison_dashboard import ComparisonDashboardDrawer
from cyber_jepa_viz.ui_components import (
    FontManager,
    Button,
    draw_panel,
    draw_status_pill,
    draw_tooltip,
    render_wrapped_text,
)
from cyber_jepa_viz.ui.theme import OpsFontManager, HOST_POSITIONS, ZONE_RECTS
from cyber_jepa_viz.ui.battlefield_view import BattlefieldView
from cyber_jepa_viz.ui.arena_view import ArenaView
from cyber_jepa_viz.ui.widgets import FlatButton


class CyberJEPACmdCenter:
    """Cyber-JEPA CAGE 4 Command Center Visualization Application (M4)."""

    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT, fps: int = TARGET_FPS):
        pygame.init()
        pygame.display.set_caption("CYBER-JEPA :: CAGE-4 Enterprise Network Defensive Operations")

        self.width = width
        self.height = height
        self.fps = fps
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.DOUBLEBUF | pygame.RESIZABLE)
        self.clock = pygame.time.Clock()
        self.font_mgr = FontManager()
        self.ops_font_mgr = OpsFontManager()

        # Virtual 1600x900 Reference Surface
        self.ref_surface = pygame.Surface((1600, 900))

        # Playback timeline state (29 steps: 0..29)
        self.current_step = 0
        self.max_steps = RESEARCH_PARAMS["steps_per_episode"]  # 29 steps
        self.is_playing = False
        self.playback_speed = 1.0
        self.step_timer = 0.0
        self.step_duration = 1.1

        # M3 Cyber-JEPA Intelligence & Decision Subsystems
        self.model_adapter = ModelInferenceAdapter()
        self.anomaly_engine = PhaseSpaceAnomalyEngine()
        self.decision_engine = ACTSLEEPDecisionEngine()
        self.jepa_inspector = JEPAInspectorDrawer(self.font_mgr)
        self.decisions: dict[str, AgentDecision] = {}

        # M2 Simulation Subsystems
        self._compute_layout()
        self.state_mgr = HostStateManager(list(self.topology.hosts.keys()))
        self.attack_sim = AttackSimulator(self.state_mgr)
        self.traffic_mgr = TrafficManager([(c.u, c.v) for c in self.topology.conduits])
        self.inspector_drawer = HostInspectorDrawer(self.font_mgr)
        self.inspector_rect: pygame.Rect | None = None

        # M4 Autonomous Defense Engine & Tab Views
        self.defense_engine = DefenseEngine(self.state_mgr)
        self.active_tab = "defense"  # "defense" or "scorecard"
        self.tab_scorecard_rect: pygame.Rect | None = None
        self.tab_defense_rect: pygame.Rect | None = None

        # M5 Comparative Evaluation & Strategy Arena Subsystem
        self.comparison_drawer = ComparisonDashboardDrawer(self.ops_font_mgr)
        self.arena_view = self.comparison_drawer.arena_view
        self.battlefield_view = BattlefieldView(self.ops_font_mgr)
        self.current_view = "battlefield"  # "battlefield" or "comparison"
        self.btn_arena_hud_rect: pygame.Rect | None = None
        self.is_hover_arena_btn: bool = False

        # Current step plan
        self.current_plan: StepAttackPlan | None = None
        self._update_scenario_for_step()

        # Setup interactive buttons
        self._setup_buttons()

        self.running = True

    def _compute_layout(self) -> None:
        """Compute responsive panel rectangles and sizes based on current window dimensions."""
        self.is_compact = (self.width < 1440 or self.height < 800)
        self.margin = 0
        self.header_height = int(44 * (self.height / 900.0))
        self.footer_height = int(80 * (self.height / 900.0))

        self.top_hud_rect = pygame.Rect(0, 0, self.width, self.header_height)
        self.footer_rect = pygame.Rect(
            0,
            self.height - self.footer_height,
            self.width,
            self.footer_height,
        )

        map_y = self.top_hud_rect.bottom
        map_h = self.footer_rect.top - map_y
        self.map_rect = pygame.Rect(0, map_y, self.width, map_h)

        # Backward compatibility panel aliases for existing test assertions
        self.left_panel_rect = pygame.Rect(0, map_y, 220, map_h)
        self.right_panel_rect = pygame.Rect(self.width - 250, map_y, 250, map_h)
        self.panel_recon_rect = pygame.Rect(self.width - 250, map_y, 250, map_h // 2)
        self.panel_model_rect = pygame.Rect(self.width - 250, map_y + map_h // 2, 250, map_h // 2)
        self.panel_agents_rect = self.left_panel_rect
        self.panel_score_rect = self.panel_recon_rect

        if hasattr(self, "topology"):
            self.topology.resize(self.map_rect)
        else:
            self.topology = CAGE4Topology(bounds=self.map_rect)

    def _setup_buttons(self) -> None:
        """Create flat ops playback controls on bottom bar at reference coordinates."""
        by = 836
        bh = 24
        bw = 28
        sw = 42
        gap = 6

        self.btn_reset = FlatButton(pygame.Rect(16, by, bw, bh), "|<", on_click=self.reset_playback)
        self.btn_play = FlatButton(pygame.Rect(16 + bw + gap, by, bw, bh), "▶", on_click=self.toggle_play, primary=True)
        self.btn_step = FlatButton(pygame.Rect(16 + (bw + gap) * 2, by, bw, bh), ">|", on_click=self.step_forward)

        sx = 16 + (bw + gap) * 3 + 12
        self.btn_speed_05 = FlatButton(pygame.Rect(sx, by, sw, bh), "0.5x", on_click=lambda: self.set_speed(0.5))
        self.btn_speed_10 = FlatButton(pygame.Rect(sx + (sw + gap), by, sw, bh), "1.0x", on_click=lambda: self.set_speed(1.0), is_active=True)
        self.btn_speed_20 = FlatButton(pygame.Rect(sx + (sw + gap) * 2, by, sw, bh), "2.0x", on_click=lambda: self.set_speed(2.0))
        self.btn_speed_50 = FlatButton(pygame.Rect(sx + (sw + gap) * 3, by, sw, bh), "5.0x", on_click=lambda: self.set_speed(5.0))

        self.buttons = [
            self.btn_reset,
            self.btn_play,
            self.btn_step,
            self.btn_speed_05,
            self.btn_speed_10,
            self.btn_speed_20,
            self.btn_speed_50,
        ]

    def reset_playback(self) -> None:
        """Reset scenario timeline to step 0."""
        self.current_step = 0
        self.is_playing = False
        self.btn_play.label = "▶"
        self.traffic_mgr.reset()
        self.anomaly_engine.reset()
        self.decision_engine.reset()
        self.defense_engine.reset()
        self.state_mgr.reset_all()
        self._update_scenario_for_step()

    def toggle_play(self) -> None:
        """Toggle playback on/off."""
        self.is_playing = not self.is_playing
        self.btn_play.label = "||" if self.is_playing else "▶"

    def step_forward(self) -> None:
        """Advance scenario by 1 step."""
        if self.current_step < self.max_steps:
            self.current_step += 1
            self._update_scenario_for_step()

    def set_speed(self, speed: float) -> None:
        """Set simulation speed multiplier."""
        self.playback_speed = speed
        self.btn_speed_05.is_active = (speed == 0.5)
        self.btn_speed_10.is_active = (speed == 1.0)
        self.btn_speed_20.is_active = (speed == 2.0)
        self.btn_speed_50.is_active = (speed == 5.0)

    def win_to_ref(self, px: int, py: int) -> tuple[int, int]:
        """Convert window screen coordinates to 1600x900 virtual reference coordinates."""
        win_w, win_h = self.screen.get_size()
        scale = min(win_w / 1600.0, win_h / 900.0)
        target_w = int(1600 * scale)
        target_h = int(900 * scale)
        offset_x = (win_w - target_w) // 2
        offset_y = (win_h - target_h) // 2

        if scale <= 0:
            return px, py
        rx = int((px - offset_x) / scale)
        ry = int((py - offset_y) / scale)
        return max(0, min(1599, rx)), max(0, min(899, ry))

    def handle_events(self) -> None:
        """Dispatch Pygame window and input events with coordinate transformation."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self.width = max(1024, event.w)
                self.height = max(600, event.h)
                self.screen = pygame.display.set_mode((self.width, self.height), pygame.DOUBLEBUF | pygame.RESIZABLE)
                self._compute_layout()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.current_view in ("arena", "comparison"):
                        self.current_view = "battlefield"
                    elif self.topology.selected_host_id:
                        self.topology.selected_host_id = None
                    else:
                        self.running = False
                elif event.key == pygame.K_F1:
                    self.current_view = "battlefield"
                elif event.key in (pygame.K_F2, pygame.K_m, pygame.K_TAB, pygame.K_l):
                    self.current_view = "comparison" if self.current_view == "battlefield" else "battlefield"
                elif event.key == pygame.K_SPACE:
                    self.toggle_play()
                elif event.key == pygame.K_RIGHT:
                    self.step_forward()
                elif event.key == pygame.K_r:
                    self.reset_playback()

            elif event.type == pygame.MOUSEMOTION:
                rx, ry = self.win_to_ref(event.pos[0], event.pos[1])
                if self.current_view in ("arena", "comparison"):
                    self.arena_view.handle_mouse_motion(rx, ry)
                    self.comparison_drawer.handle_mouse_motion(event.pos[0], event.pos[1])
                else:
                    self.topology.handle_mouse_motion(rx, ry)
                    for btn in self.buttons:
                        btn.handle_event(event, (rx, ry))

            elif event.type == pygame.MOUSEBUTTONDOWN:
                rx, ry = self.win_to_ref(event.pos[0], event.pos[1])

                # Arena view mouse clicks
                if self.current_view in ("arena", "comparison"):
                    action = self.arena_view.handle_mouse_click(rx, ry)
                    if not action:
                        action = self.comparison_drawer.handle_mouse_click(event.pos[0], event.pos[1])
                    if action == "return_to_simulation":
                        self.current_view = "battlefield"
                    continue

                # Top Bar Arena button (click on top-right tag/button)
                if 1300 <= rx <= 1590 and 8 <= ry <= 38:
                    self.current_view = "comparison"
                    continue

                # Timeline scrubber click / drag (x=440..1160, y=830..870)
                if 440 <= rx <= 1160 and 825 <= ry <= 875:
                    ratio = (rx - 440) / 720.0
                    self.current_step = min(self.max_steps, max(0, int(ratio * self.max_steps)))
                    self._update_scenario_for_step()
                    continue

                # Transport & Speed Buttons
                button_clicked = False
                for btn in self.buttons:
                    if btn.handle_event(event, (rx, ry)):
                        button_clicked = True
                        break
                if button_clicked:
                    continue

                # Host node selection
                self.topology.handle_mouse_click(rx, ry)

    def update(self, dt: float) -> None:
        """Advance time, animations, traffic packets, and playback timers."""
        self.topology.update_animations(dt)

        active_conduits = self.current_plan.active_attack_conduits if self.current_plan else []
        contained_hosts = {h_id for h_id, st in self.state_mgr.states.items() if st.is_contained}
        restoring_hosts = {ag.current_target_host for ag in self.defense_engine.agent_states.values() if ag.current_action == DefenseActionType.RESTORE and ag.current_target_host}
        self.traffic_mgr.update(dt, active_conduits, self.playback_speed, contained_hosts=contained_hosts, restoring_hosts=restoring_hosts)

        if self.is_playing:
            self.step_timer += dt * self.playback_speed
            if self.step_timer >= self.step_duration:
                self.step_timer = 0.0
                if self.current_step < self.max_steps:
                    self.current_step += 1
                    self._update_scenario_for_step()
                else:
                    self.is_playing = False
                    self.btn_play.label = "▶"

    # =========================================================================
    # RENDER METHODS
    # =========================================================================

    def render(self) -> None:
        """Draw full screen frame via virtual 1600x900 reference surface with scaling."""
        if self.current_view in ("arena", "comparison"):
            self.arena_view.draw(self.ref_surface)
        else:
            self.battlefield_view.draw(
                surface=self.ref_surface,
                state_mgr=self.state_mgr,
                attack_sim=self.attack_sim,
                traffic_mgr=self.traffic_mgr,
                anomaly_engine=self.anomaly_engine,
                defense_engine=self.defense_engine,
                decisions=self.decisions,
                current_step=self.current_step,
                current_plan=self.current_plan,
                selected_host_id=self.topology.selected_host_id,
                hovered_host_id=self.topology.hovered_host_id,
                is_playing=self.is_playing,
                playback_speed=self.playback_speed,
                buttons=self.buttons,
            )

        # Blit / scale ref_surface to screen
        win_w, win_h = self.screen.get_size()
        if (win_w, win_h) == (1600, 900):
            self.screen.blit(self.ref_surface, (0, 0))
        else:
            scale = min(win_w / 1600.0, win_h / 900.0)
            target_w = int(1600 * scale)
            target_h = int(900 * scale)
            offset_x = (win_w - target_w) // 2
            offset_y = (win_h - target_h) // 2

            scaled = pygame.transform.smoothscale(self.ref_surface, (target_w, target_h))
            self.screen.fill((21, 24, 27))
            self.screen.blit(scaled, (offset_x, offset_y))

        pygame.display.flip()

    def _update_scenario_for_step(self) -> None:
        """Apply deterministic M4 closed-loop attack & defense progression and synchronize states."""
        self.state_mgr.reset_all()
        self.defense_engine.reset()
        self.decision_engine.reset()
        self.anomaly_engine.reset()

        clamped = max(0, min(self.max_steps, self.current_step))
        plan = None
        for s in range(clamped + 1):
            plan = self.attack_sim.apply_single_step(s, defense_engine=self.defense_engine)
            self.anomaly_engine.update_step(s, plan)
            self.decisions = self.decision_engine.evaluate_agents(self.anomaly_engine.agent_states, s)
            self.defense_engine.execute_step(s, self.decisions, self.anomaly_engine.agent_states)

        self.current_plan = plan
        self.live_anomaly_score = self.anomaly_engine.global_anomaly_score
        self.live_velocity = self.anomaly_engine.global_v_t
        self.active_alert = self.anomaly_engine.active_alert

        # Synchronize host attributes for rendering
        for h_id, host in self.topology.hosts.items():
            st = self.state_mgr.get_state(h_id)
            host.compromised = (st.compromise_level != CompromiseLevel.NONE)
            host.compromise_level = st.compromise_level.value

            # Synchronize action indication from responsible Blue Agent
            ag_def = self.defense_engine.agent_states.get(host.agent_id)
            if ag_def and ag_def.current_action != DefenseActionType.SLEEP and ag_def.current_target_host == h_id:
                host.last_action = f"ACT: {ag_def.current_action.value.upper()}"
            elif ag_def and ag_def.is_on_cooldown(h_id):
                cd_val = ag_def.cooldowns.get(h_id, 0)
                step_str = "1 step" if cd_val == 1 else f"{cd_val} steps"
                host.last_action = f"CD ({step_str})"
            elif st.operational_state == OperationalState.REMEDIATED:
                host.last_action = "Remediated"
            elif st.is_contained:
                host.last_action = "Contained"
            else:
                host.last_action = "Sleep"


    def save_screenshot(self, filepath: str) -> None:
        """Save current frame buffer to image file."""
        pygame.image.save(self.screen, filepath)

    # Backward compatibility rendering stubs
    def _render_top_hud(self) -> None:
        pass

    def _render_left_tactical_units(self) -> None:
        pass

    def _render_network_map(self) -> None:
        pass

    def _render_right_recon_panel(self) -> None:
        pass

    def _render_bottom_hud(self) -> None:
        pass

    def _render_hover_tooltip(self) -> None:
        pass
    # =========================================================================
    # APPLICATION EXECUTION
    # =========================================================================

    def run(self, max_frames: int | None = None, screenshot_path: str | None = None) -> None:
        """Main loop runner. Supports max_frames and screenshot export."""
        frames = 0
        while self.running:
            dt = self.clock.tick(self.fps) / 1000.0
            self.handle_events()
            self.update(dt)
            self.render()

            frames += 1
            if screenshot_path and frames == 5:
                self.save_screenshot(screenshot_path)

            if max_frames and frames >= max_frames:
                break

        pygame.quit()
