
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.services.notes_storage import NotesStorage

# ============================================================
# QUICK NOTES
# Handles the notes editor, automatic saving and save status.
# ============================================================

class QuickNotes(QWidget):

    def __init__(self):
        super().__init__()

        self.notes_storage = NotesStorage()

        # Delayed autosave timer
        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.save_notes)

        self.setup_ui()

    # --------------------------------------------------------
    # BUILD QUICK NOTES UI
    # --------------------------------------------------------
    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        card = QFrame()
        card.setObjectName("Panel")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 20)
        card_layout.setSpacing(12)

        title = QLabel("Quick Notes")
        title.setObjectName("PanelTitle")

        description = QLabel(
            "Keep useful information and reminders here."
        )
        description.setObjectName("PanelDescription")

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Write your notes here...")
        self.notes_input.setMinimumHeight(200)
        self.notes_input.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.notes_input.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        # Load saved notes before connecting textChanged
        self.notes_input.setPlainText(
            self.notes_storage.load_notes()
        )

        self.notes_input.textChanged.connect(
            self.schedule_save
        )

        self.notes_status = QLabel("● All changes saved")
        self.notes_status.setObjectName("NotesStatus")

        card_layout.addWidget(title)
        card_layout.addWidget(description)
        card_layout.addWidget(self.notes_input)
        card_layout.addWidget(
            self.notes_status,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        main_layout.addWidget(card)

    # --------------------------------------------------------
    # SCHEDULE AUTOMATIC SAVE
    # --------------------------------------------------------
    def schedule_save(self):
        self.notes_status.setText("● Unsaved changes")
        self.notes_status.setStyleSheet("color: #facc15;")

        self.save_timer.start(1000)

    # --------------------------------------------------------
    # SAVE NOTES
    # --------------------------------------------------------
    def save_notes(self):
        content = self.notes_input.toPlainText()

        if self.notes_storage.save_notes(content):
            self.notes_status.setText("● All changes saved")
            self.notes_status.setStyleSheet("color: #4ade80;")
        else:
            self.notes_status.setText("● Save failed")
            self.notes_status.setStyleSheet("color: #f87171;")

    # --------------------------------------------------------
    # SAVE PENDING CHANGES BEFORE CLOSING
    # --------------------------------------------------------
    def save_pending(self):
        if self.save_timer.isActive():
            self.save_timer.stop()
            self.save_notes()
