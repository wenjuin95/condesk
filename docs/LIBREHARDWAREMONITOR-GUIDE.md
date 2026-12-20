# LibreHardwareMonitor Setup Guide for Condesk

## 1. Overview

Condesk uses **LibreHardwareMonitor (LHM)** to retrieve CPU and GPU temperature readings.

LHM runs separately in the background and provides hardware sensor information through a local HTTP endpoint.

| Component | Purpose |
|---|---|
| Condesk | Displays CPU and GPU temperatures |
| LibreHardwareMonitor | Reads hardware sensors |
| HTTP Web Server | Provides sensor data to Condesk |
| Port | `8085` |
| API endpoint | `http://127.0.0.1:8085/data.json` |

**Important:** LibreHardwareMonitor is not bundled with Condesk. Install and run it separately.

## 2. Download and install LibreHardwareMonitor

1. Visit the official GitHub releases page:
   https://github.com/LibreHardwareMonitor/LibreHardwareMonitor/releases
2. Download the latest suitable Windows release.
3. Extract the downloaded archive to a permanent folder.

For example:

`C:\Tools\LibreHardwareMonitor`

4. Open the extracted folder.
5. Run `LibreHardwareMonitor.exe`.

Keep the application running while using Condesk.

## 3. Enable the HTTP Web Server

In LibreHardwareMonitor:

1. Open the application.
2. Find the Web Server option in the application menu.
3. Enable the web server.
4. Configure the listener port as `8085`.
5. For the basic Condesk setup, leave authentication disabled.

The expected API address is:

`http://127.0.0.1:8085/data.json`

The web server must be running before Condesk can retrieve temperature readings.

## 4. Configure startup behavior

To keep hardware monitoring available without opening the main LHM window every time:

1. Open LibreHardwareMonitor.
2. Enable the option to start minimized.
3. Enable Windows startup if you want monitoring to start automatically after signing in.
4. Confirm that the LibreHardwareMonitor icon appears in the system tray.

Keep LHM running in the background while using Condesk.

## 5. Verify the HTTP API

Before opening Condesk, check whether LHM is returning sensor information.

Open PowerShell and execute:

```powershell
Invoke-RestMethod `
    -Uri "http://127.0.0.1:8085/data.json"
```

If successful, PowerShell should display a structured sensor-data response.

You can also check the HTTP status:

```powershell
Invoke-WebRequest `
    -Uri "http://127.0.0.1:8085/data.json" `
    -UseBasicParsing |
    Select-Object StatusCode
```

Expected result:

`200`

This confirms that the local HTTP endpoint is responding.

## 6. Check available temperature sensors

Use this PowerShell script to list the temperature sensors detected by LHM:

```powershell
$data = Invoke-RestMethod `
    -Uri "http://127.0.0.1:8085/data.json"

function Find-TemperatureSensors($node) {
    if ($null -eq $node) {
        return
    }

    if ($node -is [PSCustomObject]) {
        if ($node.Type -eq "Temperature") {
            [PSCustomObject]@{
                Name  = $node.Text
                Value = $node.Value
            }
        }

        if ($node.Children -is [array]) {
            foreach ($child in $node.Children) {
                Find-TemperatureSensors $child
            }
        }
    }
}

Find-TemperatureSensors $data |
    Format-Table -AutoSize
```

Example sensor names:

| Sensor | Description |
|---|---|
| Core (Tctl/Tdie) | AMD CPU temperature reading |
| CPU Package | CPU package temperature, when available |
| GPU Core | GPU core temperature |
| GPU Hot Spot | GPU hotspot temperature |
| SoC | System-on-chip temperature |

Sensor names and availability depend on your hardware.

## 7. Configure and use Condesk

Once LibreHardwareMonitor is running:

1. Launch Condesk.
2. Open the System Information section.
3. Check the CPU and GPU temperature readings.
4. Confirm that readings update periodically.

Condesk polls the LHM HTTP endpoint approximately every **5 seconds**.

The current Condesk implementation looks for these sensor names:

**CPU**
- CPU Package
- Core Max
- Core Average
- Core (Tctl/Tdie)

**GPU**
- GPU Core
- GPU Temperature
- GPU Hot Spot

If a matching sensor is unavailable, Condesk may display `N/A`.

## 8. Troubleshooting

### Problem: Condesk displays N/A for temperatures

Check the following:

1. Confirm LibreHardwareMonitor is running.
2. Confirm its Web Server is enabled.
3. Open `http://127.0.0.1:8085/data.json` in a browser.
4. Check whether the expected temperature sensors exist.
5. Confirm that another application is not occupying port `8085`.

### Problem: PowerShell cannot connect to port 8085

Run:

```powershell
Test-NetConnection 127.0.0.1 -Port 8085
```

Check the result:

- `TcpTestSucceeded : True` means the port accepts TCP connections.
- `TcpTestSucceeded : False` means the endpoint is not accepting connections at that address and port.

Then restart LibreHardwareMonitor and check its Web Server settings.

### Problem: Some hardware temperatures are missing

Not every CPU or GPU exposes the same sensors.

For example, some systems provide `Core (Tctl/Tdie)` instead of `CPU Package`.

Check the sensor list in LibreHardwareMonitor before assuming that the hardware is unsupported.

### Problem: Temperatures are inaccurate or unusually high

Compare Condesk's readings with the corresponding sensor in LibreHardwareMonitor.

Different sensors can measure different parts of the same component. CPU package, core, GPU core and GPU hotspot temperatures should not automatically be treated as equivalent.

## 9. Security considerations

**Important: The HTTP Web Server is not intended to be exposed to untrusted networks.**

The current tested setup registers its HTTP listener on all network interfaces (`+`) and has authentication disabled.

This means that accessing the API through `127.0.0.1` does not necessarily mean the service is restricted to localhost.

Follow these precautions:

- Do not configure router port forwarding for port `8085`.
- Do not expose port `8085` to the public internet.
- Do not create broad inbound firewall allow rules for the service.
- Keep Windows Firewall enabled.
- Review network access before allowing other devices to connect.
- Do not assume that changing the listener address to `127.0.0.1` will work without verifying the actual listener configuration.

For the Condesk setup, the application connects to the local endpoint:

`http://127.0.0.1:8085/data.json`

There is no need to access this endpoint remotely.

## 10. Final checklist

Before using Condesk, confirm:

- [ ] LibreHardwareMonitor is installed.
- [ ] LibreHardwareMonitor is running.
- [ ] Web Server is enabled.
- [ ] Port `8085` is configured.
- [ ] The local API returns HTTP 200.
- [ ] CPU temperature sensors are available.
- [ ] GPU temperature sensors are available, if supported.
- [ ] Condesk displays the expected readings.
- [ ] Port `8085` is not exposed to untrusted networks.

---

**End of guide**

LibreHardwareMonitor must remain running in the background for Condesk to receive hardware temperature readings.
