"""
Standalone Launcher for Cyber-JEPA CAGE 4 Enterprise Visualization (M2).

Usage:
    # Standard desktop GUI execution (1600x900 @ 60 FPS)
    python scripts/run_cage4_visualization.py

    # Compact desktop window (1280x720)
    python scripts/run_cage4_visualization.py --width 1280 --height 720

    # Launch directly at Step 15 with User_A0 selected
    python scripts/run_cage4_visualization.py --step 15 --select_host User_A0

    # Headless verification run with screenshot capture
    python scripts/run_cage4_visualization.py --headless_check --screenshot_path screenshots/m2_1600x900.png --step 15
"""

import argparse
import os
from pathlib import Path
import sys

repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root / "src"))

from cyber_jepa_viz.app import CyberJEPACmdCenter
from cyber_jepa_viz.config import WINDOW_WIDTH, WINDOW_HEIGHT, TARGET_FPS


def parse_args():
    parser = argparse.ArgumentParser(description="Cyber-JEPA CAGE 4 Enterprise Visualization")
    parser.add_argument("--width", type=int, default=WINDOW_WIDTH, help="Window display width (default 1600)")
    parser.add_argument("--height", type=int, default=WINDOW_HEIGHT, help="Window display height (default 900)")
    parser.add_argument("--fps", type=int, default=TARGET_FPS, help="Target frame rate (default 60)")
    parser.add_argument("--step", type=int, default=0, help="Initial simulation step (0..29)")
    parser.add_argument("--view", type=str, choices=["battlefield", "arena", "comparison"], default="battlefield", help="Initial screen view: battlefield or arena/comparison")
    parser.add_argument("--select_host", type=str, default=None, help="Host to open in inspector")
    parser.add_argument("--headless_check", action="store_true", help="Run in headless mode for automated verification")
    parser.add_argument("--max_frames", type=int, default=None, help="Terminate after N frames")
    parser.add_argument("--screenshot_path", type=str, default=None, help="Save frame screenshot to image path")
    return parser.parse_args()


def main():
    args = parse_args()

    if args.headless_check:
        print("[HEADLESS CHECK] Configuring dummy video driver for automated verification...")
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        max_frames = args.max_frames or 15
    else:
        max_frames = args.max_frames

    if args.screenshot_path:
        os.makedirs(Path(args.screenshot_path).parent, exist_ok=True)

    print(f"============================================================")
    print(f"  Cyber-JEPA CAGE 4 Enterprise Defense Visualization (M3)")
    print(f"============================================================")
    print(f"Resolution: {args.width}x{args.height} | FPS: {args.fps}")
    print(f"Initial Step: {args.step} / 29 | Selected Host: {args.select_host}")
    if args.screenshot_path:
        print(f"Screenshot target: {args.screenshot_path}")
    print(f"Initializing Pygame command center...\n")

    app = CyberJEPACmdCenter(width=args.width, height=args.height, fps=args.fps)
    if args.view in ("arena", "comparison"):
        app.current_view = "comparison"
    if args.step > 0:
        app.current_step = min(29, max(0, args.step))
        app._update_scenario_for_step()
    if args.select_host and args.select_host in app.topology.hosts:
        app.topology.selected_host_id = args.select_host

    app.run(max_frames=max_frames, screenshot_path=args.screenshot_path)

    print("[SUCCESS] Application completed cleanly.")


if __name__ == "__main__":
    main()
