import json
import urllib.error
import urllib.request

from PySide6.QtCore import QObject, QTimer, Signal, Slot


class HardwareMonitor:
    def __init__(self):
        self.api_url = "http://localhost:8085/data.json"

    def find_sensor(self, node, sensor_name):
        """Search every nested JSON node for a sensor."""

        if isinstance(node, dict):

            if node.get("Text") == sensor_name:
                value = node.get("Value")

                if value is not None:
                    try:
                        return float(
                            str(value)
                            .replace("°C", "")
                            .strip()
                        )
                    except ValueError:
                        pass

            for child in node.get("Children", []):
                result = self.find_sensor(
                    child, sensor_name
                )

                if result is not None:
                    return result

        return None

    def get_temperatures(self):
        """Retrieve CPU and GPU temperatures."""

        try:
            request = urllib.request.Request(
                self.api_url,
                headers={"User-Agent": "WindowsControlCenter"}
            )

            with urllib.request.urlopen(
                request, timeout=3
            ) as response:
                data = json.loads(
                    response.read().decode("utf-8")
                )

            return {
                "cpu": self.find_sensor(
                    data, "Core (Tctl/Tdie)"
                ),
                "gpu": self.find_sensor(
                    data, "GPU Core"
                )
            }

        except (
            urllib.error.URLError,
            json.JSONDecodeError,
            UnicodeDecodeError,
        ) as error:
            print(f"Hardware monitoring error: {error}")
            return {"cpu": None, "gpu": None}


class HardwareMonitorWorker(QObject):
    temperatures_updated = Signal(dict)

    def __init__(self):
        super().__init__()
        self.monitor = HardwareMonitor()
        self.timer = None

    @Slot()
    def start(self):
        """Start periodic hardware monitoring."""

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll_temperatures)
        self.timer.start(5000)

        # Get the first reading immediately.
        self.poll_temperatures()

    @Slot()
    def poll_temperatures(self):
        """Read temperatures in the background thread."""

        temperatures = self.monitor.get_temperatures()
        self.temperatures_updated.emit(temperatures)
