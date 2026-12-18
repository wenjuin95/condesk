
param(
    [Parameter(Position = 0)]
    [ValidateSet("help", "run", "lint", "format", "test", "clean", "build", "rebuild", "exe", "open-dist")]
    [string]$Task = "help"
)

$AppName = "WindowsControlCenter"

function Invoke-Checked {
    param([scriptblock]$Command)

    & $Command

    if ($LASTEXITCODE -ne 0) {
        throw "Command failed."
    }
}

switch ($Task) {
    "help" {
        Write-Host @"
Windows Control Center - Build Commands
    .\build.ps1 run       # Run the application
    .\build.ps1 lint      # Lint the code using ruff
    .\build.ps1 format    # Format the code using ruff
    .\build.ps1 test      # Run tests using pytest
    .\build.ps1 clean     # Clean build artifacts
    .\build.ps1 build     # Build the application using PyInstaller
    .\build.ps1 rebuild   # Clean and then build the application
    .\build.ps1 exe       # Run the built executable
    .\build.ps1 open-dist # Open the dist directory
"@
    }

    "run" {
        python main.py
    }

    "lint" {
        Invoke-Checked { ruff check app/ }
    }

    "format" {
        Invoke-Checked { ruff format app/ }
    }

    "test" {
        Invoke-Checked { ruff check app/ }
        Invoke-Checked { pytest }
    }

    "clean" {
        # Close the application if it is still running
        Get-Process $AppName -ErrorAction SilentlyContinue |
            Stop-Process -Force

        # Give Windows time to release executable file locks
        Start-Sleep -Seconds 1

        # Remove the build and dist directories
        Remove-Item build, dist -Recurse -Force -ErrorAction SilentlyContinue
        Remove-Item "$AppName.spec" -Force -ErrorAction SilentlyContinue
        Write-Host "Build files cleaned."
    }

    "build" {
        Invoke-Checked {
            pyinstaller --noconfirm --clean --onedir --windowed `
                --name $AppName `
                --add-data "app/styles.qss;app" `
                main.py
        }

		# Create the distribution configuration directory
		New-Item -ItemType Directory -Path "dist\$AppName\config" -Force | Out-Null

		# Copy only the portable example configuration
		Copy-Item "config\launcher.example.json" "dist\$AppName\config\launcher.example.json" -Force
        Copy-Item assets "dist\$AppName\assets" -Recurse -Force

        Write-Host "Build completed successfully!" -ForegroundColor Green
    }

    "rebuild" {
        # Close running application
        Get-Process $AppName -ErrorAction SilentlyContinue |
            Stop-Process -Force

        Start-Sleep -Seconds 1

        # Clean previous build
        Remove-Item build, dist -Recurse -Force -ErrorAction SilentlyContinue
        Remove-Item "$AppName.spec" -Force -ErrorAction SilentlyContinue

        Write-Host "Previous build cleaned."

        # Build new executable
        Invoke-Checked {
            pyinstaller --noconfirm --clean --onedir --windowed `
                --name $AppName `
                --add-data "app/styles.qss;app" `
                main.py
        }

		# Create the distribution configuration directory
		New-Item -ItemType Directory -Path "dist\$AppName\config" -Force | Out-Null

		# Copy only the portable example configuration
		Copy-Item "config\launcher.example.json" "dist\$AppName\config\launcher.example.json" -Force

		# Copy external assets
		Copy-Item assets "dist\$AppName\assets" -Recurse -Force
        Copy-Item assets "dist\$AppName\assets" -Recurse -Force

        Write-Host "Rebuild completed successfully!" -ForegroundColor Green
    }

    "exe" {
        & ".\dist\$AppName\$AppName.exe"
    }

    "open-dist" {
        Invoke-Item ".\dist\$AppName"
    }

    default {
        Write-Host @"
Windows Control Center - Build Commands

  .\build.ps1 run
  .\build.ps1 lint
  .\build.ps1 format
  .\build.ps1 test
  .\build.ps1 clean
  .\build.ps1 build
  .\build.ps1 rebuild
  .\build.ps1 exe
  .\build.ps1 open-dist
"@
    }
}
