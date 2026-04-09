#!/usr/bin/env bash
set -e

# install_now.sh
# Usage:
#   chmod +x install_now.sh
#   ./install_now.sh [python-executable]
# Example:
#   ./install_now.sh /usr/local/bin/python3.14
#
# This script will:
#  - ensure pip is available for the chosen Python
#  - install SDL2 system libs via Homebrew (macOS)
#  - install pygame (or pygame-ce fallback) into the chosen Python

PYTHON=${1:-python3}
echo "Using Python interpreter: $PYTHON"
echo ""

# ensure python exists
if ! command -v "$PYTHON" >/dev/null 2>&1; then
  echo "Interpreter not found: $PYTHON"
  echo "Use full path to python, e.g. /usr/local/bin/python3.14"
  exit 1
fi

# ensure pip for that python
echo "Ensuring pip/setuptools/wheel for $PYTHON..."
"$PYTHON" -m ensurepip --upgrade 2>/dev/null || true
"$PYTHON" -m pip install --upgrade pip setuptools wheel

# macOS: install SDL2 via Homebrew if available, otherwise instruct
if [[ "$(uname -s)" == "Darwin" ]]; then
  if ! command -v brew >/dev/null 2>&1; then
    echo "Homebrew not found. Please install Homebrew first:"
    echo "  /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    echo "After Homebrew installation, re-run this script."
    exit 1
  fi
  echo "Installing SDL2 and related libs via Homebrew..."
  brew update || true
  brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf pkg-config
fi

# attempt to install pygame
echo ""
echo "Attempting to install pygame into $PYTHON..."
if "$PYTHON" -m pip install pygame; then
  echo "pygame installed successfully."
  exit 0
else
  echo "pip install pygame failed; trying pygame-ce fallback..."
  if "$PYTHON" -m pip install pygame-ce; then
    echo "pygame-ce installed successfully."
    exit 0
  else
    echo "Automatic pip install failed. See messages above."
    echo "Manual steps to try:"
    echo "  1) Ensure SDL2 dev libs are installed (macOS: brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf pkg-config)"
    echo "  2) Then run: ${PYTHON} -m pip install pygame"
    exit 1
  fi
fi
