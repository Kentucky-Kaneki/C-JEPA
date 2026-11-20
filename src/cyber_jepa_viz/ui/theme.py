"""
Cyber-JEPA Operations UI Theme.
Defines colors, font loaders with fallback, and fixed 1600x900 reference geometry.
Adheres strictly to the real-ops software visual language (flat fills, 1px lines, square corners).
"""

from pathlib import Path
import pygame

# =============================================================================
# COLOR PALETTE (Real Ops Software / Falcon-Foundry Style)
# =============================================================================

# Canvas & Panels
COLOR_MAP_BG = (28, 32, 36)            # #1c2024
COLOR_GRID = (36, 42, 48)              # #242a30 (80px grid)
COLOR_BAR_BG = (21, 24, 27)            # #15181b (top and bottom bars)
COLOR_BAR_BORDER = (58, 67, 75)        # #3a434b (1px dividers)
COLOR_CARD_BG = (21, 24, 27)           # #15181b (selected-host card)
COLOR_CARD_BORDER = (95, 134, 166)     # #5f86a6 (1px card outline)

# Text Hierarchy
COLOR_TEXT = (201, 204, 198)           # #c9ccc6 (standard body)
COLOR_TEXT_DIM = (139, 146, 153)       # #8b9299 (labels, coordinates, secondary)
COLOR_TEXT_BRIGHT = (227, 229, 224)    # #e3e5e0 (headings, key metrics)
COLOR_TEXT_WHITE = (255, 255, 255)

# Zones
COLOR_ZONE_FILL = (32, 37, 42)         # #20252a
COLOR_ZONE_BORDER = (74, 84, 93)       # #4a545d (dashed line)
COLOR_ZONE_COMP_FILL = (42, 33, 34)    # #2a2122 (compromised zone fill)
COLOR_ZONE_COMP_BORDER = (200, 69, 59) # #c8453b (compromised zone border)

# Conduits & Links
COLOR_LINK = (74, 84, 93)              # #4a545d
COLOR_LINK_PEER = (95, 134, 166)       # #5f86a6 (GW_A_Restr to GW_B_Restr)
COLOR_ATTACK = (200, 69, 59)           # #c8453b (red attack trail)
COLOR_PROJECTED = (217, 164, 59)       # #d9a43b (projected pivot line)

# Host States
COLOR_HOST_CLEAN_FILL = (35, 45, 54)   # #232d36
COLOR_HOST_CLEAN_OUTLINE = (95, 134, 166) # #5f86a6
COLOR_HOST_PROBED_FILL = (45, 42, 32)  # #2d2a20
COLOR_HOST_PROBED_OUTLINE = (217, 164, 59) # #d9a43b (also used for Crown Jewels)
COLOR_HOST_ROOT_FILL = (58, 37, 34)    # #3a2522
COLOR_HOST_ROOT_OUTLINE = (200, 69, 59)# #c8453b
COLOR_RESTORED = (106, 165, 100)       # #6aa564 (green ring & tick)
COLOR_CONTAINED = (200, 69, 59)        # #c8453b (dashed isolation barrier)
COLOR_CONTAINED_FILL = (60, 32, 32, 100)

# Units & UI Controls
COLOR_ACTIVE_BLUE = (47, 95, 133)      # #2f5f85 (active button & unit tag fill)
COLOR_UNIT_TAG_BORDER = (95, 134, 166) # #5f86a6
COLOR_BTN_BG = (28, 35, 42)            # #1c232a
COLOR_BTN_BORDER = (58, 67, 75)        # #3a434b
COLOR_BTN_HOVER = (40, 52, 64)

# S_t Gauge Colors
COLOR_GAUGE_NOMINAL = (95, 134, 166)   # #5f86a6 (below tau=0.35)
COLOR_GAUGE_ALERT = (200, 69, 59)      # #c8453b (at or above tau=0.35)
COLOR_GAUGE_TICK = (255, 255, 255)

# Timeline Phase Blocks
COLOR_PHASE_RECON = (74, 84, 93)       # #4a545d (Steps 0-6)
COLOR_PHASE_FOOTHOLD = (107, 90, 44)   # #6b5a2c (Steps 7-12)
COLOR_PHASE_PIVOT = (122, 58, 51)      # #7a3a33 (Steps 13-20)
COLOR_PHASE_CONTAIN = (53, 97, 74)     # #35614a (Steps 21-29)

# Threat Meter Blocks
COLOR_THREAT_AMBER = (217, 164, 59)    # #d9a43b
COLOR_THREAT_RED = (200, 69, 59)       # #c8453b
COLOR_THREAT_DIM = (45, 52, 60)

