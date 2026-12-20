import os
import platform

from PySide6.QtCore import QEasingCurve, QPropertyAnimation
from PySide6.QtWidgets import QWidget


def fade_in(widget: QWidget, duration: int = 700):
    """Fade in a widget where window opacity is supported."""

    # WSLg does not reliably support window opacity animations.
    is_wsl = (
        bool(os.environ.get("WSL_DISTRO_NAME"))
        or "microsoft" in platform.release().lower()
    )

    if is_wsl:
        return None

    animation = QPropertyAnimation(widget, b"windowOpacity")
    animation.setDuration(duration)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    animation.start()

    widget._fade_animation = animation

    return animation
