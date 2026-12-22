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
        self.refresh_media()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh_all)
        self.refresh_timer.start(2000)

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(12)

        # ====================================================
        # MEDIA CARD
        # ====================================================

        media_card = QFrame()
        media_card.setObjectName("Panel")

        media_card_layout = QVBoxLayout(media_card)
        media_card_layout.setContentsMargins(20, 16, 20, 16)
        media_card_layout.setSpacing(12)

        media_layout = QHBoxLayout()
        media_layout.setSpacing(12)

        self.media_thumbnail = QLabel("♫")
        self.media_thumbnail.setObjectName("MediaThumbnail")
        self.media_thumbnail.setFixedSize(64, 64)
        self.media_thumbnail.setAlignment(Qt.AlignmentFlag.AlignCenter)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(8)

        self.media_title = QLabel("Nothing playing")
        self.media_title.setObjectName("InfoValue")
        self.media_title.setWordWrap(True)

        self.media_source = QLabel("No active media session")
        self.media_source.setObjectName("InfoLabel")
        self.media_source.setWordWrap(True)

        text_layout.addWidget(self.media_title)
        text_layout.addWidget(self.media_source)

        media_layout.addWidget(self.media_thumbnail)
        media_layout.addLayout(text_layout, 1)

        media_card_layout.addLayout(media_layout)

        controls_layout = QHBoxLayout()
        controls_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        controls_layout.setSpacing(24)

        self.previous_button = self.create_button(
            qta.icon("fa5s.step-backward", color="#e5e7eb"),
            "Previous",
        )

        self.play_pause_button = self.create_button(
            qta.icon("fa5s.play", color="#e5e7eb"),
            "Play",
        )

        self.next_button = self.create_button(
            qta.icon("fa5s.step-forward", color="#e5e7eb"),
            "Next",
        )

        self.previous_button.clicked.connect(
            lambda: self.send_media_command("previous")
        )

        self.play_pause_button.clicked.connect(
            lambda: self.send_media_command("play_pause")
        )

        self.next_button.clicked.connect(
            lambda: self.send_media_command("next")
        )

        controls_layout.addWidget(self.previous_button)
        controls_layout.addWidget(self.play_pause_button)
        controls_layout.addWidget(self.next_button)

        media_card_layout.addLayout(controls_layout)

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

        # ====================================================
        # ADD BOTH CARDS
        # ====================================================
        media_card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum,
        )

        volume_card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum,
        )
        main_layout.addWidget(volume_card)
        main_layout.addWidget(media_card)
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

    # ========================================================
    # MEDIA
    # ========================================================

    def refresh_media(self):
        media = self.audio_service.get_media_info()

        if media is None:
            self.media_title.setText("Nothing playing")
            self.media_source.setText("No active media session")

            self.previous_button.hide()
            self.play_pause_button.hide()
            self.next_button.hide()

            return

        self.media_title.setText(media["title"])
        self.media_source.setText(
            f'{media["artist"]} · {media["source"]}'
        )

        self.previous_button.show()
        self.play_pause_button.show()
        self.next_button.show()

        if media["is_playing"]:
            self.play_pause_button.setIcon(
                qta.icon("fa5s.pause", color="#e5e7eb")
            )
            self.play_pause_button.setToolTip("Pause")
        else:
            self.play_pause_button.setIcon(
                qta.icon("fa5s.play", color="#e5e7eb")
            )
            self.play_pause_button.setToolTip("Play")

    def send_media_command(self, command):
        self.audio_service.send_media_command(command)
        QTimer.singleShot(500, self.refresh_media)

    def refresh_all(self):
        self.refresh_volume()
        self.refresh_media()
