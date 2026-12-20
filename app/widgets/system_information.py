from PySide6.QtWidgets import (
    QApplication,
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

# ============================================================
# SYSTEM INFORMATION
# Displays hardware temperatures and system details.
# ============================================================


class SystemInformation(QWidget):
    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):
        # ----------------------------------------------------
        # DETECT AVAILABLE SCREEN SPACE
        # ----------------------------------------------------
        screen = QApplication.primaryScreen()

        screen_height = (
            screen.availableGeometry().height() if screen is not None else 1080
        )

        compact_vertical = screen_height <= 300

        print(f"Available screen height: {screen_height}")
        print(f"Compact layout enabled: {compact_vertical}")

        # Main vertical layout:
        # Temperature card on top, system details below.
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10 if compact_vertical else 16)

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        # ----------------------------------------------------
        # TOP CARD: TEMPERATURE
        # ----------------------------------------------------
        performance_card = QFrame()
        performance_card.setObjectName("Panel")

        performance_layout = QVBoxLayout(performance_card)
        performance_layout.setContentsMargins(
            20, 12 if compact_vertical else 18, 20, 12 if compact_vertical else 20
        )
        performance_layout.setSpacing(8 if compact_vertical else 12)

        # CPU temperature meter
        self.cpu_temp_bar, self.cpu_temp_label = self.add_temperature_meter(
            performance_layout, "CPU Temperature", compact_vertical
        )

        # GPU temperature meter
        self.gpu_temp_bar, self.gpu_temp_label = self.add_temperature_meter(
            performance_layout, "GPU Temperature", compact_vertical
        )

        # ----------------------------------------------------
        # BOTTOM CARD: SYSTEM DETAILS
        # ----------------------------------------------------
        system_card = QFrame()
        system_card.setObjectName("Panel")

        system_layout = QVBoxLayout(system_card)
        system_layout.setContentsMargins(
            20, 12 if compact_vertical else 18, 20, 12 if compact_vertical else 20
        )
        system_layout.setSpacing(8 if compact_vertical else 12)

        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(24)
        info_grid.setVerticalSpacing(10 if compact_vertical else 18)

        # Give both columns equal space.
        info_grid.setColumnStretch(0, 1)
        info_grid.setColumnStretch(1, 1)

        system_info = SystemInfo()
        hardware = system_info.get_hardware_info()
        details = system_info.get_system_details()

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
            name_label.setWordWrap(True)

            value_label = QLabel(value)
            value_label.setObjectName("InfoValue")
            value_label.setWordWrap(True)
            value_label.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Minimum,
            )

            item_layout.addWidget(name_label)
            item_layout.addWidget(value_label)

            info_grid.addLayout(item_layout, index // 2, index % 2)

        system_layout.addLayout(info_grid)

        # Add both cards vertically.
        main_layout.addWidget(performance_card)
        main_layout.addWidget(system_card)

    def add_temperature_meter(self, layout, name, compact_vertical):
        """Create a horizontal temperature meter with a numeric value."""

        container = QWidget()
        meter_layout = QVBoxLayout(container)
        meter_layout.setContentsMargins(0, 0, 0, 0)
        meter_layout.setSpacing(5 if compact_vertical else 7)

        # Temperature name and value.
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)

        name_label = QLabel(name)
        name_label.setObjectName("InfoLabel")

        value_label = QLabel("-- °C")
        value_label.setObjectName("InfoValue")

        header.addWidget(name_label)
        header.addStretch()
        header.addWidget(value_label)

        # Horizontal temperature bar.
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

        # Use 100°C as the full meter scale.
        bar.setValue(max(0, min(100, round(temperature))))

        label.setText(f"{temperature:.1f} °C")

        # Change colour according to temperature.
        if temperature < 60:
            color = "#22c55e"  # Green
        elif temperature < 75:
            color = "#eab308"  # Yellow
        elif temperature < 85:
            color = "#f97316"  # Orange
        else:
            color = "#ef4444"  # Red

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

    # --------------------------------------------------------
    # UPDATE TEMPERATURES
    # --------------------------------------------------------
    def set_temperatures(self, temperatures):
        """Update CPU and GPU temperature meters."""

        self.update_temperature_meter(
            self.cpu_temp_bar, self.cpu_temp_label, temperatures["cpu"]
        )

        self.update_temperature_meter(
            self.gpu_temp_bar, self.gpu_temp_label, temperatures["gpu"]
        )
