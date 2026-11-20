"""
Configuration, UI themes, and coordinate constants for Cyber-JEPA CAGE 4 Visualization.
"""

from dataclasses import dataclass
import pygame

# Default window dimensions
WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 900
TARGET_FPS = 60

# Futuristic Command Center Color Palette
COLOR_BG = (10, 14, 26)                # Deep obsidian navy
COLOR_PANEL_BG = (16, 24, 42)          # Semi-translucent dark slate
COLOR_PANEL_BORDER = (35, 50, 75)      # Crisp structural border
COLOR_PANEL_HEADER = (22, 33, 56)      # Elevated header bar

# Accent & Data Colors
COLOR_CYAN_GLOW = (0, 229, 255)        # Network conduit glow
COLOR_CYAN_DIM = (0, 110, 140)         # Ambient backbone link
COLOR_BLUE_AGENT = (41, 121, 255)      # Defensive Blue Agent
COLOR_BLUE_ACCENT = (0, 176, 255)      # Technical UI accent
COLOR_RED_ATTACK = (255, 23, 68)       # Red adversary / compromise
COLOR_GREEN_USER = (0, 230, 118)       # Legitimate Green user activity
COLOR_AMBER_WARN = (255, 171, 0)       # Phase-space anomaly threshold
COLOR_PURPLE_CROWN = (179, 136, 255)   # Crown Jewel assets

# Text Colors
COLOR_TEXT_PRIMARY = (248, 250, 252)   # Pure white/platinum
COLOR_TEXT_SECONDARY = (148, 163, 184) # Crisp technical slate
COLOR_TEXT_MUTED = (100, 116, 139)     # Dimmed labels / captions

# Interactive States
COLOR_BTN_NORMAL = (24, 36, 60)
COLOR_BTN_HOVER = (38, 58, 96)
COLOR_BTN_ACTIVE = (0, 176, 255)

# Status Pill Colors
COLOR_PILL_SLEEP = (16, 64, 48)
COLOR_PILL_SLEEP_TEXT = (52, 211, 153)
COLOR_PILL_ACT = (100, 24, 36)
COLOR_PILL_ACT_TEXT = (248, 113, 113)

# Verified CAGE 4 Research Parameters (configs & cage4_defender.py)
RESEARCH_PARAMS = {
    "context_window_h": 4,
    "latent_dim_dz": 64,
    "obs_dim_zone": 100,      # 92 raw features zero-padded to 100
    "obs_dim_hq": 400,        # 210 raw features zero-padded to 400
    "velocity_weight_wv": 0.25,
    "clean_mean_vel": 0.12,
    "alert_threshold_tau": 0.35,
    "cooldown_steps": 2,
    "episodes_evaluated": 50,
    "steps_per_episode": 29,  # 29 steps * 5 agents * 50 eps = 7,250 decisions
    "total_agent_decisions": 7250,
}

# Verified CAGE 4 Benchmark Scorecard (cage4_benchmark_results.json)
BENCHMARK_SCORECARD = {
    "jepa": {
        "name": "Cyber-JEPA (Ours)",
        "mean_team_reward": -50.00,
        "std_team_reward": 44.55,
        "restores": 194,
        "sleeps": 7056,
        "sleep_pct": 97.32,
        "latency_ms": 12.32,
        "tradeoff": "Targeted active defense; 57.3% fewer disruptions than Reactive.",
    },
    "reactive": {
        "name": "Reactive Baseline",
        "mean_team_reward": -78.50,
        "std_team_reward": 56.01,
        "restores": 454,
        "sleeps": 6796,
        "sleep_pct": 93.74,
        "latency_ms": 0.11,
        "tradeoff": "Continuous disruptions (454 Restores) on benign user activity.",
    },
    "sleep": {
        "name": "Passive Sleep",
        "mean_team_reward": -32.90,
        "std_team_reward": 45.80,
        "restores": 0,
        "sleeps": 7250,
        "sleep_pct": 100.00,
        "latency_ms": 0.013,
        "tradeoff": "Zero disruption (0 Restores), but adversary operates completely uncontested.",
    },
}
