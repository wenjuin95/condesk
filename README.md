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
2. Extract the downloaded
