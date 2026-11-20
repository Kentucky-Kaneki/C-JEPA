"""
Model inference adapter and checkpoint verification interface for Cyber-JEPA CAGE 4.
Provides a clean bridge between pretrained PyTorch JEPA checkpoints and visualization.
Honesty-first: detects checkpoint absence and falls back to illustrative profile.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import numpy as np
import torch

from cyber_jepa_viz.config import RESEARCH_PARAMS


@dataclass
class CheckpointStatus:
    """Diagnostic status of local PyTorch checkpoints and model availability."""
    scale_25_path: Path
    scale_100_path: Path
    calibration_path: Path
    scale_25_exists: bool
    scale_100_exists: bool
    calibration_exists: bool
    is_live_inference_available: bool
    mode_label: str
    reason: str


class ModelInferenceAdapter:
    """
    Adapter for Cyber-JEPA model inference.
    If checkpoints are present, loads neural network encoders and performs inference.
    If checkpoints are absent (as in git checkout where weights are ignored),
    reports absence honestly and disables live model inference.
    """

    def __init__(
        self,
        scale_25_path: str | Path = "experiments/phase6b/scale_25_flat/best.pt",
        scale_100_path: str | Path = "experiments/phase6b/scale_100_flat/best.pt",
        calibration_path: str | Path = "experiments/cage_eval/cage4_calibration.pt",
        device: str = "cpu",
    ):
        self.scale_25_path = Path(scale_25_path)
        self.scale_100_path = Path(scale_100_path)
        self.calibration_path = Path(calibration_path)
        self.device = torch.device(device)

        self.status = self.check_availability()
        self.models: dict[str, Any] = {}
        self.calibration_data: dict[str, Any] = {}

    def check_availability(self) -> CheckpointStatus:
        """Inspect disk to determine if compatible CAGE 4 checkpoints exist."""
        s25 = self.scale_25_path.exists()
        s100 = self.scale_100_path.exists()
        cal = self.calibration_path.exists()
        available = (s25 and s100)

        if available:
            mode_label = "LIVE NEURAL NETWORK INFERENCE"
            reason = "Pretrained scale_25 and scale_100 weights verified on disk."
        else:
            mode_label = "ILLUSTRATIVE PHASE-SPACE PROFILE — NOT TRAINED-MODEL INFERENCE"
            missing = []
            if not s25:
                missing.append(str(self.scale_25_path))
            if not s100:
                missing.append(str(self.scale_100_path))
            if not cal:
                missing.append(str(self.calibration_path))
            reason = f"Checkpoints absent locally ({', '.join(missing)}). Standard research repo excludes *.pt weights."

        return CheckpointStatus(
            scale_25_path=self.scale_25_path,
            scale_100_path=self.scale_100_path,
            calibration_path=self.calibration_path,
            scale_25_exists=s25,
            scale_100_exists=s100,
            calibration_exists=cal,
            is_live_inference_available=available,
            mode_label=mode_label,
            reason=reason,
        )

    def is_available(self) -> bool:
        """Whether live neural network inference is verified and operational."""
        return self.status.is_live_inference_available
