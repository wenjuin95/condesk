import json
import urllib.request

from PySide6.QtCore import QObject, QTimer, Signal, Slot


class HardwareMonitor:
    def __init__(self):
        self.api_url = "http://localhost:8085/data.json"

    def find_sensor(self, node, sensor_names):
        """Find a temperature sensor using a list of preferred names."""

        if isinstance(node, dict):
            sensor_name = node.get("Text", "").strip().casefold()

            if sensor_name in sensor_names:
                value = node.get("Value")

                if value is not None:
                    try:
                        return float(str(value).replace("°C", "").strip())
                    except ValueError:
                        pass

            for child in node.get("Children", []):
                result = self.find_sensor(child, sensor_names)

                if result is not None:
                    return result

        return None

    def get_temperatures(self):
        """Retrieve CPU and GPU temperatures dynamically."""

        try:
            request = urllib.request.Request(
                self.api_url, headers={"User-Agent": "WindowsControlCenter"}
            )

            with urllib.request.urlopen(request, timeout=3) as response:
                data = json.loads(response.read().decode("utf-8"))

            # Preferred CPU sensor names, in priority order.
            cpu_sensor_names = [
                "cpu package",
                "core max",
                "core average",
                "core (tctl/tdie)",
            ]

            # Preferred GPU sensor names.
            gpu_sensor_names = [
                "gpu core",
                "gpu temperature",
                "gpu hot spot",
            ]

            return {
                "cpu": self.find_sensor(data, cpu_sensor_names),
                "gpu": self.find_sensor(data, gpu_sensor_names),
            }

        except (
            urllib.error.URLError,
            json.JSONDecodeError,
            UnicodeDecodeError,
            OSError,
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
