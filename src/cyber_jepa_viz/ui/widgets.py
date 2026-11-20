"""
Cyber-JEPA Operations UI Widgets.
Flat, austere ops-software rendering helpers:
- 1px flat buttons, threat blocks, unit tags, S_t gauges with tau=0.35 tick
- Host glyphs (workstations, servers, gateways, Crown Jewels)
- Attack trails with arrowheads, waypoints, severed link cross, and projected pivot
- Timeline scrubber with 4 phase blocks, ticks, playhead, and 3-line event log
"""

import math
from typing import Callable, Any
import pygame

from cyber_jepa_viz.ui.theme import (
    COLOR_BAR_BG,
    COLOR_BAR_BORDER,
    COLOR_CARD_BG,
    COLOR_CARD_BORDER,
    COLOR_TEXT,
    COLOR_TEXT_DIM,
    COLOR_TEXT_BRIGHT,
    COLOR_TEXT_WHITE,
    COLOR_ACTIVE_BLUE,
    COLOR_UNIT_TAG_BORDER,
    COLOR_BTN_BG,
    COLOR_BTN_BORDER,
    COLOR_BTN_HOVER,
    COLOR_GAUGE_NOMINAL,
    COLOR_GAUGE_ALERT,
    COLOR_GAUGE_TICK,
    COLOR_RESTORED,
    COLOR_CONTAINED,
    COLOR_CONTAINED_FILL,
    COLOR_PROJECTED,
    COLOR_ATTACK,
    COLOR_THREAT_AMBER,
    COLOR_THREAT_RED,
    COLOR_THREAT_DIM,
    COLOR_PHASE_RECON,
    COLOR_PHASE_FOOTHOLD,
    COLOR_PHASE_PIVOT,
    COLOR_PHASE_CONTAIN,
    OpsFontManager,
)


def draw_dashed_line(
    surface: pygame.Surface,
    color: tuple[int, int, int],
    start_pos: tuple[float, float],
    end_pos: tuple[float, float],
    dash_len: float = 6.0,
    space_len: float = 4.0,
    width: int = 1,
) -> None:
    """Draw a straight dashed line between two points."""
    x1, y1 = start_pos
    x2, y2 = end_pos
    dx = x2 - x1
    dy = y2 - y1
    dist = math.hypot(dx, dy)
    if dist <= 0:
        return

    ux = dx / dist
    uy = dy / dist
    step = dash_len + space_len
    curr = 0.0

    while curr < dist:
        seg_end = min(curr + dash_len, dist)
        p1 = (x1 + ux * curr, y1 + uy * curr)
        p2 = (x1 + ux * seg_end, y1 + uy * seg_end)
        pygame.draw.line(surface, color, p1, p2, width)
        curr += step


def draw_dashed_rect(
    surface: pygame.Surface,
    color: tuple[int, int, int],
    rect: pygame.Rect,
    dash_len: float = 6.0,
    space_len: float = 4.0,
    width: int = 1,
) -> None:
    """Draw a rectangular border using dashed lines."""
    tl = (rect.left, rect.top)
    tr = (rect.right, rect.top)
    br = (rect.right, rect.bottom)
    bl = (rect.left, rect.bottom)

    draw_dashed_line(surface, color, tl, tr, dash_len, space_len, width)
    draw_dashed_line(surface, color, tr, br, dash_len, space_len, width)
    draw_dashed_line(surface, color, br, bl, dash_len, space_len, width)
    draw_dashed_line(surface, color, bl, tl, dash_len, space_len, width)


