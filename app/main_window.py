import qtawesome as qta
from PySide6.QtCore import QSize, Qt, QThread, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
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
from app.widgets.media_audio import MediaAudio
from app.widgets.quick_launcher import QuickLauncher
from app.widgets.system_information import (
    SystemDetailsDialog,
    SystemInformation,
)
from app.widgets.system_monitor import SystemMonitor

# ============================================================
# MAIN WINDOW
# Main class responsible for the entire Control Center UI.
# ============================================================


class MainWindow(QMainWindow):

    stop_hardware_monitor = Signal()
    def __init__(self):
        # Initialize the QMainWindow parent class
        super().__init__()

        # Configure the application window
        self.setWindowTitle("Condesk")
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, True)

        # Set a flexible minimum window size.
        self.setMinimumSize(760, 480)

        # Determine the available screen space.
        screen = self.screen() or QApplication.primaryScreen()

        if screen:
            available = screen.availableGeometry()

            # Start at approximately 90% of the available screen.
            window_width = min(1440, int(available.width() * 0.90))
            window_height = min(900, int(available.height() * 0.90))

            self.resize(window_width, window_height)

        # Build the dashboard interface
        self.setup_ui()

        # Background hardware monitoring
        self.hardware_thread = QThread(self)

        self.hardware_worker = HardwareMonitorWorker()
        self.hardware_worker.moveToThread(self.hardware_thread)

        self.hardware_thread.started.connect(self.hardware_worker.start)

        self.hardware_worker.temperatures_updated.connect(
            self.update_hardware_temperatures
        )

        self.hardware_thread.finished.connect(self.hardware_worker.deleteLater)

        self.stop_hardware_monitor.connect(
            self.hardware_worker.stop,
            Qt.ConnectionType.QueuedConnection,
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
        5. Quick Launcher
        """

        dashboard = QWidget()
        dashboard.setObjectName("Dashboard")
        layout = QVBoxLayout(dashboard)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(16)

        # ----------------------------------------------------
        # SECTION 2: HEADER
        # Displays application title, subtitle and online status.
        # ----------------------------------------------------
        header = QHBoxLayout()

        title_area = QVBoxLayout()

        title = QLabel("Condesk")
        title.setObjectName("PageTitle")

        title_area.addWidget(title)

        header.addLayout(title_area)
        header.addStretch()

        # System Details Button
        self.details_button = QPushButton("System Details")
        self.details_button.setObjectName("DetailsButton")
        self.details_button.setFixedHeight(36)
        self.details_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.details_button.setIcon(qta.icon("fa5s.desktop", color="#e5e7eb"))
        self.details_button.setIconSize(QSize(18, 18))
        self.details_button.setToolTip("View hardware and system information")
        self.details_button.clicked.connect(self.show_system_details)

        header.addWidget(self.details_button)

        # ----------------------------------------------------
        # CUSTOM WINDOW CONTROLS
        # Minimize and Close buttons
        # ----------------------------------------------------

        # Custom Close Button
        base_dir = get_app_dir()
        close_icon_path = base_dir / "assets" / "icons" / "close.png"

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
        self.system_monitor = SystemMonitor()
        layout.addWidget(self.system_monitor)

        # ----------------------------------------------------
        # SECTION 4: SYSTEM INFORMATION + QUICK LAUNCHER
        # Left: System Information
        # Right: Quick Launcher
        # ----------------------------------------------------
        lower_layout = QHBoxLayout()
        lower_layout.setSpacing(16)

        left_layout = QVBoxLayout()
        left_layout.setSpacing(16)

        self.system_information = SystemInformation()
        self.media_audio = MediaAudio()

        left_layout.addWidget(self.system_information)
        left_layout.addWidget(self.media_audio)

        self.system_details_dialog = SystemDetailsDialog(self)
        self.quick_launcher = QuickLauncher()

        lower_layout.addLayout(left_layout, 1)
        lower_layout.addWidget(
            self.quick_launcher,
            1,
            Qt.AlignmentFlag.AlignTop,
        )

        layout.addLayout(lower_layout, 1)

        # Set dashboard directly as the main window's content
        self.setCentralWidget(dashboard)

    def update_hardware_temperatures(self, temperatures):
        """Update the CPU and GPU temperature displays in the System Information card.
        Parameters:
        temperatures = Dictionary containing 'cpu' and 'gpu' temperature values.
        """
        self.system_information.set_temperatures(temperatures)


    def closeEvent(self, event):
        print("[SHUTDOWN] Close event started.")

        if self.hardware_thread.isRunning():
            print("[SHUTDOWN] Stopping hardware monitor...")
            self.stop_hardware_monitor.emit()
            self.hardware_thread.quit()

            if not self.hardware_thread.wait(6000):
                print("[SHUTDOWN] Hardware monitor did not stop.")
            else:
                print("[SHUTDOWN] Hardware monitor stopped.")

        print("[SHUTDOWN] Accepting close event.")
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
                stylesheet = stylesheet.replace(f"{{{{{name}}}}}", value)

            self.setStyleSheet(stylesheet)

        except FileNotFoundError:
            print(f"Stylesheet not found: {stylesheet_path}")

    def show_system_details(self):
        """Open the system details dialog."""

        self.system_details_dialog.show()
        self.system_details_dialog.raise_()
        self.system_details_dialog.activateWindow()
