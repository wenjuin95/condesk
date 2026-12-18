
# ============================================================
# Windows Control Center - Build Automation
# ============================================================

APP_NAME = WindowsControlCenter
PYTHON = python
PYINSTALLER = pyinstaller

# Use PowerShell for Windows commands
SHELL = powershell.exe
.SHELLFLAGS = -NoProfile -ExecutionPolicy Bypass -Command

# ============================================================
# HELP
# ============================================================

help:
	@echo "Available targets:"
	@echo "  run          - Run the application"
	@echo "  lint         - Check code style"
	@echo "  format       - Format the code"
	@echo "  test         - Run tests"
	@echo "  clean        - Clean build files"
	@echo "  build        - Build the application"
	@echo "  rebuild      - Clean and build the application"
	@echo "  open-dist    - Open the build directory"
	@echo "  exe          - Run the packaged executable"

# ============================================================
# RUN APPLICATION
# ============================================================

run:
	$(PYTHON) main.py

# ============================================================
# CODE QUALITY
# ============================================================

lint:
	ruff check app/

format:
	ruff format app/

# ============================================================
# TEST
# ============================================================

test: lint
	pytest

# ============================================================
# CLEAN BUILD FILES
# ============================================================

clean:
	if (Test-Path build) { Remove-Item build -Recurse -Force }
	if (Test-Path dist) { Remove-Item dist -Recurse -Force }
	if (Test-Path "$(APP_NAME).spec") { Remove-Item "$(APP_NAME).spec" -Force }

# ============================================================
# BUILD WINDOWS EXE
# ============================================================

build:
	$(PYINSTALLER) --noconfirm --clean --onedir --windowed --name "$(APP_NAME)" --add-data "app/styles.qss;app" main.py
	Copy-Item config "dist/$(APP_NAME)/config" -Recurse -Force
	Copy-Item assets "dist/$(APP_NAME)/assets" -Recurse -Force

# ============================================================
# CLEAN + REBUILD
# ============================================================

rebuild:
	$(MAKE) clean
	$(MAKE) build

# ============================================================
# OPEN BUILD DIRECTORY
# ============================================================

open-dist:
	Invoke-Item "dist/$(APP_NAME)"

# ============================================================
# RUN PACKAGED EXE
# ============================================================

exe:
	& "./dist/$(APP_NAME)/$(APP_NAME).exe"
