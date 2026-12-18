import time

import psutil
from PySide6.QtCore import QSize, Qt, QThread, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.services.animations import fade_in
from app.services.hardware_monitor import HardwareMonitorWorker
from app.services.paths import get_app_dir, get_resource_dir
from app.theme import COLORS
from app.widgets.quick_launcher import QuickLauncher
from app.widgets.quick_notes import QuickNotes
from app.widgets.system_information import SystemInformation
from app.widgets.system_monitor import SystemMonitor

# ============================================================
# MAIN WINDOW
# Main class responsible for the entire Control Center UI.
# ============================================================

class MainWindow(QMainWindow):
    def __init__(self):
        # Initialize the QMainWindow parent class
        super().__init__()

        # Configure the application window
        self.setWindowTitle("Windows Control Center")
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)
        self.setMinimumSize(900, 650)

        # Build the dashboard interface
        self.setup_ui()

        # Initialize system uptime display
        self.update_system_uptime()

        # Timer to refresh uptime every 60 seconds
        self.uptime_timer = QTimer(self)
        self.uptime_timer.timeout.connect(self.update_system_uptime)
        self.uptime_timer.start(60000)

        # Background hardware monitoring
        self.hardware_thread = QThread(self)

        self.hardware_worker = HardwareMonitorWorker()
        self.hardware_worker.moveToThread(self.hardware_thread)

        self.hardware_thread.started.connect(
            self.hardware_worker.start
        )

        self.hardware_worker.temperatures_updated.connect(
            self.update_hardware_temperatures
        )

        self.hardware_thread.finished.connect(
            self.hardware_worker.deleteLater
        )

        self.hardware_thread.start()

        # Apply the dark theme and visual styling
        self.apply_styles()

        # Fade in the dashboard when the application starts
        fade_in(self, 700)

    def setup_ui(self):
        """
        DASHBOARD BUILDER

        Creates and arranges all dashboard sections:

        1. Header
        2. System Monitoring
        3. System Information
        4. Quick Notes
        5. Quick Launcher
        """

        dashboard = QWidget()
        dashboard.setObjectName("Dashboard")
        layout = QVBoxLayout(dashboard)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(22)

        # ----------------------------------------------------
        # SECTION 2: HEADER
        # Displays application title, subtitle and online status.
        # ----------------------------------------------------
        header = QHBoxLayout()

        title_area = QVBoxLayout()

        title = QLabel("Windows Control Center")
        title.setObjectName("PageTitle")

        title_area.addWidget(title)

        status = QLabel("●  System Online")
        status.setObjectName("Status")

        header.addLayout(title_area)
        header.addStretch()

        # System status
        header.addWidget(
            status,
            alignment=Qt.AlignmentFlag.AlignVCenter
        )

        # ----------------------------------------------------
        # CUSTOM WINDOW CONTROLS
        # Minimize and Close buttons
        # ----------------------------------------------------

        # Custom Close Button
        base_dir = get_app_dir()
        close_icon_path = base_dir / "assets" / "icons" / "close.png"

        # Load close icon
        close_icon = QIcon(str(close_icon_path))

        self.close_button = QPushButton()
        self.close_button.setObjectName("CloseButton")
        self.close_button.setFixedSize(34, 34)
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.setToolTip("Close application")

        if close_icon_path.exists():
            close_icon = QIcon(str(close_icon_path))
            self.close_button.setIcon(close_icon)
            self.close_button.setIconSize(QSize(20, 20))
        else:
            print(f"Close icon not found: {close_icon_path}")

        self.close_button.clicked.connect(self.close)

        header.addWidget(self.close_button)

        layout.addLayout(header)

        # ----------------------------------------------------
        # SECTION 3: SYSTEM MONITORING
        # Displays CPU, RAM, Disk and Network usage.
        # Values are placeholders for now.
        # ----------------------------------------------------
        layout.addWidget(self.section_title("System Monitoring"))

        self.system_monitor = SystemMonitor()
        layout.addWidget(self.system_monitor)

        # ----------------------------------------------------
        # SECTION 4: SYSTEM INFORMATION
        # Displays CPU temperature, GPU temperature and uptime.
        # Values are placeholders for now.
        # ----------------------------------------------------
        layout.addWidget(self.section_title("System Information"))

        self.system_information = SystemInformation()
        layout.addWidget(self.system_information)

        # ----------------------------------------------------
        # SECTION 5 & 6: QUICK NOTES AND QUICK LAUNCHER
        # Creates a two-column layout for both panels.
        # ----------------------------------------------------
        content_grid = QGridLayout()
        content_grid.setSpacing(16)

        # ----------------------------------------------------
        # SECTION 5: QUICK NOTES
        # Provides a text area for personal notes.
        # Saving notes will be implemented later.
        # ----------------------------------------------------
        self.quick_notes = QuickNotes()

        # ----------------------------------------------------
        # SECTION 6: QUICK LAUNCHER
        # Displays shortcuts for websites and applications.
        # Launch functionality will be implemented later.
        # ----------------------------------------------------
        self.quick_launcher = QuickLauncher()

        # Add both panels to the dashboard
        content_grid.addWidget(self.quick_notes, 0, 0)
        content_grid.addWidget(self.quick_launcher, 0, 1, alignment=Qt.AlignmentFlag.AlignTop)

        content_grid.setColumnStretch(0, 3)
        content_grid.setColumnStretch(1, 2)

        layout.addLayout(content_grid)

        # ----------------------------------------------------
        # SECTION 7: FINAL DASHBOARD SETUP
        # Adds spacing at the bottom, attaches the dashboard
        # to the scroll area and sets the main window content.
        # ----------------------------------------------------
        layout.addStretch()

        # Set dashboard directly as the main window's content
        self.setCentralWidget(dashboard)

    def update_system_uptime(self):
        """
        Calculate and display how long Windows
        has been running since its last boot.
        """

        uptime_seconds = int(time.time() - psutil.boot_time())

        days, remainder = divmod(uptime_seconds, 86400)
        hours, remainder = divmod(remainder, 3600)
        minutes, _ = divmod(remainder, 60)

        self.system_information.set_uptime(
            f"{days}d {hours}h {minutes}m"
        )

    def update_hardware_temperatures(self, temperatures):
        """ Update the CPU and GPU temperature displays in the System Information card.
        Parameters:
        temperatures = Dictionary containing 'cpu' and 'gpu' temperature values.
        """
        self.system_information.set_temperatures(temperatures)


    def closeEvent(self, event):
        """
        Ensure that any unsaved notes are saved before closing the application.
        """

        # Save pending Quick Notes changes.
        self.quick_notes.save_pending()

        # Stop background hardware monitoring.
        if self.hardware_thread.isRunning():
            self.hardware_thread.quit()
            self.hardware_thread.wait()

        event.accept()

    def section_title(self, text):
        """
        SECTION TITLE

        Creates a heading for a dashboard section.

        Example:
        System Monitoring
        System Information
        """
        label = QLabel(text)
        label.setObjectName("SectionTitle")
        return label

    def apply_styles(self):
        """Load and apply the application stylesheet."""

        stylesheet_path = get_resource_dir() / "app" / "styles.qss"

        try:
            with open(stylesheet_path, "r", encoding="utf-8") as file:
                stylesheet = file.read()

            # Replace theme placeholders with actual colours
            for name, value in COLORS.items():
                stylesheet = stylesheet.replace(
                    f"{{{{{name}}}}}",
                    value
                )

            self.setStyleSheet(stylesheet)

        except FileNotFoundError:
            print(f"Stylesheet not found: {stylesheet_path}")
