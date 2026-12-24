import platform

from pycaw.pycaw import AudioUtilities


class AudioService:
    """Windows system volume controls."""

    def __init__(self):
        if platform.system() != "Windows":
            raise OSError("AudioService is currently Windows-only.")

        self.audio_device = AudioUtilities.GetSpeakers()
        self.volume = self.audio_device.EndpointVolume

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
