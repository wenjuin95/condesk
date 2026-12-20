# Condesk

A lightweight desktop dashboard built with Python and PySide6 to monitor system information and manage frequently used applications and websites from one place.

---

## Table of Contents

- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
  - [Windows Release](#1-windows-release)
  - [Run from Source](#2-run-from-source)
- [Hardware Temperature Monitoring](#hardware-temperature-monitoring)
  - [LibreHardwareMonitor Setup](#librehardwaremonitor-setup)
  - [Verify the Connection](#verify-the-connection)
  - [Security Considerations](#security-considerations)
- [Configuration](#configuration)
- [Development and Packaging](#development-and-packaging)
- [License](#license)

---

## Features

### System Monitor
- CPU usage
- Memory usage
- Disk usage
- Network activity

### System Information
- CPU and GPU information
- Hardware temperature monitoring
- Horizontal temperature meters with colour-coded indicators

### Quick Launcher
- Launch applications and websites
- Custom shortcut names and icons
- Add and delete shortcuts
- Select and delete multiple shortcuts
- Persistent shortcut configuration

---

## Requirements

| Requirement | Version |
|---|---|
| Operating System | Windows 10 or later |
| Python (source installation) | 3.11 or later |
| LibreHardwareMonitor | Required for hardware temperatures |

**Note:** LibreHardwareMonitor is a separate application and is not bundled with Condesk.

---

## Installation

### 1. Windows Release

1. Download `Condesk-Windows-x64.zip` from the project's release.
2. Extract the entire ZIP archive.
3. Open the extracted `Condesk` folder.
4. Double-click `Condesk.exe` to launch the application.

**Important:** Keep the following files and folders together:

```text
Condesk/
├── Condesk.exe
├── _internal/
├── assets/
├── config/
└── docs/
```

Do not move or run `Condesk.exe` separately from its supporting folders.

For CPU and GPU temperature monitoring, complete the [LibreHardwareMonitor setup](#librehardwaremonitor-setup).

### 2. Run from Source

Clone the repository:

```powershell
git clone <repository-url>
cd condesk
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Launch Condesk:

```powershell
python main.py
```

---

## Hardware Temperature Monitoring

Condesk uses **LibreHardwareMonitor (LHM)** to retrieve CPU and GPU temperature readings.

LibreHardwareMonitor must be running in the background for temperature monitoring to work.

### LibreHardwareMonitor Setup

1. Download LibreHardwareMonitor from the [official GitHub releases](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases).
2. Extract the downloaded archive to a permanent folder.
3. Run `LibreHardwareMonitor.exe`.
4. Enable its Web Server.
5. Configure the Web Server port to `8085`.
6. Enable the start-minimized option if you want it to run in the background.

Keep LibreHardwareMonitor running while using Condesk.

### Verify the Connection

Open the following address in your browser:

```text
http://127.0.0.1:8085/data.json
```

A successful response should display JSON containing hardware sensor information.

Alternatively, verify using PowerShell:

```powershell
Invoke-WebRequest `
    -Uri "http://127.0.0.1:8085/data.json" `
    -UseBasicParsing |
    Select-Object StatusCode
```

Expected result:

```text
StatusCode
----------
200
```

### View Temperatures in Condesk

1. Start LibreHardwareMonitor.
2. Launch Condesk.
3. Open the System Information section.
4. Check the CPU and GPU temperature readings.

Condesk retrieves hardware sensor information approximately every five seconds.

If a temperature displays `N/A`, check whether the corresponding sensor is available in LibreHardwareMonitor.

### Security Considerations

**Important:** LibreHardwareMonitor's HTTP Web Server may listen on all network interfaces, depending on its configuration.

- Do not expose port `8085` to the public internet.
- Do not configure router port forwarding for this port.
- Keep Windows Firewall enabled.
- Avoid allowing untrusted devices to access the sensor endpoint.

Condesk uses the local address `127.0.0.1`. Remote access to the hardware-monitoring API is not required.

For detailed setup instructions, sensor information and troubleshooting, see the [LibreHardwareMonitor Setup Guide](docs/LIBREHARDWAREMONITOR-GUIDE.md).

---

## Configuration

Quick Launcher settings are stored in:

```text
config/launcher.json
```

If this file does not exist, Condesk creates it using:

```text
config/launcher.example.json
```

You can customise your shortcuts directly through the Quick Launcher interface.

---

## Development and Packaging

Condesk uses `build.ps1` to manage common development tasks.

### Available Commands

| Command | Description |
|---|---|
| `.\build.ps1 help` | Show available commands |
| `.\build.ps1 venv` | Set up the virtual environment |
| `.\build.ps1 run` | Run the application |
| `.\build.ps1 lint` | Run Ruff checks |
| `.\build.ps1 format` | Format Python files |
| `.\build.ps1 test` | Run available automated tests |
| `.\build.ps1 clean` | Remove build outputs |
| `.\build.ps1 build` | Build the Windows application |
| `.\build.ps1 rebuild` | Clean and rebuild |
| `.\build.ps1 open-dist` | Open the distribution folder |

### Build Windows Release

Run:

```powershell
.\build.ps1 rebuild
```

The packaged application is generated in:

```text
dist/Condesk/
```

The release archive can be created from the distribution folder:

```powershell
Compress-Archive `
    -Path .\dist\Condesk `
    -DestinationPath .\dist\Condesk-Windows-x64.zip `
    -CompressionLevel Optimal
```

Keep the entire distribution folder together when moving or sharing the application.

---

## License

See [LICENSE](LICENSE) for license information.
