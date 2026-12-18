import os
import time

import psutil
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class SystemMonitor(QWidget):
    """
    SYSTEM MONITOR

    Displays live system information:
    1. CPU usage
    2. RAM usage
    3. Disk usage
    4. Network upload and download speed
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setup_ui()

        # Store the initial network counters
        self.last_network = psutil.net_io_counters()
        self.last_update = time.monotonic()

        # Initialize CPU measurement
        psutil.cpu_percent(interval=None)

        # Refresh monitoring data every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_metrics)
        self.timer.start(1000)

        # Display initial values
        self.update_metrics()

    def setup_ui(self):
        """Create the four monitoring cards."""

        layout = QGridLayout(self)
        layout.setSpacing(14)

        self.cpu_value = self.create_metric_card(
            layout, "CPU Usage", "--%", "Processor usage", 0
        )

        self.memory_value = self.create_metric_card(
            layout, "Memory", "--%", "RAM usage", 1
        )

        self.disk_value = self.create_metric_card(
            layout, "Disk", "--%", "Storage usage", 2
        )

        # Network monitoring card
        network_card = QFrame()
        network_card.setObjectName("MetricCard")

        network_card_layout = QVBoxLayout(network_card)
        network_card_layout.setContentsMargins(18, 16, 18, 16)
        network_card_layout.setSpacing(8)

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
            font-size: 30px;
            font-weight: bold;
        """)

        self.network_download.setStyleSheet("""
            color: #ef4444;
            font-size: 30px;
            font-weight: bold;
        """)

        for label in (self.network_upload, self.network_download):
            label.setFixedWidth(160)

        network_speed_layout.addWidget(self.network_upload)
        network_speed_layout.addWidget(self.network_download)

        network_card_layout.addWidget(network_name)
        network_card_layout.addLayout(network_speed_layout)
        network_card_layout.addWidget(network_description)

        layout.addWidget(network_card, 0, 3)

    def create_metric_card(self, parent_layout, name, value, description, column):
        """Create an individual monitoring card."""

        card = QFrame()
        card.setObjectName("MetricCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 16, 18, 16)
        card_layout.setSpacing(8)

        name_label = QLabel(name)
        name_label.setObjectName("MetricName")

        value_label = QLabel(value)
        value_label.setObjectName("MetricValue")

        description_label = QLabel(description)
        description_label.setObjectName("PanelDescription")

        card_layout.addWidget(name_label)
        card_layout.addWidget(value_label)
        card_layout.addWidget(description_label)

        parent_layout.addWidget(card, 0, column)

        return value_label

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
        self.cpu_value.setText(f"{cpu:.1f}%")

        # Memory usage
        memory = psutil.virtual_memory()
        self.memory_value.setText(f"{memory.percent:.1f}%")

        # Disk usage
        drive = os.environ.get("SystemDrive", "C:") + "\\"
        disk = psutil.disk_usage(drive)
        self.disk_value.setText(f"{disk.percent:.1f}%")

        # Network speed
        current_network = psutil.net_io_counters()
        current_time = time.monotonic()

        elapsed = current_time - self.last_update

        if elapsed > 0:
            upload_speed = max(
                0,
                current_network.bytes_sent - self.last_network.bytes_sent
            ) / elapsed

            download_speed = max(
                0,
                current_network.bytes_recv - self.last_network.bytes_recv
            ) / elapsed

            upload_text = self.format_speed(upload_speed)
            download_text = self.format_speed(download_speed)

            self.network_upload.setText(f"↑ {upload_text}")
            self.network_download.setText(f"↓ {download_text}")

        self.last_network = current_network
        self.last_update = current_time
