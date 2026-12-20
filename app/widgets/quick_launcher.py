import json
import platform
import shutil
import subprocess
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import (
    Property,
    QEasingCurve,
    QEvent,
    QParallelAnimationGroup,
    QPoint,
    QPropertyAnimation,
    QSize,
    Qt,
    QTimer,
)
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from app.services.paths import get_app_dir
from app.theme import COLORS


# ============================================================
# VALIDATE APPLICATION TARGET
# Checks whether a launcher target is a valid file or command.
# ============================================================
def is_valid_app_target(target):
    """Check whether an application path or command is valid."""

    if Path(target).is_file() or shutil.which(target):
        return True

    # Preserve support for Windows executable commands.
    if platform.system() == "Windows":
        return (
            len(Path(target).parts) == 1
            and target.lower().endswith(".exe")
        )

    return False

# ============================================================
# ANIMATED LAUNCHER BUTTON
# Provides smooth hover highlight animation.
# ============================================================
class AnimatedLauncherButton(QToolButton):
    def __init__(self):
        super().__init__()

        self._hover_progress = 0.0

        # Hover animation
        self.hover_animation = QPropertyAnimation(
            self,
            b"hoverProgress",
            self,
        )

        self.hover_animation.setDuration(180)
        self.hover_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

    # --------------------------------------------------------
    # ANIMATION PROPERTY
    # Controls the hover animation progress from 0 to 1.
    # --------------------------------------------------------
    @Property(float)
    def hoverProgress(self):
        return self._hover_progress

    @hoverProgress.setter
    def hoverProgress(self, value):
        self._hover_progress = value
        self.update()

    # --------------------------------------------------------
    # START HOVER ANIMATION
    # --------------------------------------------------------
    def start_hover_animation(self, value):
        self.hover_animation.stop()

        self.hover_animation.setStartValue(self._hover_progress)

        self.hover_animation.setEndValue(value)
        self.hover_animation.start()

    def enterEvent(self, event):
        self.start_hover_animation(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.start_hover_animation(0.0)
        super().leaveEvent(event)

    # --------------------------------------------------------
    # DRAW ANIMATED BACKGROUND AND BORDER
    # --------------------------------------------------------
    def paintEvent(self, event):
        progress = self._hover_progress
        press_boost = 0.25 if self.isDown() else 0.0

        background = self.interpolate_color(
            COLORS["launcher_tile"],
            COLORS["launcher_hover_background"],
            min(1.0, progress + press_boost),
        )
        pressed_tint = QColor(COLORS["launcher_pressed"])
        if self.isDown():
            background = self.interpolate_color(background, pressed_tint, 0.35)

        border = self.interpolate_color(
            COLORS["border"],
            COLORS["launcher_hover_border"],
            progress,
        )

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)
        radius = 12

        # Base tile
        painter.setPen(QPen(border, 1))
        painter.setBrush(background)
        painter.drawRoundedRect(rect, radius, radius)

        # Soft teal radial glow on hover (matches the "Banca" tile)
        if progress > 0.01:
            glow_color = QColor(COLORS["launcher_hover_border"])
            glow_color.setAlpha(int(75 * progress))

            center = rect.center()
            # Slightly above center so the glow pools behind the icon
            center.setY(center.y() - int(rect.height() * 0.12))

            grad = QRadialGradient(center, rect.width() * 0.65)
            grad.setColorAt(0.0, glow_color)
            grad.setColorAt(1.0, QColor(0, 0, 0, 0))

            painter.save()
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(grad)
            painter.drawRoundedRect(rect, radius, radius)
            painter.restore()

        painter.end()

        # Let QToolButton draw icon + text, with hover-brightened label
        super().paintEvent(event)

    # --------------------------------------------------------
    # COLOUR INTERPOLATION
    # Gradually blends between two colours.
    # --------------------------------------------------------
    @staticmethod
    def interpolate_color(start, end, progress):

        start_color = QColor(start)
        end_color = QColor(end)

        return QColor(
            round(start_color.red() + (end_color.red() - start_color.red()) * progress),
            round(
                start_color.green()
                + (end_color.green() - start_color.green()) * progress
            ),
            round(
                start_color.blue() + (end_color.blue() - start_color.blue()) * progress
            ),
            round(
                start_color.alpha()
                + (end_color.alpha() - start_color.alpha()) * progress
            ),
        )