# Strategy Arena Baseline Bars
COLOR_ARENA_JEPA = (47, 95, 133)       # #2f5f85 (Cyber-JEPA)
COLOR_ARENA_REACTIVE = (200, 69, 59)   # #c8453b (Reactive Sentinel)
COLOR_ARENA_SLEEP = (106, 165, 100)    # #6aa564 (Passive Sleep per amendment 5)

# =============================================================================
# FIXED REFERENCE GEOMETRY (1600x900)
# =============================================================================
REF_WIDTH = 1600
REF_HEIGHT = 900

TOP_BAR_RECT = pygame.Rect(0, 0, 1600, 44)
MAP_AREA_RECT = pygame.Rect(0, 44, 1600, 776)
BOTTOM_BAR_RECT = pygame.Rect(0, 820, 1600, 80)

# Exact Zone Coordinates from Reference Specification
ZONE_RECTS = {
    0: pygame.Rect(80, 110, 550, 320),    # Zone 0 Net A Restricted (80,110)-(630,430)
    1: pygame.Rect(80, 450, 550, 340),    # Zone 1 Net A Operational (80,450)-(630,790)
    2: pygame.Rect(970, 110, 550, 320),   # Zone 2 Net B Restricted (970,110)-(1520,430)
    3: pygame.Rect(970, 450, 550, 340),   # Zone 3 Net B Operational (970,450)-(1520,790)
    4: pygame.Rect(650, 110, 300, 680),   # Zone 4 HQ (650,110)-(950,790)
}

# Exact Host Reference Coordinates
HOST_POSITIONS = {
    # Zone 0: Net A Restricted
    "CrownJewel_A": (260, 200),
    "Server_A1": (480, 190),
    "GW_A_Restr": (400, 300),

    # Zone 1: Net A Operational
    "GW_A_Oper": (400, 520),
    "User_A0": (300, 660),
    "User_A1": (420, 700),
    "User_A2": (540, 660),

    # Zone 2: Net B Restricted
    "Server_B1": (1120, 190),
    "GW_B_Restr": (1200, 300),
    "CrownJewel_B": (1340, 200),

    # Zone 3: Net B Operational
    "GW_B_Oper": (1200, 520),
    "User_B0": (1060, 660),
    "User_B1": (1180, 700),
    "User_B2": (1300, 660),

    # Zone 4: HQ
    "HQ_Admin": (800, 250),
    "GW_HQ": (800, 470),
    "HQ_WebServer": (740, 720),
    "HQ_Office0": (860, 720),

    # External Adversary Origin
    "ADV_EXTERNAL": (700, 800),
}


# =============================================================================
# TYPOGRAPHY & FONT MANAGER
# =============================================================================

class OpsFontManager:
    """
    Caches and serves fonts matching the IBM Plex specification.
    Looks for bundled TTFs in assets/fonts/, with robust fallback to system monospace.
    """

    def __init__(self):
        self._fonts: dict[tuple[str, int, bool], pygame.font.Font] = {}

        # Look for fonts directory relative to project root
        repo_root = Path(__file__).resolve().parent.parent.parent.parent
        self.fonts_dir = repo_root / "assets" / "fonts"

        self.sans_path: Path | None = None
        self.mono_path: Path | None = None

        if self.fonts_dir.exists():
            for f in self.fonts_dir.glob("*.ttf"):
                fname = f.name.lower()
                if "plexsans" in fname and not self.sans_path:
                    self.sans_path = f
                elif "plexmono" in fname and not self.mono_path:
                    self.mono_path = f

        # Fallback system font names
        self.mono_fallback = "consolas"
        self.sans_fallback = "segoeui"

    def get_mono(self, size: int, bold: bool = False) -> pygame.font.Font:
        """Get or create cached monospace font."""
        size = max(11, size)
        key = ("mono", size, bold)
        if key not in self._fonts:
            font = None
            if self.mono_path and self.mono_path.exists():
                try:
                    font = pygame.font.Font(str(self.mono_path), size)
                    if bold:
                        font.set_bold(True)
                except Exception:
                    font = None
            if font is None:
                font = pygame.font.SysFont(self.mono_fallback, size, bold=bold)
            self._fonts[key] = font
        return self._fonts[key]

    def get_sans(self, size: int, bold: bool = False) -> pygame.font.Font:
        """Get or create cached sans font (used for primary titles)."""
        size = max(11, size)
        key = ("sans", size, bold)
        if key not in self._fonts:
            font = None
            if self.sans_path and self.sans_path.exists():
                try:
                    font = pygame.font.Font(str(self.sans_path), size)
                    if bold:
                        font.set_bold(True)
                except Exception:
                    font = None
            if font is None:
                font = pygame.font.SysFont(self.sans_fallback, size, bold=bold)
            self._fonts[key] = font
        return self._fonts[key]
