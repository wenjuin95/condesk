import math
import os
import platform
import time

import psutil
from PySide6.QtCore import QLineF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


# ============================================================
# GAUGE WIDGET
# Draws a circular usage meter with the percentage in the
# centre.
# ============================================================
class GaugeWidget(QWidget):
    def __init__(self, description="", parent=None):
        super().__init__(parent)

        self.value = 0
        self.description = description

        self.setMinimumSize(160, 160)

    def set_value(self, value):
        self.value = max(0, min(100, value))
        self.update()

    def get_gauge_color(self, progress):
        """Return a green-to-red colour based on gauge position."""

        colors = [
            (0.0, QColor("#22C55E")),
            (0.5, QColor("#A3E635")),
            (0.7, QColor("#FACC15")),
            (0.85, QColor("#F97316")),
            (1.0, QColor("#EF4444")),
        ]

        for index in range(len(colors) - 1):
            start, start_color = colors[index]
            end, end_color = colors[index + 1]

            if start <= progress <= end:
                ratio = (progress - start) / (end - start)

                red = int(
                    start_color.red() + (end_color.red() - start_color.red()) * ratio
                )

                green = int(
                    start_color.green()
                    + (end_color.green() - start_color.green()) * ratio
                )

                blue = int(
                    start_color.blue() + (end_color.blue() - start_color.blue()) * ratio
                )

                return QColor(red, green, blue)

        return colors[-1][1]

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # ------------------------------------------------
        # GAUGE DIMENSIONS
        # ------------------------------------------------

        size = min(self.width(), self.height()) - 20

        center_x = self.width() / 2
        center_y = self.height() / 2

        radius = size / 2

        # ------------------------------------------------
        # SEGMENTED CIRCULAR RING
        # ------------------------------------------------

        total_segments = 72
        start_angle = -90
        sweep_angle = 360

        active_segments = round(total_segments * self.value / 100)

        for index in range(total_segments):
            progress = index / (total_segments - 1)

            angle = math.radians(start_angle + progress * sweep_angle)

            inner_radius = radius - 9
            outer_radius = radius

            x1 = center_x + inner_radius * math.cos(angle)
            y1 = center_y + inner_radius * math.sin(angle)

            x2 = center_x + outer_radius * math.cos(angle)
            y2 = center_y + outer_radius * math.sin(angle)

            # Determine active or inactive segment.
            if index < active_segments:
                color = self.get_gauge_color(progress)
            else:
                color = QColor("#343746")

            painter.setPen(
                QPen(color, 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.FlatCap)
            )

            painter.drawLine(QLineF(x1, y1, x2, y2))

        # ------------------------------------------------
        # CENTRE VALUE
        # ------------------------------------------------

        painter.setPen(QColor("#FFFFFF"))

        value_font = QFont()
        value_font.setPointSize(23)
        value_font.setBold(True)

        painter.setFont(value_font)

        # Position percentage above the description.
        value_rect = QRectF(0, center_y - 22, self.width(), 30)

        painter.drawText(value_rect, Qt.AlignmentFlag.AlignCenter, f"{self.value:.0f}%")

        # ------------------------------------------------
        # CENTRE DESCRIPTION
        # ------------------------------------------------

        description_font = QFont()
        description_font.setPointSize(8)

        painter.setFont(description_font)
        painter.setPen(QColor("#9CA3AF"))

        description_rect = QRectF(0, center_y + 8, self.width(), 18)

        painter.drawText(
            description_rect, Qt.AlignmentFlag.AlignCenter, self.description
        )

        painter.end()


# ============================================================
# SYSTEM MONITOR
# Displays CPU, RAM, Disk and Network usage.
# ============================================================


class SystemMonitor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setup_ui()

        self.last_network = psutil.net_io_counters()
        self.last_update = time.monotonic()

        psutil.cpu_percent(interval=None)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_metrics)
        self.timer.start(1000)

        self.update_metrics()

    def setup_ui(self):
        """Create the four monitoring cards."""

        layout = QGridLayout(self)
        layout.setSpacing(14)

        self.cpu_value = self.create_metric_card(
            layout, "CPU Usage", "Processor usage", 0
        )

        self.memory_value = self.create_metric_card(layout, "Memory", "RAM usage", 1)

        self.disk_value = self.create_metric_card(layout, "Disk", "Storage usage", 2)

        # ----------------------------------------------------
        # NETWORK CARD
        # ----------------------------------------------------

        network_card = QFrame()
        network_card.setObjectName("MetricCard")

        network_layout = QVBoxLayout(network_card)
        network_layout.setContentsMargins(18, 16, 18, 16)
        network_layout.setSpacing(8)

        network_name = QLabel("Network")
        network_name.setObjectName("MetricName")

        network_description = QLabel("Upload / Download speed")
        network_description.setObjectName("PanelDescription")

        network_speed_layout = QHBoxLayout()
        network_speed_layout.setContentsMargins(0, 0, 0, 0)
        network_speed_layout.setSpacing(2)

        self.network_upload = QLabel("↑ 0 B/s")
        self.network_download = QLabel("↓ 0 B/s")

        self.network_upload.setStyleSheet("""
            color: #22c55e;
            font-size: 22px;
            font-weight: bold;
        """)

        self.network_download.setStyleSheet("""
            color: #ef4444;
            font-size: 22px;
            font-weight: bold;
        """)

        network_speed_layout.addWidget(self.network_upload)
        network_speed_layout.addWidget(self.network_download)

        network_layout.addWidget(network_name)
        network_layout.addLayout(network_speed_layout)
        network_layout.addWidget(network_description)

        layout.addWidget(network_card, 0, 3)

    def create_metric_card(self, parent_layout, name, description, column):
        """Create an individual gauge card."""

        card = QFrame()
        card.setObjectName("MetricCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 12, 18, 12)
        card_layout.setSpacing(4)

        name_label = QLabel(name)
        name_label.setObjectName("MetricName")

        gauge = GaugeWidget(description)

        card_layout.addWidget(name_label)
        card_layout.addWidget(gauge, 1, Qt.AlignmentFlag.AlignCenter)

        parent_layout.addWidget(card, 0, column)

        return gauge

    def format_speed(self, speed):
        """Convert network speed into readable units."""

        if speed >= 1024 * 1024:
            return f"{speed / (1024 * 1024):.1f} MB/s"

        if speed >= 1024:
            return f"{speed / 1024:.1f} KB/s"

        return f"{speed:.0f} B/s"

    def update_metrics(self):
        """Refresh all monitoring values."""

        # CPU usage
        cpu = psutil.cpu_percent(interval=None)
        self.cpu_value.set_value(cpu)

        # Memory usage
        memory = psutil.virtual_memory()
        self.memory_value.set_value(memory.percent)

        # Disk usage
        if platform.system() == "Windows":
            drive = os.environ.get("SystemDrive", "C:") + "\\"
        else:
            drive = "/"
        disk = psutil.disk_usage(drive)
        self.disk_value.set_value(disk.percent)

        # Network speed
        current_network = psutil.net_io_counters()
        current_time = time.monotonic()

        elapsed = current_time - self.last_update

        if elapsed > 0:
            upload_speed = (
                max(0, current_network.bytes_sent - self.last_network.bytes_sent)
                / elapsed
            )

            download_speed = (
                max(0, current_network.bytes_recv - self.last_network.bytes_recv)
                / elapsed
            )

            self.network_upload.setText(f"↑ {self.format_speed(upload_speed)}")

            self.network_download.setText(f"↓ {self.format_speed(download_speed)}")

        self.last_network = current_network
        self.last_update = current_time
