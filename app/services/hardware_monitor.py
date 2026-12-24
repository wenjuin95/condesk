
import json
import platform
import shutil
import subprocess
import urllib.error
import urllib.request

from PySide6.QtCore import QObject, QTimer, Signal, Slot


class HardwareMonitor:
    def __init__(self):
        self.api_url = "http://localhost:8085/data.json"
        self.system = platform.system()

    def find_sensor(self, node, sensor_names):
        """Find a temperature sensor using preferred names."""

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

    def get_windows_temperatures(self):
        """Retrieve temperatures using LibreHardwareMonitor."""

        try:
            request = urllib.request.Request(
                self.api_url, headers={"User-Agent": "Condesk"}
            )

            with urllib.request.urlopen(request, timeout=3) as response:
                data = json.loads(response.read().decode("utf-8"))

            cpu_sensor_names = [
                "cpu package",
                "core max",
                "core average",
                "core (tctl/tdie)",
            ]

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

    def find_linux_cpu_temperature(self, node, path=""):
        """Find a CPU temperature from lm-sensors JSON output."""

        candidates = []

        def scan(value, current_path=""):
            if isinstance(value, dict):
                for key, child in value.items():
                    child_path = f"{current_path} {key}".casefold()

                    if key.endswith("_input") and "temp" in key.casefold():
                        try:
                            candidates.append(
                                (child_path, float(child))
                            )
                        except (TypeError, ValueError):
                            pass

                    else:
                        scan(child, child_path)

            elif isinstance(value, list):
                for child in value:
                    scan(child, current_path)

        scan(node, path)

        if not candidates:
            return None

        # Prefer package and CPU-level readings over individual cores.
        preferred = [
            "package id",
            "tctl",
            "tdie",
            "cpu",
        ]

        for keyword in preferred:
            for sensor_path, temperature in candidates:
                if keyword in sensor_path:
                    return temperature

        return candidates[0][1]

    def get_linux_cpu_temperature(self):
        """Retrieve CPU temperature using lm-sensors."""

        if not shutil.which("sensors"):
            return None

        try:
            result = subprocess.run(
                ["sensors", "-j"],
                capture_output=True,
                text=True,
                timeout=3,
                check=True,
            )

            data = json.loads(result.stdout)
            return self.find_linux_cpu_temperature(data)

        except (
            subprocess.SubprocessError,
            json.JSONDecodeError,
            OSError,
        ):
            return None

    def get_linux_gpu_temperature(self):
        """Retrieve NVIDIA GPU temperature using nvidia-smi."""

        if not shutil.which("nvidia-smi"):
            return None

        try:
            result = subprocess.run(
                [
                    "nvidia-smi",
                    "--query-gpu=temperature.gpu",
                    "--format=csv,noheader,nounits",
                ],
                capture_output=True,
                text=True,
                timeout=3,
                check=True,
            )

            value = result.stdout.strip().splitlines()[0]
            return float(value)

        except (
            subprocess.SubprocessError,
            OSError,
            ValueError,
            IndexError,
        ):
            return None

    def get_linux_temperatures(self):
        """Retrieve CPU and GPU temperatures on Linux."""

        return {
            "cpu": self.get_linux_cpu_temperature(),
            "gpu": self.get_linux_gpu_temperature(),
        }

    def get_temperatures(self):
        """Retrieve CPU and GPU temperatures for the current OS."""

        if self.system == "Windows":
            return self.get_windows_temperatures()

        if self.system == "Linux":
            return self.get_linux_temperatures()

        return {"cpu": None, "gpu": None}

class HardwareMonitorWorker(QObject):
    temperatures_updated = Signal(dict)

    def __init__(self):
        super().__init__()
        self.timer = None
        self.monitor = HardwareMonitor()

    @Slot()
    def start(self):
        """Start periodic hardware monitoring."""

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll_temperatures)
        self.timer.start(5000)

        self.poll_temperatures()

    @Slot()
    def stop(self):
        """Stop periodic hardware monitoring."""

        if self.timer is not None:
            self.timer.stop()
            self.timer = None

    @Slot()
    def poll_temperatures(self):
        """Read temperatures in the background thread."""

        temperatures = self.monitor.get_temperatures()
        self.temperatures_updated.emit(temperatures)
