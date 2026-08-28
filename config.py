"""
Centralized application configuration.

Keeping all tunable values here makes it easy to
adjust capture resolution, overlay size, and FPS
without touching the detection logic.
"""

from pathlib import Path
import pyautogui

# Model path (best.pt) 
ROOT_DIR = Path(__file__).resolve().parent
MODEL_PATH = ROOT_DIR / "models" / "best.pt"

# Capture FPS for dxcam
FPS = 180

# Native monitor resolution
SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()

# Size of the capture region centered on screen (must be multiple of max stride 32)
BOX_WIDTH = 960
BOX_HEIGHT = int((BOX_WIDTH / SCREEN_WIDTH) * SCREEN_HEIGHT)

CENTER_X = SCREEN_WIDTH // 2
CENTER_Y = SCREEN_HEIGHT // 2

# Region format:
# (left, top, right, bottom)
REGION = (
    CENTER_X - BOX_WIDTH // 2,
    CENTER_Y - BOX_HEIGHT // 2,
    CENTER_X + BOX_WIDTH // 2,
    CENTER_Y + BOX_HEIGHT // 2,
)

# Bounding-box smoothing factor.
# Higher values = smoother movement but more latency.
SMOOTHING_ALPHA = 0.7

# Set team for teammate filtering (optional)
MY_TEAM = "NONE"  # "CT", "T", "NONE"

