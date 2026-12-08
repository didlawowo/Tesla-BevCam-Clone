"""BevTesla: calibrated 1-8 camera splat reconstruction in Rerun."""

from pathlib import Path

# Repository root. models/, configs/ and rerun_live_web/ live there, outside the
# package, and are addressed relative to it rather than to the current directory.
REPO_ROOT = Path(__file__).resolve().parents[2]
