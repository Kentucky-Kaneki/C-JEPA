"""
UI widgets, frosted-glass panels, status badges, typography helpers, and buttons.
Includes adaptive text wrapping and auto-sizing for responsive layouts.
"""

from typing import Callable
import pygame

from cyber_jepa_viz.config import (
    COLOR_PANEL_BG,
    COLOR_PANEL_BORDER,
    COLOR_PANEL_HEADER,
    COLOR_BTN_NORMAL,
    COLOR_BTN_HOVER,
    COLOR_BTN_ACTIVE,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED,
    COLOR_CYAN_GLOW,
    COLOR_PILL_SLEEP,
    COLOR_PILL_SLEEP_TEXT,
    COLOR_PILL_ACT,
    COLOR_PILL_ACT_TEXT,
    COLOR_AMBER_WARN,
    COLOR_BLUE_AGENT,
)


class FontManager:
    """Manages cached fonts with graceful system fallbacks across resolutions."""

    def __init__(self):
        pygame.font.init()
        self.font_names = ["consolas", "lucidaconsole", "dejavusansmono", "segoeui", "arial", None]
        self._cache: dict[tuple[str, int, bool], pygame.font.Font] = {}

    def get(self, size: int, bold: bool = False, mono: bool = True) -> pygame.font.Font:
        key = ("mono" if mono else "sans", size, bold)
        if key in self._cache:
            return self._cache[key]

        font = None
        names = ["consolas", "lucidaconsole", "couriernew"] if mono else ["segoeui", "helvetica", "arial"]
        for name in names:
            try:
                font = pygame.font.SysFont(name, size, bold=bold)
                if font:
                    break
            except Exception:
                continue

        if font is None:
            font = pygame.font.Font(None, size)

        self._cache[key] = font
        return font


def render_wrapped_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    color: tuple[int, int, int],
    rect: pygame.Rect,
    line_spacing: int = 3,
) -> int:
    """Wraps text within bounding rect, rendering line by line without clipping."""
    words = text.split(" ")
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        w, _ = font.size(test_line)
        if w <= rect.width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    y = rect.y
    line_height = font.get_linesize()
    for line in lines:
        if y + line_height > rect.bottom:
            break
        txt_surf = font.render(line, True, color)
        surface.blit(txt_surf, (rect.x, y))
        y += line_height + line_spacing

    return y


