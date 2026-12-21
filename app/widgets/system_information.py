
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from app.services.system_info import SystemInfo


class SystemInformation(QWidget):
    """Dashboard temperature card."""

    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        screen = QApplication.primaryScreen()
        screen_height = (
            screen.availableGeometry().height() if screen is not None else 1080
        )
        compact_vertical = screen_height <= 300

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10 if compact_vertical else 16)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum,
        )

        performance_card = QFrame()
        performance_card.setObjectName("Panel")

        performance_layout = QVBoxLayout(performance_card)
        performance_layout.setContentsMargins(
            20, 12 if compact_vertical else 18,
            20, 12 if compact_vertical else 20
        )
        performance_layout.setSpacing(8 if compact_vertical else 12)

        self.cpu_temp_bar, self.cpu_temp_label = self.add_temperature_meter(
            performance_layout, "CPU Temperature", compact_vertical
        )

        self.gpu_temp_bar, self.gpu_temp_label = self.add_temperature_meter(
            performance_layout, "GPU Temperature", compact_vertical
        )

        main_layout.addWidget(performance_card)

    def add_temperature_meter(self, layout, name, compact_vertical):
        """Create a horizontal temperature meter with a numeric value."""

        container = QWidget()
        meter_layout = QVBoxLayout(container)
        meter_layout.setContentsMargins(0, 0, 0, 0)
        meter_layout.setSpacing(5 if compact_vertical else 7)

        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)

        name_label = QLabel(name)
        name_label.setObjectName("InfoLabel")

        value_label = QLabel("-- °C")
        value_label.setObjectName("InfoValue")

        header.addWidget(name_label)
        header.addStretch()
        header.addWidget(value_label)

        temperature_bar = QProgressBar()
        temperature_bar.setRange(0, 100)
        temperature_bar.setValue(0)
        temperature_bar.setTextVisible(False)
        temperature_bar.setFixedHeight(9)

        temperature_bar.setStyleSheet("""
            QProgressBar {
                background-color: #343746;
                border: none;
                border-radius: 4px;
            }

            QProgressBar::chunk {
                background-color: #22c55e;
                border-radius: 4px;
            }
        """)

        meter_layout.addLayout(header)
        meter_layout.addWidget(temperature_bar)
        layout.addWidget(container)

        return temperature_bar, value_label

    def update_temperature_meter(self, bar, label, temperature):
        """Update temperature value and bar colour."""

        if temperature is None:
            label.setText("N/A")
            bar.setValue(0)
            return

        bar.setValue(max(0, min(100, round(temperature))))
        label.setText(f"{temperature:.1f} °C")

        if temperature < 60:
            color = "#22c55e"
        elif temperature < 75:
            color = "#eab308"
        elif temperature < 85:
            color = "#f97316"
        else:
            color = "#ef4444"

        bar.setStyleSheet(f"""
            QProgressBar {{
                background-color: #343746;
                border: none;
                border-radius: 4px;
            }}

            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 4px;
            }}
        """)

    def set_temperatures(self, temperatures):
        """Update CPU and GPU temperature meters."""

        self.update_temperature_meter(
            self.cpu_temp_bar, self.cpu_temp_label, temperatures["cpu"]
        )

        self.update_temperature_meter(
            self.gpu_temp_bar, self.gpu_temp_label, temperatures["gpu"]
        )


class SystemDetailsDialog(QDialog):
    """Dialog displaying hardware and operating system information."""

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("System Details")
        self.setMinimumSize(480, 300)

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(18)

        #title = QLabel("System Details")
        #title.setObjectName("PageTitle")
        #main_layout.addWidget(title)

        system_info = SystemInfo()
        hardware = system_info.get_hardware_info()
        details = system_info.get_system_details()

        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(24)
        info_grid.setVerticalSpacing(18)
        info_grid.setColumnStretch(0, 1)
        info_grid.setColumnStretch(1, 1)

        info_items = [
            ("CPU Model", hardware["cpu"] or "Unavailable"),
            ("GPU Model", ", ".join(hardware["gpu"]) or "Unavailable"),
            ("RAM", details["ram"]),
            ("Operating System", details["windows"]),
            ("Architecture", details["architecture"]),
        ]

        for index, (name, value) in enumerate(info_items):
            item_layout = QVBoxLayout()

            name_label = QLabel(name)
            name_label.setObjectName("InfoLabel")

            value_label = QLabel(value)
            value_label.setObjectName("InfoValue")
            value_label.setWordWrap(True)

            item_layout.addWidget(name_label)
            item_layout.addWidget(value_label)

            info_grid.addLayout(item_layout, index // 2, index % 2)

        main_layout.addLayout(info_grid)