# ============================================================
# ADD SHORTCUT DIALOG
# Collects information for a new launcher shortcut.
# ============================================================
class AddShortcutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Add Shortcut")
        self.setFixedWidth(420)

        # Store the selected icon path
        self.icon_path = ""

        # Main dialog layout
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)

        # Form layout
        form_layout = QFormLayout()
        form_layout.setSpacing(12)

        # Shortcut name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Spotify")

        form_layout.addRow("Name:", self.name_input)

        # Shortcut type
        self.type_input = QComboBox()
        self.type_input.addItems(
            [
                "Application",
                "Website",
            ]
        )

        form_layout.addRow("Type:", self.type_input)

        # Application path or website URL
        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("Application path or website URL")

        form_layout.addRow("Target:", self.target_input)

        # Icon selection
        icon_layout = QHBoxLayout()

        self.icon_input = QLineEdit()
        self.icon_input.setPlaceholderText("No icon selected")
        self.icon_input.setReadOnly(True)

        browse_button = QPushButton("Browse")
        browse_button.clicked.connect(self.browse_icon)

        icon_layout.addWidget(self.icon_input)
        icon_layout.addWidget(browse_button)

        form_layout.addRow("Icon:", icon_layout)

        main_layout.addLayout(form_layout)

        # Dialog buttons
        self.dialog_buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        self.dialog_buttons.accepted.connect(self.accept)
        self.dialog_buttons.rejected.connect(self.reject)

        main_layout.addWidget(self.dialog_buttons)

    # --------------------------------------------------------
    # SELECT CUSTOM ICON
    # Allows the user to choose a PNG or other image file.
    # --------------------------------------------------------
    def browse_icon(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Shortcut Icon",
            "",
            "Images (*.png *.jpg *.jpeg *.ico *.svg)",
        )

        if file_path:
            self.icon_path = file_path
            self.icon_input.setText(Path(file_path).name)

    # --------------------------------------------------------
    # GET SHORTCUT INFORMATION
    # Returns the values entered in the dialog.
    # --------------------------------------------------------
    def get_shortcut_data(self):

        return {
            "name": self.name_input.text().strip(),
            "type": (
                "app" if self.type_input.currentText() == "Application" else "website"
            ),
            "target": self.target_input.text().strip(),
            # Use the default icon when no icon is selected
            "icon_path": (
                self.icon_path
                if self.icon_path
                else str(get_app_dir() / "assets" / "icons" / "default.png")
            ),
        }


# ============================================================
# LAUNCHER ITEM WIDGET
# Wraps a launcher button and delete button for each shortcut.
# ============================================================
class LauncherItemWidget(QWidget):
    def __init__(self, launcher, parent=None):
        super().__init__(parent)

        self.launcher = launcher

        # Main layout for the shortcut tile
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # Shortcut button
        self.launcher_button = AnimatedLauncherButton()
        self.launcher_button.setObjectName("LauncherItem")
        self.launcher_button.setCursor(Qt.CursorShape.PointingHandCursor)

        self.layout.addWidget(self.launcher_button)


