import json
import platform
import shutil
import subprocess

import psutil


class SystemInfo:
    def get_windows_hardware_info(self):
        """Retrieve CPU and GPU model names using PowerShell."""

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
                    command,
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )

            data = json.loads(result.stdout)

            gpu = data.get("GPU", [])
            if isinstance(gpu, str):
                gpu = [gpu]

            return {"cpu": data.get("CPU"), "gpu": gpu}

        except (subprocess.SubprocessError, json.JSONDecodeError, OSError) as error:
            print(f"System information error: {error}")
            return {"cpu": None, "gpu": []}

    def get_linux_hardware_info(self):
        """Retrieve CPU and GPU model names on Linux."""

        cpu = None
        gpu = []

        # Read CPU model from /proc/cpuinfo.
        try:
            with open("/proc/cpuinfo", encoding="utf-8") as file:
                for line in file:
                    if line.lower().startswith(("model name", "hardware")):
                        cpu = line.split(":", 1)[-1].strip()
                        if cpu:
                            break
        except OSError:
            pass

        # Retrieve GPU names using lspci.
        if shutil.which("lspci"):
            try:
                result = subprocess.run(
                    ["lspci"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=True,
                )

                for line in result.stdout.splitlines():
                    lower_line = line.lower()

                    if any(
                        keyword in lower_line
                        for keyword in (
                            "vga compatible controller",
                            "3d controller",
                            "display controller",
                        )
                    ):
                        name = line.split(": ", 1)[-1].strip()
                        if name and name not in gpu:
                            gpu.append(name)

            except (subprocess.SubprocessError, OSError):
                pass

        # NVIDIA fallback if lspci is unavailable or finds no GPU.
        if not gpu and shutil.which("nvidia-smi"):
            try:
                result = subprocess.run(
                    [
                        "nvidia-smi",
                        "--query-gpu=name",
                        "--format=csv,noheader",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=True,
                )

                gpu = [
                    name.strip()
                    for name in result.stdout.splitlines()
                    if name.strip()
                ]

            except (subprocess.SubprocessError, OSError):
                pass

        return {"cpu": cpu, "gpu": gpu}

    def get_hardware_info(self):
        """Retrieve hardware information for the current OS."""

        if platform.system() == "Windows":
            return self.get_windows_hardware_info()

        if platform.system() == "Linux":
            return self.get_linux_hardware_info()

        return {"cpu": None, "gpu": []}

    def get_system_details(self):
        """Retrieve operating system, memory and architecture information."""

        total_ram = psutil.virtual_memory().total
        ram_gb = total_ram / (1024**3)

        return {
            "ram": f"{ram_gb:.1f} GB",
            "windows": (
                f"{platform.system()} {platform.release()} ({platform.version()})"
            ),
            "architecture": platform.machine(),
        }