def draw_arrow(
    surface: pygame.Surface,
    color: tuple[int, int, int],
    start_pos: tuple[float, float],
    end_pos: tuple[float, float],
    width: int = 2,
    arrow_size: float = 7.0,
) -> None:
    """Draw a line with a directional arrowhead at end_pos."""
    pygame.draw.line(surface, color, start_pos, end_pos, width)
    dx = end_pos[0] - start_pos[0]
    dy = end_pos[1] - start_pos[1]
    angle = math.atan2(dy, dx)

    p1 = end_pos
    p2 = (
        end_pos[0] - arrow_size * math.cos(angle - math.pi / 6),
        end_pos[1] - arrow_size * math.sin(angle - math.pi / 6),
    )
    p3 = (
        end_pos[0] - arrow_size * math.cos(angle + math.pi / 6),
        end_pos[1] - arrow_size * math.sin(angle + math.pi / 6),
    )
    pygame.draw.polygon(surface, color, [p1, p2, p3])


class FlatButton:
    """Flat 1px-bordered button with square corners and ops theme."""

    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        on_click: Callable[[], None] | None = None,
        is_active: bool = False,
        primary: bool = False,
    ):
        self.rect = rect
        self.label = label
        self.on_click = on_click
        self.is_active = is_active
        self.primary = primary
        self.is_hovered = False

    @property
    def text(self) -> str:
        return self.label

    @text.setter
    def text(self, val: str) -> None:
        self.label = val

    def handle_event(self, event: pygame.event.Event, mouse_pos: tuple[int, int] | None = None) -> bool:
        """Handle mouse hover and click events. Returns True if button was clicked."""
        pos = mouse_pos if mouse_pos is not None else getattr(event, "pos", pygame.mouse.get_pos())
        self.is_hovered = self.rect.collidepoint(pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.is_hovered:
            if self.on_click:
                self.on_click()
            return True
        return False

    def draw(self, surface: pygame.Surface, font_mgr: Any, font_size: int = 11, **kwargs: Any) -> None:
        """Render flat ops button."""
        if self.is_active:
            bg_col = COLOR_ACTIVE_BLUE
            bdr_col = COLOR_TEXT_WHITE
            txt_col = COLOR_TEXT_WHITE
        elif self.is_hovered:
            bg_col = COLOR_BTN_HOVER
            bdr_col = COLOR_BAR_BORDER
            txt_col = COLOR_TEXT_BRIGHT
        else:
            bg_col = COLOR_BTN_BG
            bdr_col = COLOR_BTN_BORDER
            txt_col = COLOR_TEXT

        pygame.draw.rect(surface, bg_col, self.rect)
        pygame.draw.rect(surface, bdr_col, self.rect, width=1)

        if hasattr(font_mgr, "get_mono"):
            font = font_mgr.get_mono(font_size, bold=self.is_active)
        else:
            font = font_mgr.get(font_size, bold=self.is_active, mono=True)
        s_lbl = font.render(self.label, True, txt_col)
        surface.blit(
            s_lbl,
            (
                self.rect.x + (self.rect.width - s_lbl.get_width()) // 2,
                self.rect.y + (self.rect.height - s_lbl.get_height()) // 2,
            ),
        )


def draw_threat_meter(
    surface: pygame.Surface,
    x: int,
    y: int,
    current_step: int,
    font_mgr: OpsFontManager,
) -> int:
    """
    Renders 5-block flat threat meter.
    Returns total width occupied.
    """
    font = font_mgr.get_mono(11, bold=True)
    s_lbl = font.render("THREAT", True, COLOR_TEXT_DIM)
    surface.blit(s_lbl, (x, y + 1))
    cur_x = x + s_lbl.get_width() + 8

    # Determine 5 block states based on step
    # Step 0-6: 1 amber, 4 dim
    # Step 7-12: 2 amber, 3 dim
    # Step 13-20: 2 amber, 2 red, 1 dim (mockup matches Step 16: 2 amber, 2 red, 1 dim)
    # Step 21-29: 2 amber, 1 red, 2 dim (contained)
    if current_step <= 6:
        block_colors = [COLOR_THREAT_AMBER, COLOR_THREAT_DIM, COLOR_THREAT_DIM, COLOR_THREAT_DIM, COLOR_THREAT_DIM]
    elif current_step <= 12:
        block_colors = [COLOR_THREAT_AMBER, COLOR_THREAT_AMBER, COLOR_THREAT_DIM, COLOR_THREAT_DIM, COLOR_THREAT_DIM]
    elif current_step <= 20:
        block_colors = [COLOR_THREAT_AMBER, COLOR_THREAT_AMBER, COLOR_THREAT_RED, COLOR_THREAT_RED, COLOR_THREAT_DIM]
    else:
        block_colors = [COLOR_THREAT_AMBER, COLOR_THREAT_AMBER, COLOR_RESTORED, COLOR_RESTORED, COLOR_THREAT_DIM]

    sz = 12
    gap = 4
    for col in block_colors:
        pygame.draw.rect(surface, col, (cur_x, y + 2, sz, sz))
        cur_x += sz + gap

    return cur_x - x


def draw_honesty_tag(
    surface: pygame.Surface,
    right_x: int,
    y: int,
    font_mgr: OpsFontManager,
    text: str = "ILLUSTRATIVE SCENARIO · NOT A RECORDED EPISODE",
) -> pygame.Rect:
    """Renders crisp rectangular amber-outlined honesty badge."""
    font = font_mgr.get_mono(11, bold=True)
    s_txt = font.render(text, True, COLOR_THREAT_AMBER)
    w = s_txt.get_width() + 16
    h = 24
    rx = right_x - w
    tag_rect = pygame.Rect(rx, y, w, h)

    pygame.draw.rect(surface, (36, 32, 24), tag_rect)
    pygame.draw.rect(surface, COLOR_THREAT_AMBER, tag_rect, width=1)
    surface.blit(s_txt, (rx + 8, y + (h - s_txt.get_height()) // 2))
    return tag_rect


def draw_unit_tag(
    surface: pygame.Surface,
    x: int,
    y: int,
    agent_num: int,
    s_t: float,
    status_label: str,
    font_mgr: OpsFontManager,
) -> None:
    """
    Renders the Blue Unit tag inside a zone header:
    Solid blue rect 'BLUE-n' + 120px S_t bar with white tick at tau=0.35 + text 'S 0.96 · CONTAIN'.
    """
    font_badge = font_mgr.get_mono(11, bold=True)
    font_text = font_mgr.get_mono(11, bold=False)

    badge_txt = f"BLUE-{agent_num}"
    s_b = font_badge.render(badge_txt, True, COLOR_TEXT_WHITE)
    badge_w = s_b.get_width() + 10
    badge_h = 18

    # Blue unit badge
    pygame.draw.rect(surface, COLOR_ACTIVE_BLUE, (x, y, badge_w, badge_h))
    pygame.draw.rect(surface, COLOR_UNIT_TAG_BORDER, (x, y, badge_w, badge_h), width=1)
    surface.blit(s_b, (x + 5, y + (badge_h - s_b.get_height()) // 2))

    # 120px S_t Progress Bar
    bar_x = x + badge_w + 8
    bar_w = 120
    bar_h = 8
    bar_y = y + (badge_h - bar_h) // 2

    pygame.draw.rect(surface, (20, 24, 28), (bar_x, bar_y, bar_w, bar_h))
    pygame.draw.rect(surface, COLOR_BTN_BORDER, (bar_x, bar_y, bar_w, bar_h), width=1)

    # Normalized fill: 0.0 to 1.0 (clamped at 1.0 max)
    norm_fill = min(1.0, max(0.0, s_t / 1.0))
    fill_w = max(2, int(bar_w * norm_fill))
    fill_col = COLOR_GAUGE_ALERT if s_t >= 0.35 else COLOR_GAUGE_NOMINAL
    pygame.draw.rect(surface, fill_col, (bar_x, bar_y, fill_w, bar_h))

    # Vertical white tick at tau = 0.35
    tick_x = bar_x + int(bar_w * 0.35)
    pygame.draw.line(surface, COLOR_GAUGE_TICK, (tick_x, bar_y - 2), (tick_x, bar_y + bar_h + 1), 1)

    # Metric & Status text
    status_str = f"S {s_t:.2f} · {status_label}"
    s_st = font_text.render(status_str, True, COLOR_TEXT)
    surface.blit(s_st, (bar_x + bar_w + 8, y + (badge_h - s_st.get_height()) // 2))


def draw_host_glyph(
    surface: pygame.Surface,
    host_type: str,
    x: float,
    y: float,
    fill_col: tuple[int, int, int],
    outline_col: tuple[int, int, int],
) -> None:
    """
    Renders flat minimalist ops symbol:
    - Workstation: monitor rectangle with stand
    - Server: tall rectangle with two internal lines
    - Gateway: circle with cross
    - Crown Jewel: square with inner diamond (gold/amber)
    """
    cx, cy = int(x), int(y)

    if host_type == "workstation":
        # Monitor frame
        mw, mh = 22, 16
        m_rect = pygame.Rect(cx - mw // 2, cy - mh // 2 - 2, mw, mh)
        pygame.draw.rect(surface, fill_col, m_rect)
        pygame.draw.rect(surface, outline_col, m_rect, width=1)
        # Screen inner bevel line
        pygame.draw.rect(surface, outline_col, m_rect.inflate(-4, -4), width=1)
        # Stand neck & base
        pygame.draw.line(surface, outline_col, (cx, m_rect.bottom), (cx, m_rect.bottom + 3), 1)
        pygame.draw.line(surface, outline_col, (cx - 5, m_rect.bottom + 3), (cx + 5, m_rect.bottom + 3), 1)

    elif host_type == "server":
        # Tall rectangle
        sw, sh = 16, 24
        s_rect = pygame.Rect(cx - sw // 2, cy - sh // 2, sw, sh)
        pygame.draw.rect(surface, fill_col, s_rect)
        pygame.draw.rect(surface, outline_col, s_rect, width=1)
        # Two horizontal slot lines
        pygame.draw.line(surface, outline_col, (s_rect.left + 3, cy - 3), (s_rect.right - 3, cy - 3), 1)
        pygame.draw.line(surface, outline_col, (s_rect.left + 3, cy + 3), (s_rect.right - 3, cy + 3), 1)

    elif host_type == "gateway":
        # Circle with cross
        gr = 12
        pygame.draw.circle(surface, fill_col, (cx, cy), gr)
        pygame.draw.circle(surface, outline_col, (cx, cy), gr, width=1)
        pygame.draw.line(surface, outline_col, (cx - gr + 3, cy), (cx + gr - 3, cy), 1)
        pygame.draw.line(surface, outline_col, (cx, cy - gr + 3), (cx, cy + gr - 3), 1)

    elif host_type == "crown_jewel":
        # Square with inner diamond
        cw = 22
        c_rect = pygame.Rect(cx - cw // 2, cy - cw // 2, cw, cw)
        pygame.draw.rect(surface, fill_col, c_rect)
        pygame.draw.rect(surface, outline_col, c_rect, width=1)
        # Inner diamond
        d_pts = [(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)]
        pygame.draw.polygon(surface, outline_col, d_pts, width=1)


def draw_waypoint(
    surface: pygame.Surface,
    x: float,
    y: float,
    step_num: int,
    font_mgr: OpsFontManager,
) -> None:
    """Renders small circular waypoint marker with step number."""
    cx, cy = int(x), int(y)
    r = 9
    pygame.draw.circle(surface, COLOR_CARD_BG, (cx, cy), r)
    pygame.draw.circle(surface, COLOR_ATTACK, (cx, cy), r, width=1)

    font = font_mgr.get_mono(11, bold=True)
    s_txt = font.render(str(step_num), True, COLOR_ATTACK)
    surface.blit(s_txt, (cx - s_txt.get_width() // 2, cy - s_txt.get_height() // 2))


def draw_selected_host_card(
    surface: pygame.Surface,
    host_x: float,
    host_y: float,
    card_x: int,
    card_y: int,
    card_w: int,
    card_h: int,
    host_name: str,
    host_type: str,
    ip: str,
    zone_name: str,
    state_str: str,
    jepa_delta_str: str,
    cooldown_val: int,
    font_mgr: OpsFontManager,
) -> pygame.Rect:
    """
    Renders the selected-host card with leader line to the host.
    Matches exact structure in reference mockup:
    User_A1 · WORKSTATION
    10.1.2.11 · Net A Operational
    State: ROOT → CONTAINED
    JEPA Δ 0.94 > τ 0.35 · CD 2
    """
    card_rect = pygame.Rect(card_x, card_y, card_w, card_h)

    # Leader line from card to host
    leader_start = (card_rect.right, card_rect.top + 20)
    pygame.draw.line(surface, COLOR_CARD_BORDER, leader_start, (host_x, host_y), 1)

    # Card background and border
    pygame.draw.rect(surface, COLOR_CARD_BG, card_rect)
    pygame.draw.rect(surface, COLOR_CARD_BORDER, card_rect, width=1)

    font_bold = font_mgr.get_mono(11, bold=True)
    font_norm = font_mgr.get_mono(11, bold=False)

    px = card_x + 8
    py = card_y + 8

    # Line 1: Host Name · TYPE
    l1 = f"{host_name} · {host_type.upper()}"
    surface.blit(font_bold.render(l1, True, COLOR_TEXT_BRIGHT), (px, py))
    py += 15

    # Line 2: IP · Zone
    l2 = f"{ip} · {zone_name}"
    surface.blit(font_norm.render(l2, True, COLOR_TEXT_DIM), (px, py))
    py += 15

    # Line 3: State transition
    l3 = f"State: {state_str}"
    surface.blit(font_norm.render(l3, True, COLOR_TEXT), (px, py))
    py += 15

    # Line 4: JEPA drift and Cooldown
    cd_str = f" · CD {cooldown_val}" if cooldown_val > 0 else ""
    l4 = f"{jepa_delta_str}{cd_str}"
    surface.blit(font_bold.render(l4, True, COLOR_PROJECTED), (px, py))

    return card_rect


def draw_timeline(
    surface: pygame.Surface,
    start_x: int,
    end_x: int,
    y: int,
    current_step: int,
    total_steps: int,
    font_mgr: OpsFontManager,
) -> tuple[pygame.Rect, dict[str, pygame.Rect]]:
    """
    Renders 4-phase segmented timeline scrubber with phase blocks, ticks, and playhead.
    Returns (scrubber_hit_rect, phase_block_rects).
    """
    timeline_w = end_x - start_x
    bar_h = 16

    # 4 Phases in CAGE 4
    # Recon: 0-6 (7 steps)
    # Foothold: 7-12 (6 steps)
    # Pivot: 13-20 (8 steps)
    # Containment: 21-29 (9 steps)
    # Total = 30 steps (0..29)
    step_w = timeline_w / float(total_steps)

    w_recon = step_w * 7.0
    w_foothold = step_w * 6.0
    w_pivot = step_w * 8.0
    w_contain = timeline_w - (w_recon + w_foothold + w_pivot)

    x_recon = start_x
    x_foothold = x_recon + w_recon
    x_pivot = x_foothold + w_foothold
    x_contain = x_pivot + w_pivot

    r_recon = pygame.Rect(int(x_recon), y, int(w_recon), bar_h)
    r_foothold = pygame.Rect(int(x_foothold), y, int(w_foothold), bar_h)
    r_pivot = pygame.Rect(int(x_pivot), y, int(w_pivot), bar_h)
    r_contain = pygame.Rect(int(x_contain), y, int(w_contain), bar_h)

    pygame.draw.rect(surface, COLOR_PHASE_RECON, r_recon)
    pygame.draw.rect(surface, COLOR_PHASE_FOOTHOLD, r_foothold)
    pygame.draw.rect(surface, COLOR_PHASE_PIVOT, r_pivot)
    pygame.draw.rect(surface, COLOR_PHASE_CONTAIN, r_contain)

    # 1px border around each block
    for r in (r_recon, r_foothold, r_pivot, r_contain):
        pygame.draw.rect(surface, COLOR_BAR_BORDER, r, width=1)

    # Step tick marks
    for s in range(total_steps + 1):
        tx = start_x + int(s * step_w)
        pygame.draw.line(surface, (45, 52, 60), (tx, y), (tx, y + bar_h), 1)

    # Playhead indicator
    playhead_x = start_x + int(current_step * step_w)
    pygame.draw.line(surface, COLOR_TEXT_WHITE, (playhead_x, y - 4), (playhead_x, y + bar_h + 4), 2)
    # Downward triangle on top of playhead
    tri_pts = [
        (playhead_x - 4, y - 6),
        (playhead_x + 4, y - 6),
        (playhead_x, y - 1),
    ]
    pygame.draw.polygon(surface, COLOR_TEXT_WHITE, tri_pts)

    # Phase text labels underneath
    font_lbl = font_mgr.get_mono(11, bold=False)
    labels = [
        ("RECON 0-6", r_recon),
        ("FOOTHOLD 7-12", r_foothold),
        ("PIVOT 13-20", r_pivot),
        ("CONTAINMENT 21-29", r_contain),
    ]
    for text, r_block in labels:
        s_t = font_lbl.render(text, True, COLOR_TEXT_DIM)
        surface.blit(s_t, (r_block.x + (r_block.width - s_t.get_width()) // 2, y + bar_h + 6))

    scrubber_hit_rect = pygame.Rect(start_x, y - 6, timeline_w, bar_h + 12)
    return scrubber_hit_rect, {
        "recon": r_recon,
        "foothold": r_foothold,
        "pivot": r_pivot,
        "contain": r_contain,
    }


def draw_event_log(
    surface: pygame.Surface,
    x: int,
    y: int,
    events: list[tuple[str, tuple[int, int, int]]],
    font_mgr: OpsFontManager,
) -> None:
    """
    Renders compact 3-line monospace event log on bottom right.
    Color coded: restore green, adversary amber/red, contain light red.
    """
    font = font_mgr.get_mono(11, bold=False)
    cy = y
    for line_text, color in events[-3:]:
        s_line = font.render(line_text, True, color)
        surface.blit(s_line, (x, cy))
        cy += 14


def draw_legend(
    surface: pygame.Surface,
    x: int,
    y: int,
    font_mgr: OpsFontManager,
) -> None:
    """
    Renders the bottom legend row under the map:
    Clean, Probed, Root, Isolated, Restored.
    """
    font = font_mgr.get_mono(11, bold=False)
    items = [
        ("Clean", "square", (35, 45, 54), (95, 134, 166)),
        ("Probed", "square", (45, 42, 32), (217, 164, 59)),
        ("Root", "square", (58, 37, 34), (200, 69, 59)),
        ("Isolated", "dashed_square", (60, 32, 32), (200, 69, 59)),
        ("Restored", "circle", (28, 32, 36), (106, 165, 100)),
    ]

    cur_x = x
    sz = 10
    for label, shape, fill_col, bdr_col in items:
        if shape == "circle":
            pygame.draw.circle(surface, fill_col, (cur_x + sz // 2, y + sz // 2), sz // 2)
            pygame.draw.circle(surface, bdr_col, (cur_x + sz // 2, y + sz // 2), sz // 2, width=1)
        elif shape == "dashed_square":
            draw_dashed_rect(surface, bdr_col, pygame.Rect(cur_x, y, sz, sz), dash_len=3, space_len=2)
        else:
            pygame.draw.rect(surface, fill_col, (cur_x, y, sz, sz))
            pygame.draw.rect(surface, bdr_col, (cur_x, y, sz, sz), width=1)

        cur_x += sz + 6
        s_lbl = font.render(label, True, COLOR_TEXT_DIM)
        surface.blit(s_lbl, (cur_x, y - 1))
        cur_x += s_lbl.get_width() + 18