def draw_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    title: str | None = None,
    badge: str | None = None,
    badge_color: tuple[int, int, int] | None = None,
    border_color: tuple[int, int, int] = COLOR_PANEL_BORDER,
    header_height: int = 26,
    font_manager: FontManager | None = None,
    font_size: int = 12,
) -> pygame.Rect:
    """Renders a sleek technical command panel with an optional header bar and badge."""
    # Main panel body
    pygame.draw.rect(surface, COLOR_PANEL_BG, rect, border_radius=4)
    pygame.draw.rect(surface, border_color, rect, width=1, border_radius=4)

    body_rect = pygame.Rect(rect.x, rect.y, rect.width, rect.height)

    # Header bar
    if title and font_manager:
        h_rect = pygame.Rect(rect.x, rect.y, rect.width, header_height)
        pygame.draw.rect(surface, COLOR_PANEL_HEADER, h_rect, border_top_left_radius=4, border_top_right_radius=4)
        pygame.draw.line(surface, border_color, (rect.x, rect.y + header_height), (rect.right, rect.y + header_height), 1)

        font_title = font_manager.get(font_size, bold=True, mono=True)
        txt_surf = font_title.render(title.upper(), True, COLOR_TEXT_PRIMARY)
        surface.blit(txt_surf, (rect.x + 8, rect.y + (header_height - txt_surf.get_height()) // 2))

        if badge:
            font_badge = font_manager.get(max(9, font_size - 2), bold=True, mono=True)
            b_col = badge_color or COLOR_CYAN_GLOW
            b_surf = font_badge.render(badge, True, b_col)
            surface.blit(b_surf, (rect.right - b_surf.get_width() - 8, rect.y + (header_height - b_surf.get_height()) // 2))

        body_rect = pygame.Rect(rect.x, rect.y + header_height, rect.width, rect.height - header_height)

    return body_rect


def draw_status_pill(
    surface: pygame.Surface,
    x: int,
    y: int,
    text: str,
    pill_type: str = "sleep",
    font_manager: FontManager | None = None,
    font_size: int = 11,
) -> pygame.Rect:
    """Renders a glowing technical status indicator (e.g. SLEEP, ACT, ALERT)."""
    if font_manager is None:
        font_manager = FontManager()

    if pill_type == "sleep":
        txt_col = COLOR_PILL_SLEEP_TEXT
        bg_color = COLOR_PILL_SLEEP
        border_color = (16, 185, 129)
    elif pill_type == "warn":
        txt_col = (255, 215, 0)
        bg_color = (64, 48, 16)
        border_color = (245, 158, 11)
    else:  # "act"
        txt_col = COLOR_PILL_ACT_TEXT
        bg_color = COLOR_PILL_ACT
        border_color = (239, 68, 68)

    font = font_manager.get(font_size, bold=True, mono=True)
    txt_surf = font.render(text.upper(), True, txt_col)

    w = txt_surf.get_width() + 14
    h = txt_surf.get_height() + 6
    pill_rect = pygame.Rect(x, y, w, h)

    pygame.draw.rect(surface, bg_color, pill_rect, border_radius=h // 2)
    pygame.draw.rect(surface, border_color, pill_rect, width=1, border_radius=h // 2)
    surface.blit(txt_surf, (x + 7, y + 3))

    return pill_rect


class Button:
    """Interactive command button with hover states and callback dispatch."""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        on_click: Callable[[], None] | None = None,
        is_active: bool = False,
        primary: bool = False,
    ):
        self.rect = rect
        self.text = text
        self.on_click = on_click
        self.is_active = is_active
        self.primary = primary
        self.is_hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Process mouse movement and click events."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()
                return True
        return False

    def draw(self, surface: pygame.Surface, font_manager: FontManager, font_size: int = 12) -> None:
        """Render button state."""
        font = font_manager.get(font_size, bold=True, mono=True)

        if self.is_active:
            bg_col = COLOR_BTN_ACTIVE
            txt_col = (10, 14, 26)
            border_col = COLOR_CYAN_GLOW
        elif self.is_hovered:
            bg_col = COLOR_BTN_HOVER
            txt_col = COLOR_TEXT_PRIMARY
            border_col = COLOR_CYAN_GLOW
        else:
            bg_col = COLOR_BTN_NORMAL
            txt_col = COLOR_TEXT_PRIMARY if self.primary else COLOR_TEXT_SECONDARY
            border_col = COLOR_PANEL_BORDER

        pygame.draw.rect(surface, bg_col, self.rect, border_radius=4)
        pygame.draw.rect(surface, border_col, self.rect, width=1, border_radius=4)

        txt_surf = font.render(self.text, True, txt_col)
        tx = self.rect.x + (self.rect.width - txt_surf.get_width()) // 2
        ty = self.rect.y + (self.rect.height - txt_surf.get_height()) // 2
        surface.blit(txt_surf, (tx, ty))


def draw_tooltip(
    surface: pygame.Surface,
    x: int,
    y: int,
    lines: list[tuple[str, str]],
    font_manager: FontManager,
    font_size: int = 10,
) -> None:
    """Floating tactical inspector overlay displaying host metadata."""
    font_label = font_manager.get(font_size, bold=True, mono=True)
    font_val = font_manager.get(font_size, bold=False, mono=True)

    rendered_lines: list[tuple[pygame.Surface, pygame.Surface]] = []
    max_w = 160
    total_h = 12

    for label, val in lines:
        s_lbl = font_label.render(f"{label}:", True, COLOR_TEXT_SECONDARY)
        s_val = font_val.render(f" {val}", True, COLOR_TEXT_PRIMARY)
        rendered_lines.append((s_lbl, s_val))
        line_w = s_lbl.get_width() + s_val.get_width() + 18
        if line_w > max_w:
            max_w = line_w
        total_h += s_lbl.get_height() + 4

    sw, sh = surface.get_width(), surface.get_height()
    tt_x = min(x + 14, sw - max_w - 10)
    tt_y = min(y + 14, sh - total_h - 10)
    tt_rect = pygame.Rect(tt_x, tt_y, max_w, total_h)

    pygame.draw.rect(surface, (12, 18, 32), tt_rect, border_radius=4)
    pygame.draw.rect(surface, COLOR_CYAN_GLOW, tt_rect, width=1, border_radius=4)

    curr_y = tt_y + 6
    for s_lbl, s_val in rendered_lines:
        surface.blit(s_lbl, (tt_x + 8, curr_y))
        surface.blit(s_val, (tt_x + 8 + s_lbl.get_width(), curr_y))
        curr_y += s_lbl.get_height() + 4
