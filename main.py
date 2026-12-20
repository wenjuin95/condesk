import sys

from PySide6.QtWidgets import QApplication

from app.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Windows Control Center")

    window = MainWindow()

    # Get all connected displays
    screens = app.screens()

    # Open on the second display if available
    if len(screens) > 1:
        second_screen = screens[1]

        # Position the window on the second display
        window.setGeometry(second_screen.availableGeometry())

        print(f"Opening on: {second_screen.name()}")

    else:
        print("Second display not detected. Using primary display.")

    # Open maximized
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
