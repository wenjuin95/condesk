import webbrowser
from pathlib import Path
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, QSize
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QTextEdit,
    QPushButton,
    QToolButton,
    QScrollArea,
)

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
        self.resize(1280, 850)
        self.setMinimumSize(900, 650)

        # Build the dashboard interface
        self.setup_ui()

        # Apply the dark theme and visual styling
        self.apply_styles()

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

        # ----------------------------------------------------
        # SECTION 1: MAIN SCROLL AREA
        # Allows the dashboard to scroll when the window
        # becomes smaller.
        # ----------------------------------------------------
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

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

        subtitle = QLabel("Your system at a glance")
        subtitle.setObjectName("Subtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        status = QLabel("●  System Online")
        status.setObjectName("Status")

        header.addLayout(title_area)
        header.addStretch()
        header.addWidget(status, alignment=Qt.AlignmentFlag.AlignVCenter)

        layout.addLayout(header)

        # ----------------------------------------------------
        # SECTION 3: SYSTEM MONITORING
        # Displays CPU, RAM, Disk and Network usage.
        # Values are placeholders for now.
        # ----------------------------------------------------
        layout.addWidget(self.section_title("System Monitoring"))

        metrics = QGridLayout()
        metrics.setSpacing(14)

        metric_data = [
            ("CPU Usage", "--%", "Processor usage"),
            ("Memory", "--%", "RAM usage"),
            ("Disk", "--%", "Storage usage"),
            ("Network", "--", "Network activity"),
        ]

        for index, (name, value, description) in enumerate(metric_data):
            card = self.create_metric_card(name, value, description)
            metrics.addWidget(card, 0, index)

        layout.addLayout(metrics)

        # ----------------------------------------------------
        # SECTION 4: SYSTEM INFORMATION
        # Displays CPU temperature, GPU temperature and uptime.
        # Values are placeholders for now.
        # ----------------------------------------------------
        layout.addWidget(self.section_title("System Information"))

        info_card = self.create_panel("Hardware & Performance")

        info_grid = QGridLayout()
        info_grid.setSpacing(16)

        info_items = [
            ("CPU Temperature", "-- °C"),
            ("GPU Temperature", "-- °C"),
            ("System Uptime", "--"),
        ]

        for index, (name, value) in enumerate(info_items):
            item_layout = QVBoxLayout()

            name_label = QLabel(name)
            name_label.setObjectName("InfoLabel")

            value_label = QLabel(value)
            value_label.setObjectName("InfoValue")

            item_layout.addWidget(name_label)
            item_layout.addWidget(value_label)

            info_grid.addLayout(item_layout, 0, index)

        info_card.layout().addLayout(info_grid)
        layout.addWidget(info_card)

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
        notes_card = self.create_panel("Quick Notes")

        notes_description = QLabel(
            "Keep useful information and reminders here."
        )
        notes_description.setObjectName("PanelDescription")

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Write your notes here...")
        self.notes_input.setMinimumHeight(190)

        notes_layout = notes_card.layout()
        notes_layout.addWidget(notes_description)
        notes_layout.addWidget(self.notes_input)

        # ----------------------------------------------------
        # SECTION 6: QUICK LAUNCHER
        # Displays shortcuts for websites and applications.
        # Launch functionality will be implemented later.
        # ----------------------------------------------------
        launcher_card = self.create_panel("Quick Launcher")

        launcher_description = QLabel(
            "Your favorite websites and applications."
        )
        launcher_description.setObjectName("PanelDescription")

        launcher_layout = launcher_card.layout()
        launcher_layout.addWidget(launcher_description)

        launcher_grid = QGridLayout()
        launcher_grid.setSpacing(16)

        launcher_items = [
            ("Chrome", "chrome.png", None),
            ("YouTube", "youtube.png", "https://www.youtube.com"),
            ("ChatGPT", "openai.png", "https://chat.openai.com"),
            ("GitHub", "github.png", "https://www.github.com"),
            ("Terminal", "terminal.png", None),
            ("Applications", "application.png", None),
        ]

        # Get the project's root directory
        base_dir = Path(__file__).resolve().parent.parent
        icon_dir = base_dir / "assets" / "icons"

        for index, (name, icon_file, url) in enumerate(launcher_items):

            # Create launcher button
            item = QToolButton()
            item.setObjectName("LauncherItem")
            item.setCursor(Qt.CursorShape.PointingHandCursor)

            # Load custom icon
            icon_path = icon_dir / icon_file

            if icon_path.exists():
                item.setIcon(QIcon(str(icon_path)))
            else:
                print(f"Icon not found: {icon_path}")

            # Configure icon and text position
            item.setIconSize(QSize(40, 40))
            item.setText(name)
            item.setToolButtonStyle(
                Qt.ToolButtonStyle.ToolButtonTextUnderIcon
            )

            # Set button size
            item.setFixedSize(85, 85)

            # Connect website shortcuts
            if url:
                item.clicked.connect(
                    lambda checked=False, link=url: webbrowser.open(link)
                )

            launcher_grid.addWidget(
                item,
                index // 3,
                index % 3,
            )

        launcher_layout.addLayout(launcher_grid)
        launcher_layout.addStretch()

        # Add both panels to the dashboard
        content_grid.addWidget(notes_card, 0, 0)
        content_grid.addWidget(launcher_card, 0, 1)

        layout.addLayout(content_grid)

        # ----------------------------------------------------
        # SECTION 7: FINAL DASHBOARD SETUP
        # Adds spacing at the bottom, attaches the dashboard
        # to the scroll area and sets the main window content.
        # ----------------------------------------------------
        layout.addStretch()

        # Attach dashboard content to the scroll area
        scroll.setWidget(dashboard)
        # Set the scroll area as the main window's content
        self.setCentralWidget(scroll)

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

    def create_metric_card(self, name, value, description):
        """
        METRIC CARD CREATOR

        Creates one system monitoring card.

        Parameters:
        name        = Card title (CPU Usage, Memory, etc.)
        value       = Main displayed value (--%, --)
        description = Small explanatory text
        """
        card = QFrame()
        card.setObjectName("MetricCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(8)

        name_label = QLabel(name)
        name_label.setObjectName("MetricName")

        value_label = QLabel(value)
        value_label.setObjectName("MetricValue")

        description_label = QLabel(description)
        description_label.setObjectName("PanelDescription")

        layout.addWidget(name_label)
        layout.addWidget(value_label)
        layout.addWidget(description_label)

        return card

    def create_panel(self, title):
        """
        PANEL CREATOR

        Creates a reusable container for dashboard widgets.

        Examples:
        Quick Notes
        Quick Launcher
        Hardware & Performance
        """
        panel = QFrame()
        panel.setObjectName("Panel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 18, 20, 20)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("PanelTitle")

        layout.addWidget(title_label)

        return panel

    def apply_styles(self):
        """
        THEME AND STYLING

        Controls the visual appearance of the application.

        Includes:
        - Dark background
        - Text colours
        - Card backgrounds
        - Borders and rounded corners
        - Input field styling
        - Launcher icon labels
        """
        self.setStyleSheet("""
            QWidget#Dashboard {
                background-color: #0b0f19;
            }

            QScrollArea,
            QScrollArea > QWidget > QWidget {
                background-color: #0b0f19;
                border: none;
            }

            QMainWindow {
                background-color: #0f1117;
            }

            QWidget {
                color: #e5e7eb;
                font-family: "Segoe UI";
                font-size: 13px;
            }

            QScrollArea {
                background-color: #0f1117;
                border: none;
            }

            QWidget#qt_scrollarea_viewport {
                background-color: #0f1117;
            }

            QLabel#PageTitle {
                font-size: 25px;
                font-weight: 700;
                color: #e2e8f0;
            }

            QLabel#Subtitle {
                color: #9ca3af;
                font-size: 13px;
            }

            QLabel#Status {
                color: #4ade80;
                font-weight: 600;
                padding: 8px 12px;
                background-color: #14251c;
                border-radius: 8px;
            }

            QLabel#SectionTitle {
                font-size: 17px;
                font-weight: 650;
                color: #f3f4f6;
            }

            QFrame#MetricCard,
            QFrame#Panel {
                background-color: #191d27;
                border: 1px solid #292f3d;
                border-radius: 12px;
            }

            QLabel#MetricName,
            QLabel#InfoLabel {
                color: #9ca3af;
                font-size: 13px;
                font-weight: 500;
            }

            QLabel#MetricValue {
                color: #f9fafb;
                font-size: 27px;
                font-weight: 700;
            }

            QLabel#PanelTitle {
                color: #f9fafb;
                font-size: 16px;
                font-weight: 650;
            }

            QLabel#PanelDescription {
                color: #9ca3af;
                font-size: 12px;
            }

            QLabel#InfoValue {
                color: #e5e7eb;
                font-size: 17px;
                font-weight: 600;
            }

            QTextEdit {
                background-color: #11151e;
                border: 1px solid #303747;
                border-radius: 8px;
                padding: 10px;
                color: #e5e7eb;
                selection-background-color: #365dba;
            }

            QTextEdit:focus {
                border: 1px solid #5279d8;
            }

            QPushButton#LauncherButton {
                background-color: #242b39;
                border: 1px solid #343e50;
                border-radius: 8px;
                padding: 12px;
                color: #e5e7eb;
                text-align: left;
            }

            QPushButton#LauncherButton:disabled {
                color: #8b93a3;
                background-color: #202532;
                border-color: #303747;
            }

            QLabel#LauncherLabel {
                color: #cbd5e1;
                font-size: 12px;
                font-weight: 500;
            }

            QToolButton#LauncherItem {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 10px;
                color: #cbd5e1;
                font-size: 12px;
                font-weight: 500;
                padding: 6px;
            }

            QToolButton#LauncherItem:hover {
                background-color: #242b39;
                border: 1px solid #3b4a63;
            }

            QToolButton#LauncherItem:pressed {
                background-color: #303b50;
            }
        """)
