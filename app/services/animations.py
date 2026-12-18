# ============================================================
# ANIMATION SERVICE
# Reusable animations for Windows Control Center.
# ============================================================

from PySide6.QtCore import QEasingCurve, QPropertyAnimation
from PySide6.QtWidgets import QWidget


def fade_in(widget: QWidget, duration: int = 700):
    """
    Gradually fade a widget into view.

    Args:
        widget: Widget to animate.
        duration: Animation duration in milliseconds.
    """

    animation = QPropertyAnimation(widget, b"windowOpacity")
    animation.setDuration(duration)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    animation.start()

    # Keep a reference so Python does not destroy the animation.
    widget._fade_animation = animation

    return animation
