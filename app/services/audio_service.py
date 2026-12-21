import asyncio
import logging
import platform

logger = logging.getLogger(__name__)

from pycaw.pycaw import AudioUtilities


class AudioService:
    """Windows system volume and media session controls."""

    def __init__(self):
        if platform.system() != "Windows":
            raise OSError("AudioService is currently Windows-only.")

        self.audio_device = AudioUtilities.GetSpeakers()
        self.volume = self.audio_device.EndpointVolume

    # ========================================================
    # SYSTEM VOLUME
    # ========================================================

    def get_volume(self):
        return round(self.volume.GetMasterVolumeLevelScalar() * 100)

    def set_volume(self, value):
        value = max(0, min(100, int(value)))
        self.volume.SetMasterVolumeLevelScalar(value / 100, None)

    def is_muted(self):
        return bool(self.volume.GetMute())

    def set_mute(self, muted):
        self.volume.SetMute(bool(muted), None)

    def toggle_mute(self):
        self.set_mute(not self.is_muted())

    # ========================================================
    # MEDIA SESSION
    # ========================================================

    async def _get_session_manager(self):
        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager,
        )

        return await (
            GlobalSystemMediaTransportControlsSessionManager.request_async()
        )

    async def _get_current_session(self):
        manager = await self._get_session_manager()
        return manager.get_current_session()

    async def _get_media_info(self):
        session = await self._get_current_session()

        if session is None:
            return None

        properties = await session.try_get_media_properties_async()

        playback_info = session.get_playback_info()

        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionPlaybackStatus,
        )

        is_playing = (
            playback_info.playback_status
            == GlobalSystemMediaTransportControlsSessionPlaybackStatus.PLAYING
        )

        return {
            "title": properties.title or "Unknown title",
            "artist": properties.artist or "Unknown artist",
            "album": properties.album_title or "",
            "source": session.source_app_user_model_id,
            "is_playing": is_playing,
        }

        return {
            "title": properties.title or "Unknown title",
            "artist": properties.artist or "Unknown artist",
            "album": properties.album_title or "",
            "source": session.source_app_user_model_id,
        }

    def get_media_info(self):
        try:
            return asyncio.run(self._get_media_info())
        except Exception:
            logger.exception("Failed to retrieve media information")
            return None

    async def _send_media_command(self, command):
        session = await self._get_current_session()

        if session is None:
            return False

        methods = {
            "play_pause": session.try_toggle_play_pause_async,
            "play": session.try_play_async,
            "pause": session.try_pause_async,
            "next": session.try_skip_next_async,
            "previous": session.try_skip_previous_async,
        }

        method = methods.get(command)

        if method is None:
            return False

        result = await method()
        return bool(result)

    def send_media_command(self, command):
        try:
            return asyncio.run(self._send_media_command(command))
        except Exception:
            logger.exception("Failed to execute media command: %s", command)
            return False