# ============================================================
# QUICK LAUNCHER
# Displays shortcuts for websites and applications.
# ============================================================
class QuickLauncher(QWidget):
    def __init__(self):
        super().__init__()

        # --------------------------------------------------------
        # SWIPE NAVIGATION VARIABLES
        # --------------------------------------------------------
        self.drag_start_x = None
        self.swipe_active = False
        # Keep a reference to the page transition animation
        self.page_animation = None

        self.columns = 5
        self.rows_per_page = 1

        self.setup_ui()

    # --------------------------------------------------------
    # LOAD LAUNCHER CONFIGURATION
    # Loads personal shortcuts or creates them from the example.
    # --------------------------------------------------------
    def load_launcher_config(self):

        # Locate the application directory
        base_dir = get_app_dir()

        # Locate personal and example configuration files
        config_dir = base_dir / "config"
        config_path = config_dir / "launcher.json"
        example_path = config_dir / "launcher.example.json"

        try:
            # Ensure the configuration directory exists
            config_dir.mkdir(parents=True, exist_ok=True)

            # Create personal configuration on first launch
            if not config_path.exists():
                if not example_path.is_file():
                    print("Launcher example configuration not found.")
                    return []

                shutil.copy2(example_path, config_path)

                print("Created personal launcher configuration.")

            # Load personal launcher configuration
            with open(config_path, "r", encoding="utf-8") as file:
                launcher_items = json.load(file)

            # Legacy configuration using command
            for launcher in launcher_items:
                if "command" in launcher and "target" not in launcher:
                    launcher["target"] = launcher["command"]

            return launcher_items

        except (OSError, json.JSONDecodeError) as error:
            print(f"Unable to load launcher configuration: {error}")
            return []

    # --------------------------------------------------------
    # VALIDATE LAUNCHER CONFIGURATION
    # Checks whether each launcher has valid settings.
    # --------------------------------------------------------
    def validate_launcher(self, launcher):

        name = launcher.get("name")
        icon = launcher.get("icon")
        item_type = launcher.get("type")
        target = launcher.get("target")

        # Check required fields
        if not name or not icon or not item_type or not target:
            print(f"Invalid launcher configuration: {name or 'Unknown'}")
            return False

        # Check whether the icon file exists
        base_dir = get_app_dir()
        icon_path = base_dir / "assets" / "icons" / icon

        if not icon_path.is_file():
            print(f"Icon not found for {name}: {icon_path}")
            return False

        # Validate website URL
        if item_type == "website":
            parsed_url = urlparse(target)

            if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
                print(f"Invalid website URL for {name}: {target}")
                return False

        # Validate application path or command
        elif item_type == "app":
            if not is_valid_app_target(target):
                print(f"Application path may be invalid for {name}: {target}")
                return False

        else:
            print(f"Unknown launcher type for {name}: {item_type}")
            return False

        return True

    def resizeEvent(self, event):
        """Recalculate the number of launcher rows when resized."""

        super().resizeEvent(event)

        # Wait until Qt has updated the page stack dimensions.
        QTimer.singleShot(0, self.refresh_grid_for_size)

    def refresh_grid_for_size(self):
        """Adjust launcher rows according to shortcut count and screen size."""

        if not hasattr(self, "page_stack"):
            return

        launcher_items = self.load_launcher_config()

        valid_items = [
            launcher for launcher in launcher_items if self.validate_launcher(launcher)
        ]

        total_rows = max(
            1,
            (len(valid_items) + self.columns - 1) // self.columns,
        )

        # Allow more rows on taller windows, up to five.
        available_height = self.window().height()

        max_rows = max(
            1,
            min(5, (available_height - 400) // 105),
        )

        new_rows = min(total_rows, max_rows)

        if new_rows != self.rows_per_page:
            self.rows_per_page = new_rows
            self.build_launcher_pages()

    # --------------------------------------------------------
    # BUILD QUICK LAUNCHER UI
    # --------------------------------------------------------
    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setObjectName("Panel")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 20)
        card_layout.setSpacing(12)

        # ----------------------------------------------------
        # QUICK LAUNCHER HEADER
        # Title + Add Shortcut button.
        # ----------------------------------------------------
        header_layout = QHBoxLayout()

        base_dir = get_app_dir()
        trach_icon_path = base_dir / "assets" / "icons" / "trash.png"

        self.delete_shortcut_button = QPushButton("Delete Widget")
        if trach_icon_path.exists():
            trash_icon = QIcon(str(trach_icon_path))
            self.delete_shortcut_button.setIcon(trash_icon)
            self.delete_shortcut_button.setIconSize(QSize(15, 15))
        else:
            print(f"Trash icon not found: {trach_icon_path}")
        self.delete_shortcut_button.setObjectName("AddShortcutButton")
        self.delete_shortcut_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_shortcut_button.clicked.connect(self.select_shortcut_to_delete)

        self.add_shortcut_button = QPushButton("+ Add Widget")
        self.add_shortcut_button.setObjectName("AddShortcutButton")
        self.add_shortcut_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_shortcut_button.clicked.connect(self.add_shortcut)

        header_layout.addStretch()
        header_layout.addWidget(self.delete_shortcut_button)
        header_layout.addWidget(self.add_shortcut_button)

        card_layout.addLayout(header_layout)

        # Build the launcher pages
        self.build_launcher_pages()

        # ----------------------------------------------------
        # PAGE NAVIGATION
        # Left button + launcher pages + right button.
        # ----------------------------------------------------
        navigation_layout = QHBoxLayout()
        navigation_layout.setSpacing(10)

        # Previous page button
        self.previous_button = QToolButton()
        self.previous_button.setText("‹")
        self.previous_button.setObjectName("LauncherNavButton")
        self.previous_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.previous_button.setFixedSize(36, 60)
        self.previous_button.clicked.connect(lambda: self.change_page(-1))

        # Next page button
        self.next_button = QToolButton()
        self.next_button.setText("›")
        self.next_button.setObjectName("LauncherNavButton")
        self.next_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.next_button.setFixedSize(36, 60)
        self.next_button.clicked.connect(lambda: self.change_page(1))

        # Listen for mouse-wheel scrolling over the page area
        self.page_stack.installEventFilter(self)

        navigation_layout.addWidget(self.previous_button)
        navigation_layout.addWidget(self.page_stack, 1)
        navigation_layout.addWidget(self.next_button)

        card_layout.addLayout(navigation_layout)

        self.update_navigation_buttons()

        main_layout.addWidget(card, 1)

    # --------------------------------------------------------
    # DETECT MOUSE SWIPES
    # Handles horizontal dragging on launcher pages.
    # --------------------------------------------------------
    def eventFilter(self, watched, event):
        # ----------------------------------------------------
        # MOUSE WHEEL NAVIGATION
        # Scroll down = next page.
        # Scroll up = previous page.
        # ----------------------------------------------------
        if event.type() == QEvent.Type.Wheel:
            wheel_direction = event.angleDelta().y()

            if wheel_direction < 0:
                self.change_page(1)

            elif wheel_direction > 0:
                self.change_page(-1)

            event.accept()
            return True

        # Detect left mouse button press
        if event.type() == QEvent.Type.MouseButtonPress:
            if event.button() == Qt.MouseButton.LeftButton:
                self.drag_start_x = event.globalPosition().x()
                self.swipe_active = False

        # Detect horizontal mouse movement
        elif (
            event.type() == QEvent.Type.MouseMove
            and self.drag_start_x is not None
            and event.buttons() & Qt.MouseButton.LeftButton
        ):
            current_x = event.globalPosition().x()
            distance = current_x - self.drag_start_x

            # Start swipe when movement exceeds 15 pixels
            if abs(distance) > 15:
                self.swipe_active = True

            # Prevent launcher button clicks during dragging
            if self.swipe_active:
                return True

        # Detect mouse release
        elif (
            event.type() == QEvent.Type.MouseButtonRelease
            and event.button() == Qt.MouseButton.LeftButton
            and self.drag_start_x is not None
        ):
            distance = event.globalPosition().x() - self.drag_start_x

            if self.swipe_active:
                # Drag left: next page
                if distance < -60:
                    self.change_page(1)

                # Drag right: previous page
                elif distance > 60:
                    self.change_page(-1)

                self.drag_start_x = None
                self.swipe_active = False

                return True

            self.drag_start_x = None
            self.swipe_active = False

        return super().eventFilter(watched, event)

    # --------------------------------------------------------
    # BUILD / REBUILD LAUNCHER PAGES
    # Creates launcher buttons and distributes them into pages.
    # Can be called again whenever the launcher configuration changes.
    # --------------------------------------------------------
    def build_launcher_pages(self):

        # Load and validate the latest launcher configuration
        launcher_items = self.load_launcher_config()

        valid_items = [
            launcher for launcher in launcher_items if self.validate_launcher(launcher)
        ]

        # Locate custom icon directory
        base_dir = get_app_dir()
        icon_dir = base_dir / "assets" / "icons"

        # Create the page container only once
        if not hasattr(self, "page_stack"):
            self.page_stack = QStackedWidget()
            self.page_stack.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Expanding,
            )
            self.page_stack.setMinimumHeight(120)

        # Remove old pages when rebuilding
        while self.page_stack.count() > 0:
            old_page = self.page_stack.widget(0)
            self.page_stack.removeWidget(old_page)
            old_page.deleteLater()

        # calculate how many shortcuts fit on each page
        items_per_page = self.columns * self.rows_per_page

        # Set the page height according to the number of rows.
        self.page_stack.setFixedHeight(self.rows_per_page * 110 + 20)

        page_count = max(
            1,
            (len(valid_items) + items_per_page - 1) // items_per_page,
        )

        # Create launcher pages
        for page_number in range(page_count):
            page = QWidget()
            page.installEventFilter(self)

            launcher_grid = QGridLayout(page)
            launcher_grid.setHorizontalSpacing(5)
            launcher_grid.setVerticalSpacing(5)

            # Distribute width across five columns
            for column in range(self.columns):
                launcher_grid.setColumnStretch(column, 1)

            # allow each row to expend into the available height
            for row in range(self.rows_per_page):
                launcher_grid.setRowStretch(row, 1)

            # Get shortcuts belonging to this page
            start_index = page_number * items_per_page
            end_index = start_index + items_per_page

            page_items = valid_items[start_index:end_index]

            for index, launcher in enumerate(page_items):
                name = launcher["name"]
                icon_file = launcher["icon"]

                # Create shortcut container
                item_widget = LauncherItemWidget(launcher)
                item_widget.setSizePolicy(
                    QSizePolicy.Policy.Expanding,
                    QSizePolicy.Policy.Expanding,
                )

                # Configure shortcut button
                item = item_widget.launcher_button
                item.installEventFilter(self)

                icon_path = icon_dir / icon_file

                item.setIcon(QIcon(str(icon_path)))
                item.setIconSize(QSize(42, 42))
                item.setText(name)

                item.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)

                item.setSizePolicy(
                    QSizePolicy.Policy.Expanding,
                    QSizePolicy.Policy.Expanding,
                )

                # Connect shortcut to generic launch function
                item.clicked.connect(
                    lambda checked=False, config=launcher: self.launch_item(config)
                )

                # Add shortcut container to grid
                launcher_grid.addWidget(
                    item_widget,
                    index // self.columns,
                    index % self.columns,
                )

            self.page_stack.addWidget(page)

        # Always start at the first page after rebuilding
        self.page_stack.setCurrentIndex(0)

        # Update navigation button states if they exist
        if hasattr(self, "previous_button"):
            self.update_navigation_buttons()

    # --------------------------------------------------------
    # CHANGE PAGE WITH SLIDE ANIMATION
    # direction = 1  : Next page
    # direction = -1 : Previous page
    # --------------------------------------------------------
    def change_page(self, direction):

        # Prevent another swipe while animation is running
        if (
            self.page_animation is not None
            and self.page_animation.state() == QParallelAnimationGroup.State.Running
        ):
            return

        current_page = self.page_stack.currentIndex()
        total_pages = self.page_stack.count()

        new_page = current_page + direction

        # Check page boundaries
        if new_page < 0 or new_page >= total_pages:
            return

        # Get current and next page widgets
        old_widget = self.page_stack.currentWidget()
        new_widget = self.page_stack.widget(new_page)

        width = self.page_stack.width()

        if width <= 0:
            self.page_stack.setCurrentIndex(new_page)
            return

        # Determine slide direction
        if direction == 1:
            start_x = width
            end_x = -width
        else:
            start_x = -width
            end_x = width

        # Show the incoming page
        new_widget.setGeometry(0, 0, width, self.page_stack.height())
        new_widget.show()
        new_widget.raise_()

        # Prepare animation group
        self.page_animation = QParallelAnimationGroup(self)

        # Animate outgoing page
        old_animation = QPropertyAnimation(
            old_widget,
            b"pos",
        )
        old_animation.setDuration(300)
        old_animation.setStartValue(QPoint(0, 0))
        old_animation.setEndValue(QPoint(end_x, 0))
        old_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Animate incoming page
        new_animation = QPropertyAnimation(
            new_widget,
            b"pos",
        )
        new_animation.setDuration(300)
        new_animation.setStartValue(QPoint(start_x, 0))
        new_animation.setEndValue(QPoint(0, 0))
        new_animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.page_animation.addAnimation(old_animation)
        self.page_animation.addAnimation(new_animation)

        # Update page index after animation finishes
        self.page_animation.finished.connect(
            lambda: self.finish_page_transition(new_page)
        )

        self.page_animation.start()

    # --------------------------------------------------------
    # FINISH PAGE TRANSITION
    # Resets page positions after animation.
    # --------------------------------------------------------
    def finish_page_transition(self, new_page):

        self.page_stack.setCurrentIndex(new_page)

        # Reset all page positions
        for index in range(self.page_stack.count()):
            widget = self.page_stack.widget(index)
            widget.move(0, 0)

        self.page_stack.currentWidget().show()

        # Update navigation button states
        self.update_navigation_buttons()

    # --------------------------------------------------------
    # UPDATE NAVIGATION BUTTONS
    # Disable buttons when reaching the first or last page.
    # --------------------------------------------------------
    def update_navigation_buttons(self):

        current_page = self.page_stack.currentIndex()
        total_pages = self.page_stack.count()

        self.previous_button.setEnabled(current_page > 0)
        self.next_button.setEnabled(current_page < total_pages - 1)

    # --------------------------------------------------------
    # SAVE SHORTCUT CONFIGURATION
    # Writes launcher shortcuts into launcher.json.
    # --------------------------------------------------------
    def save_launcher_config(self, launcher):

        base_dir = get_app_dir()
        config_path = base_dir / "config" / "launcher.json"

        try:
            # Read existing shortcuts
            with open(config_path, "r", encoding="utf-8") as file:
                launcher_items = json.load(file)

            # Add the new shortcut
            launcher_items.append(launcher)

            # Save updated configuration
            with open(config_path, "w", encoding="utf-8") as file:
                json.dump(
                    launcher_items,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

            return True

        except (OSError, json.JSONDecodeError) as error:
            QMessageBox.critical(
                self,
                "Save Error",
                f"Unable to save shortcut:\n{error}",
            )

            return False

    # --------------------------------------------------------
    # ADD SHORTCUT
    # Validates and saves a new launcher shortcut.
    # --------------------------------------------------------
    def add_shortcut(self):

        dialog = AddShortcutDialog(self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        shortcut = dialog.get_shortcut_data()

        name = shortcut["name"]
        target = shortcut["target"]
        item_type = shortcut["type"]
        selected_icon = Path(shortcut["icon_path"])

        # Validate required fields
        if not name or not target:
            QMessageBox.warning(
                self,
                "Invalid Shortcut",
                "Please enter both a name and target.",
            )
            return

        # Validate website URL
        if item_type == "website":
            parsed_url = urlparse(target)

            if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
                QMessageBox.warning(
                    self,
                    "Invalid URL",
                    "Please enter a valid website URL.",
                )
                return

        # Validate application target
        elif item_type == "app" and not is_valid_app_target(target):
            QMessageBox.warning(
                self,
                "Invalid Application",
                "Please enter a valid application path or executable command.",
            )
            return

        base_dir = get_app_dir()
        icon_dir = base_dir / "assets" / "icons"
        icon_dir.mkdir(parents=True, exist_ok=True)

        # Check whether the icon exists
        if not selected_icon.is_file():
            QMessageBox.warning(
                self,
                "Icon Not Found",
                f"Icon file does not exist:\n{selected_icon}",
            )
            return

        # Copy custom icons into the application icon folder
        if selected_icon.parent != icon_dir:
            icon_name = selected_icon.name
            destination = icon_dir / icon_name

            # Avoid overwriting an existing icon
            if destination.exists():
                destination = icon_dir / (
                    f"{selected_icon.stem}_custom{selected_icon.suffix}"
                )

            try:
                shutil.copy2(selected_icon, destination)
            except OSError as error:
                QMessageBox.critical(
                    self,
                    "Icon Error",
                    f"Unable to copy icon:\n{error}",
                )
                return

            selected_icon = destination

        # Prepare JSON data
        launcher = {
            "name": name,
            "icon": selected_icon.name,
            "type": item_type,
            "target": target,
        }

        # Save configuration
        if self.save_launcher_config(launcher):
            # Rebuild launcher pages to display the new shortcut
            self.build_launcher_pages()

            QMessageBox.information(
                self,
                "Shortcut Added",
                f"{name} was successfully saved!",
            )

    # --------------------------------------------------------
    # SELECT SHORTCUTS TO DELETE
    # Allows multiple shortcuts to be selected using checkboxes.
    # --------------------------------------------------------
    def select_shortcut_to_delete(self):

        launcher_items = self.load_launcher_config()

        if not launcher_items:
            QMessageBox.information(
                self,
                "No Shortcuts",
                "There are no shortcuts available to delete.",
            )
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Delete Shortcuts")
        dialog.resize(440, 500)

        main_layout = QVBoxLayout(dialog)
        main_layout.setSpacing(12)

        instruction = QLabel("Select the shortcuts you want to delete:")
        main_layout.addWidget(instruction)

        # Select all checkbox
        select_all = QCheckBox("Select All")
        main_layout.addWidget(select_all)

        # Scrollable shortcut list
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        list_widget = QWidget()
        list_layout = QVBoxLayout(list_widget)
        list_layout.setSpacing(8)

        # Keep each checkbox paired with its original JSON index.
        shortcut_checkboxes = []

        base_dir = get_app_dir()
        icon_dir = base_dir / "assets" / "icons"

        for index, launcher in enumerate(launcher_items):
            name = launcher.get("name", "Unknown")
            icon_file = launcher.get("icon", "")
            target = launcher.get("target", "")

            checkbox = QCheckBox(name)

            # Display shortcut icon when available.
            icon_path = icon_dir / icon_file

            if icon_path.is_file():
                checkbox.setIcon(QIcon(str(icon_path)))
                checkbox.setIconSize(QSize(24, 24))

            # Show additional shortcut information on hover.
            checkbox.setToolTip(
                f"Type: {launcher.get('type', 'Unknown')}\nTarget: {target}"
            )

            list_layout.addWidget(checkbox)

            shortcut_checkboxes.append((index, checkbox))

        list_layout.addStretch()

        scroll_area.setWidget(list_widget)
        main_layout.addWidget(scroll_area, 1)

        # Select or deselect all shortcuts.
        def toggle_select_all(checked):

            for index, checkbox in shortcut_checkboxes:
                checkbox.setChecked(checked)

        select_all.toggled.connect(toggle_select_all)

        # Delete and cancel buttons
        button_layout = QHBoxLayout()

        delete_button = QPushButton("Delete Selected")
        cancel_button = QPushButton("Cancel")

        delete_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)

        button_layout.addWidget(delete_button)
        button_layout.addWidget(cancel_button)

        main_layout.addLayout(button_layout)

        # Wait for user selection.
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        # Collect selected original JSON indexes.
        selected_indexes = [
            index for index, checkbox in shortcut_checkboxes if checkbox.isChecked()
        ]

        if not selected_indexes:
            QMessageBox.information(
                self,
                "No Selection",
                "Please select at least one shortcut.",
            )
            return

        # Confirm deletion.
        reply = QMessageBox.question(
            self,
            "Confirm Deletion",
            f"Are you sure you want to delete "
            f"{len(selected_indexes)} selected shortcut(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        self.delete_selected_shortcuts(selected_indexes)

    # --------------------------------------------------------
    # DELETE SELECTED SHORTCUTS
    # Removes multiple selected entries from launcher.json.
    # --------------------------------------------------------
    def delete_selected_shortcuts(self, selected_indexes):

        try:
            launcher_items = self.load_launcher_config()

            # Remove entries from highest index to lowest.
            # This prevents indexes from shifting during deletion.
            for index in sorted(selected_indexes, reverse=True):
                if 0 <= index < len(launcher_items):
                    launcher_items.pop(index)

            base_dir = get_app_dir()
            config_path = base_dir / "config" / "launcher.json"

            with open(config_path, "w", encoding="utf-8") as file:
                json.dump(
                    launcher_items,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

            # Refresh launcher pages.
            self.build_launcher_pages()

            QMessageBox.information(
                self,
                "Shortcuts Deleted",
                f"{len(selected_indexes)} shortcut(s) deleted successfully.",
            )

        except (OSError, json.JSONDecodeError) as error:
            QMessageBox.critical(
                self,
                "Delete Failed",
                f"Unable to delete shortcuts:\n{error}",
            )

    # --------------------------------------------------------
    # DELETE SHORTCUT
    # Confirms deletion and removes the shortcut from JSON.
    # --------------------------------------------------------
    def delete_shortcut(self, launcher):

        # Ask user to confirm deletion
        reply = QMessageBox.question(
            self,
            "Delete Shortcut",
            f"Are you sure you want to delete '{launcher['name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            # Load existing launcher configuration
            launcher_items = self.load_launcher_config()

            # Find and remove only first matching entry
            for index, item in enumerate(launcher_items):
                if item == launcher:
                    launcher_items.pop(index)
                    break

            # Locate the launcher configuration file
            base_dir = get_app_dir()
            config_path = base_dir / "config" / "launcher.json"

            # Save updated configuration
            with open(
                config_path,
                "w",
                encoding="utf-8",
            ) as file:
                json.dump(
                    launcher_items,
                    file,
                    indent=4,
                    ensure_ascii=False,
                )

            # Rebuild launcher pages immediately
            self.build_launcher_pages()

        except (OSError, json.JSONDecodeError) as error:
            QMessageBox.critical(
                self,
                "Delete Failed",
                f"Unable to delete shortcut:\n{error}",
            )

    # --------------------------------------------------------
    # GENERIC LAUNCHER
    # Opens websites or Windows applications.
    # --------------------------------------------------------
    def launch_item(self, launcher):

        name = launcher["name"]
        item_type = launcher["type"]
        target = launcher["target"]

        # Check whether a target has been configured
        if not target:
            print(f"No target configured for {name}")
            return

        try:
            # Open website in the default browser
            if item_type == "website":
                webbrowser.open(target)

            # Launch Windows application
            elif item_type == "app":
                subprocess.Popen([target])

            else:
                print(f"Unknown launcher type: {item_type}")

        except OSError as error:
            print(f"Unable to launch {name}: {error}")
