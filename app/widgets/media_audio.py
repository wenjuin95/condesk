import qtawesome as qta

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from app.services.audio_service import AudioService


class MediaAudio(QWidget):
    def __init__(self):
        super().__init__()

        self.audio_service = AudioService()
        self.is_updating_volume = False

        self.setup_ui()
        self.refresh_volume()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_volume)
        self.refresh_timer.start(5000)

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(12)

        # ====================================================
        # SYSTEM VOLUME CARD
        # ====================================================

        volume_card = QFrame()
        volume_card.setObjectName("Panel")

        volume_card_layout = QVBoxLayout(volume_card)
        volume_card_layout.setContentsMargins(20, 16, 20, 16)
        volume_card_layout.setSpacing(12)

        volume_heading = QLabel("System Volume")
        volume_heading.setObjectName("SectionTitle")
        volume_card_layout.addWidget(volume_heading)

        volume_layout = QHBoxLayout()
        volume_layout.setSpacing(10)

        self.mute_button = self.create_button(
            qta.icon("fa5s.volume-up", color="#e5e7eb"),
            "Mute",
        )
        self.mute_button.clicked.connect(self.toggle_mute)

        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )
        self.volume_slider.valueChanged.connect(self.change_volume)

        self.volume_label = QLabel("0%")
        self.volume_label.setObjectName("InfoValue")
        self.volume_label.setFixedWidth(38)
        self.volume_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        volume_layout.addWidget(self.mute_button)
        volume_layout.addWidget(self.volume_slider, 1)
        volume_layout.addWidget(self.volume_label)

        volume_card_layout.addLayout(volume_layout)

        volume_card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum,
        )

        main_layout.addWidget(volume_card)
        main_layout.addStretch(1)

    def create_button(self, icon, tooltip):
        button = QPushButton()
        button.setIcon(icon)
        button.setIconSize(QSize(20, 20))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setToolTip(tooltip)
        button.setFixedSize(38, 34)
        button.setObjectName("MediaControlButton")
        return button

    # ========================================================
    # VOLUME
    # ========================================================

    def refresh_volume(self):
        self.is_updating_volume = True

        volume = self.audio_service.get_volume()
        muted = self.audio_service.is_muted()

        self.volume_slider.setValue(volume)
        self.volume_slider.setEnabled(not muted)
        self.volume_label.setText(f"{volume}%")

        if muted:
            self.mute_button.setIcon(
                qta.icon("fa5s.volume-mute", color="#e5e7eb")
            )
            self.mute_button.setToolTip("Unmute")
        else:
            self.mute_button.setIcon(
                qta.icon("fa5s.volume-up", color="#e5e7eb")
            )
            self.mute_button.setToolTip("Mute")

        self.is_updating_volume = False

    def change_volume(self, value):
        self.volume_label.setText(f"{value}%")

        if not self.is_updating_volume:
            self.audio_service.set_volume(value)

    def toggle_mute(self):
        self.audio_service.toggle_mute()
        self.refresh_volume()
