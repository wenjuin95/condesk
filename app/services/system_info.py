import json
import platform
import subprocess

import psutil


class SystemInfo:
    def get_hardware_info(self):
        """Retrieve CPU and GPU model names from Windows."""

        command = """
        $cpu = (Get-CimInstance Win32_Processor).Name

        $gpu = @(
            Get-CimInstance Win32_VideoController |
            Select-Object -ExpandProperty Name
        )

        @{
            CPU = $cpu
            GPU = $gpu
        } | ConvertTo-Json -Compress
        """

        try:
            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    command
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )

            data = json.loads(result.stdout)

            return {
                "cpu": data.get("CPU"),
                "gpu": data.get("GPU", [])
            }

        except (
            subprocess.SubprocessError,
            json.JSONDecodeError,
            OSError
        ) as error:
            print(f"System information error: {error}")

            return {
                "cpu": None,
                "gpu": []
            }

    def get_system_details(self):
        """Retrieve Windows and memory information."""

        total_ram = psutil.virtual_memory().total
        ram_gb = total_ram / (1024 ** 3)

        return {
            "ram": f"{ram_gb:.1f} GB",
            "windows": (
                f"{platform.system()} {platform.release()} "
                f"({platform.version()})"
            ),
            "architecture": platform.machine()
        }
