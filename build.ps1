param(
    [Parameter(Position = 0)]
    [ValidateSet("help", "venv", "run", "lint", "format", "test", "clean", "build", "rebuild", "exe", "open-dist")]
    [string]$Task = "help"
)

$AppName = "Condesk"
$VenvDir = ".venv"
$VenvPython = Join-Path $PSScriptRoot "$VenvDir\Scripts\python.exe"

function Resolve-Python {
    if (Test-Path $VenvPython) {
        return $VenvPython
    }

    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd) {
        return $cmd.Source
    }

    throw "Python was not found. Run '.\build.ps1 venv' or install Python 3."
}

function Invoke-Checked {
    param([scriptblock]$Command)

    & $Command

    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code $LASTEXITCODE."
    }
}

function Invoke-VenvTool {
    param(
        [Parameter(Mandatory = $true)][string]$Tool,
        [Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments
    )

    $toolPath = Join-Path $PSScriptRoot "$VenvDir\Scripts\$Tool.exe"
    if (-not (Test-Path $toolPath)) {
        throw "Tool '$Tool' not found in $VenvDir. Run '.\build.ps1 venv' first."
    }

    Invoke-Checked { & $toolPath @Arguments }
}

function Invoke-Clean {
    # Close the application if it is still running
    Get-Process $AppName -ErrorAction SilentlyContinue |
        Stop-Process -Force

    # Give Windows time to release executable file locks
    Start-Sleep -Seconds 1

    # Remove the build and dist directories
    Remove-Item build, dist -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "Build files cleaned."
}

function Invoke-Build {
    # Locate the stylesheet using the project root
    $StylesheetPath = Join-Path $PSScriptRoot "app\styles.qss"

    Invoke-VenvTool "pyinstaller" `
        "--noconfirm" "--clean" "--onedir" "--windowed" `
        "--specpath" "build" `
        "--name" $AppName `
        "--add-data" "$StylesheetPath;app" `
        "main.py"

    # Create the distribution configuration directory
    New-Item -ItemType Directory -Path "dist\$AppName\config" -Force | Out-Null

    # Copy only the portable example configuration
    Copy-Item "config\launcher.example.json" "dist\$AppName\config\launcher.example.json" -Force

    # Copy external assets
    if (Test-Path "assets") {
        Copy-Item "assets" "dist\$AppName\assets" -Recurse -Force
    }

    Write-Host "Build completed successfully!" -ForegroundColor Green
}

switch ($Task) {
    "help" {
        Write-Host @"
Condesk - Build Commands
    .\build.ps1 venv      # Create .venv and install project/dev dependencies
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

    "venv" {
        $bootstrapPython = Resolve-Python

        if (-not (Test-Path $VenvPython)) {
            Write-Host "Creating virtual environment in $VenvDir..."
            Invoke-Checked { & $bootstrapPython -m venv $VenvDir }
        }

        Write-Host "Upgrading pip..."
        Invoke-Checked { & $VenvPython -m pip install --upgrade pip }

        if (Test-Path "pyproject.toml") {
            Write-Host "Installing project and dev dependencies from pyproject.toml..."
            Invoke-Checked { & $VenvPython -m pip install -e ".[dev]" }
        } elseif (Test-Path "requirements-dev.txt") {
            Invoke-Checked { & $VenvPython -m pip install -r requirements.txt -r requirements-dev.txt -r requirements-windows.txt }
        } elseif (Test-Path "requirements.txt") {
            Invoke-Checked { & $VenvPython -m pip install -r requirements.txt }
        }

        # Ensure build/lint/test tools are available if not already declared
        Invoke-Checked { & $VenvPython -m pip install --upgrade ruff pytest pyinstaller }

        Write-Host "Python environment ready at $VenvDir" -ForegroundColor Green
    }

    "run" {
        $python = Resolve-Python
        Invoke-Checked { & $python main.py }
    }

    "lint" {
        Invoke-VenvTool "ruff" "check" "app/"
    }

    "format" {
        Invoke-VenvTool "ruff" "format" "app/"
    }

    "test" {
        Invoke-VenvTool "ruff" "check" "app/"

        $TestFiles = Get-ChildItem -Path "tests" -Recurse -File -Include "test_*.py", "*_test.py" -ErrorAction SilentlyContinue

        if ($TestFiles) {
            Invoke-VenvTool "pytest"
        }
        else {
            Write-Host "No automated tests found. Skipping pytest." -ForegroundColor Yellow
        }
    }

    "clean" {
        Invoke-Clean
    }

    "build" {
        Invoke-Build
    }

    "rebuild" {
        Invoke-Clean
        Invoke-Build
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
Condesk - Build Commands

  .\build.ps1 venv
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
