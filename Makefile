
# ============================================================
# Condesk - Linux Build Automation
# ============================================================

APP_NAME = Condesk
PYTHON = python3
VENV = .venv
VENV_PYTHON = $(VENV)/bin/python
VENV_PIP = $(VENV_PYTHON) -m pip
PYINSTALLER = $(VENV_PYTHON) -m PyInstaller

# ============================================================
# HELP
# ============================================================

help:
	@echo "Available targets:"
	@echo "  venv         - Create Python virtual environment"
	@echo "  install      - Install project dependencies"
	@echo "  run          - Run the application"
	@echo "  lint         - Check code style"
	@echo "  format       - Format the code"
	@echo "  test         - Run tests"
	@echo "  clean        - Clean build files"
	@echo "  build        - Build the Linux application"
	@echo "  rebuild      - Clean and build the application"
	@echo "  open-dist    - Open the build directory"
	@echo "  exe          - Run the packaged executable"

# ============================================================
# PYTHON VIRTUAL ENVIRONMENT
# ============================================================

venv:
	@$(PYTHON) -m venv $(VENV)
	@echo "Virtual environment ready."

install: venv
	@$(VENV_PIP) install --upgrade pip
	@$(VENV_PIP) install -r requirements-dev.txt
	@echo "Dependencies installed successfully"

# ============================================================
# RUN APPLICATION
# ============================================================
run:
	@echo "Running application..."
	@$(VENV_PYTHON) main.py

# ============================================================
# CODE QUALITY
# ============================================================

lint:
	@$(VENV_PYTHON) -m ruff check app/
	@echo "Checking code style..."

format:
	@$(VENV_PYTHON) -m ruff format app/
	@echo "Code formatted."

# ============================================================
# TEST
# ============================================================

test: lint
	@echo "Running tests..."
	@$(VENV_PYTHON) -m pytest

# ============================================================
# CLEAN BUILD FILES
# ============================================================

clean:
	@echo "Cleaning build files..."
	@rm -rf build dist "$(APP_NAME).spec"

# ============================================================
# BUILD LINUX APPLICATION
# ============================================================

build:
	@echo "Building Linux application..."
	@$(PYINSTALLER) --noconfirm --clean --onedir --name "$(APP_NAME)" --add-data "app/styles.qss:app" main.py
	@cp -r config assets "dist/$(APP_NAME)/"

# ============================================================
# CLEAN + REBUILD
# ============================================================

rebuild:
	@echo "Rebuilding application..."
	@$(MAKE) clean
	@$(MAKE) build

# ============================================================
# OPEN BUILD DIRECTORY
# ============================================================

open-dist:
	@echo "Opening build directory..."
	@xdg-open "dist/$(APP_NAME)"

# ============================================================
# RUN PACKAGED EXECUTABLE
# ============================================================

exe:
	@echo "Running packaged executable..."
	@./dist/$(APP_NAME)/$(APP_NAME)
