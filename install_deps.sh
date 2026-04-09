#!/usr/bin/env bash
set -e

# Simple helper to install SDL2 dependencies and pygame.
# Usage:
#   chmod +x install_deps.sh
#   ./install_deps.sh [python-executable]
# Example:
#   ./install_deps.sh /usr/local/bin/python3.14

PYTHON=${1:-python3}
echo "Using python interpreter: $PYTHON"

command_exists() {
  command -v "$1" >/dev/null 2>&1
}

if [[ "$OSTYPE" == "darwin"* ]]; then
  echo "Detected macOS."
  if ! command_exists brew; then
    echo "Homebrew not found."
    read -p "Do you want to install Homebrew now? (y/N) " REPLY
    if [[ "$REPLY" =~ ^[Yy]$ ]]; then
      echo "Installing Homebrew (you may be prompted for your password)..."
      /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
      export PATH="/usr/local/bin:$PATH"
      echo "Homebrew installed (or attempted)."
    else
      echo "Homebrew not installed. You must install Homebrew or SDL2 libraries manually."
      echo "Abort."
      exit 1
    fi
  fi
  echo "Installing SDL2 dependencies via Homebrew..."
  brew update || true
  brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf pkg-config || {
    echo "Homebrew install failed. Please install SDL2 packages manually."
    exit 1
  }
  echo "Ensuring pip for $PYTHON..."
  $PYTHON -m ensurepip --upgrade 2>/dev/null || true
  $PYTHON -m pip install --upgrade pip setuptools wheel
  echo "Installing pygame (try pygame, fallback to pygame-ce)..."
  if $PYTHON -m pip install pygame; then
    echo "pygame installed successfully."
  else
    echo "pygame build failed, trying pygame-ce (community edition)..."
    $PYTHON -m pip install pygame-ce
  fi

elif [[ "$OSTYPE" == "linux-gnu"* ]] || [[ "$(uname -s)" == "Linux" ]]; then
  echo "Detected Linux."
  if command_exists apt-get; then
    echo "Installing SDL2 development packages (requires sudo)..."
    sudo apt-get update
    sudo apt-get install -y build-essential python3-dev python3-venv pkg-config \
      libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev libportmidi-dev \
      libswscale-dev libavformat-dev libavcodec-dev
  else
    echo "Non-Debian package manager detected. Install SDL2 dev packages for your distro."
    echo "Required: SDL2 dev, SDL2_image dev, SDL2_mixer dev, SDL2_ttf dev, pkg-config"
    exit 1
  fi
  echo "Ensuring pip for $PYTHON..."
  $PYTHON -m ensurepip --upgrade 2>/dev/null || true
  $PYTHON -m pip install --upgrade pip setuptools wheel
  echo "Installing pygame..."
  $PYTHON -m pip install pygame || {
    echo "pygame install failed. Try installing 'pygame-ce' or check build logs."
    exit 1
  }

elif [[ "$OSTYPE" == "cygwin" ]] || [[ "$OSTYPE" == "msys" ]] || [[ "$(uname -s)" == "MINGW"* ]]; then
  echo "Detected Windows-like environment."
  echo "Please run the following in an elevated PowerShell or CMD:"
  echo "  ${PYTHON} -m pip install --upgrade pip"
  echo "  ${PYTHON} -m pip install pygame"
  echo "If that fails, install Visual C++ Build Tools or use a prebuilt wheel (or try pygame-ce)."
  exit 1

else
  echo "Unknown OS. Please install SDL2 dev libraries and then run:"
  echo "  $PYTHON -m pip install pygame"
  exit 1
fi

echo ""
echo "Finished. Verify installation by running:"
echo "  $PYTHON -c \"import pygame; print('pygame', pygame.__version__)\""
