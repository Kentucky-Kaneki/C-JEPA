"""
M5 Strategy Arena — Comparative Evaluation for Cyber-JEPA CAGE 4.
Delegates rendering and interaction to ArenaView in the real-ops software visual language.
"""

from typing import Any
import pygame

from cyber_jepa_viz.config import BENCHMARK_SCORECARD, RESEARCH_PARAMS
from cyber_jepa_viz.ui_components import FontManager
from cyber_jepa_viz.ui.arena_view import ArenaView
from cyber_jepa_viz.ui.theme import OpsFontManager


class ComparisonDashboardDrawer:
    """
    Renders the M5 Strategy Arena in the real-ops software visual language.
    Displays verified CAGE 4 benchmark metrics through flat 1px ops dossiers and battle meters.
    """

    def __init__(self, font_mgr: Any):
        self.font_mgr = font_mgr
        self.arena_view = ArenaView(font_mgr if isinstance(font_mgr, OpsFontManager) else OpsFontManager())
        self.btn_return_rect: pygame.Rect = self.arena_view.btn_return_rect
        self.is_hover_return: bool = False

        # Fixed verified benchmark data
        self.data_jepa = BENCHMARK_SCORECARD["jepa"]
        self.data_reactive = BENCHMARK_SCORECARD["reactive"]
        self.data_sleep = BENCHMARK_SCORECARD["sleep"]

    def handle_mouse_motion(self, px: int, py: int) -> None:
        """Track hover over interactive controls."""
        self.arena_view.handle_mouse_motion(px, py)
        self.is_hover_return = self.arena_view.is_hover_return

    def handle_mouse_click(self, px: int, py: int) -> str | None:
        """Handle clicks on arena controls. Returns 'return_to_simulation' if button clicked."""
        return self.arena_view.handle_mouse_click(px, py)

    def draw(self, surface: pygame.Surface, is_compact: bool = False) -> None:
        """Render complete M5 Strategy Arena onto target surface."""
        self.arena_view.draw(surface)
        self.btn_return_rect = self.arena_view.btn_return_rect
