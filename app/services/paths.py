import sys
from pathlib import Path


def get_app_dir():
    """Get the application directory."""

    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent

    return Path(__file__).resolve().parents[2]


def get_resource_dir():
    """
    Get the directory containing bundled application resources.
    """
    if getattr(sys, "_MEIPASS", None):
        return Path(sys._MEIPASS)

    return get_app_dir()
