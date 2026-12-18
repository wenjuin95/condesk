
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

# ============================================================
# SYSTEM INFORMATION
# Displays hardware temperatures, uptime and system details.
# ============================================================

class SystemInformation(QWidget):

    def __init__(self):
        super().__init__()

        self.setup_ui()

    def setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)

        # ----------------------------------------------------
        # LEFT CARD: TEMPERATURE & UPTIME
        # ----------------------------------------------------
        performance_card = self.create_card("Temperature & Uptime")
        performance_layout = performance_card.layout()

        self.cpu_temp_label = self.add_info(
            performance_layout, "CPU Temperature", "-- °C"
        )

        self.gpu_temp_label = self.add_info(
            performance_layout, "GPU Temperature", "-- °C"
        )

        self.uptime_value_label = self.add_info(
            performance_layout, "System Uptime", "--"
        )

        performance_layout.addStretch()

        # ----------------------------------------------------
        # RIGHT CARD: SYSTEM DETAILS
        # ----------------------------------------------------
        system_card = self.create_card("System Details")
        system_layout = system_card.layout()

        info_grid = QGridLayout()
        info_grid.setSpacing(16)

        from app.services.system_info import SystemInfo

        system_info = SystemInfo()
        hardware = system_info.get_hardware_info()
        details = system_info.get_system_details()

        info_items = [
            ("CPU Model", hardware["cpu"] or "Unavailable"),
            ("GPU Model", ", ".join(hardware["gpu"]) or "Unavailable"),
            ("RAM", details["ram"]),
            ("Windows Version", details["windows"]),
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

            info_grid.addLayout(
                item_layout,
                index // 2,
                index % 2
            )

        system_layout.addLayout(info_grid)
        system_layout.addStretch()

        # Add both cards
        main_layout.addWidget(performance_card, 1)
        main_layout.addWidget(system_card, 2)

    # --------------------------------------------------------
    # CARD CREATOR
    # --------------------------------------------------------
    def create_card(self, title):
        card = QFrame()
        card.setObjectName("Panel")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("PanelTitle")

        layout.addWidget(title_label)

        return card

    # --------------------------------------------------------
    # INFORMATION ITEM CREATOR
    # --------------------------------------------------------
    def add_info(self, layout, name, value):
        name_label = QLabel(name)
        name_label.setObjectName("InfoLabel")

        value_label = QLabel(value)
        value_label.setObjectName("InfoValue")

        layout.addWidget(name_label)
        layout.addWidget(value_label)

        return value_label

    # --------------------------------------------------------
    # UPDATE TEMPERATURES
    # --------------------------------------------------------
    def set_temperatures(self, temperatures):
        cpu = temperatures["cpu"]
        gpu = temperatures["gpu"]

        self.cpu_temp_label.setText(
            f"{cpu:.1f} °C" if cpu is not None else "-- °C"
        )

        self.gpu_temp_label.setText(
            f"{gpu:.1f} °C" if gpu is not None else "-- °C"
        )

    # --------------------------------------------------------
    # UPDATE SYSTEM UPTIME
    # --------------------------------------------------------
    def set_uptime(self, uptime):
        self.uptime_value_label.setText(uptime)
