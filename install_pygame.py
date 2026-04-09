import sys
import subprocess
import shutil

def run(cmd):
    print("> " + " ".join(cmd))
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(proc.stdout)
    return proc.returncode == 0

def main():
    py = sys.executable
    print(f"Using Python interpreter: {py}")
    # ensure pip, wheel tools
    print("Updating pip/setuptools/wheel...")
    run([py, "-m", "pip", "install", "--upgrade", "pip", "setuptools", "wheel"])

    # try install pygame
    print("Attempting: pip install pygame")
    ok = run([py, "-m", "pip", "install", "pygame"])
    if ok:
        print("pygame installed successfully.")
        return 0

    print("Failed to install pygame. Trying community edition 'pygame-ce' as fallback...")
    ok = run([py, "-m", "pip", "install", "pygame-ce"])
    if ok:
        print("pygame-ce installed successfully.")
        return 0

    # If still failed, provide platform-specific guidance
    plat = sys.platform
    print("\nAutomatic installation failed. Manual steps are likely required.")
    if plat == "darwin":
        print("macOS detected. Common fix: install SDL2 dev libs via Homebrew, then pip install pygame.")
        if shutil.which("brew"):
            print("Homebrew is installed. Run:")
            print("  brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf pkg-config")
            print(f"Then run: {py} -m pip install pygame")
        else:
            print("Homebrew not found. Install Homebrew first:")
            print('  /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"')
            print("Then run the brew install commands above.")
        print(f"Or try: {py} -m pip install pygame-ce")
    elif plat.startswith("linux"):
        print("Linux detected (Debian/Ubuntu example). Install SDL2 development packages, then pip install pygame:")
        print("  sudo apt update")
        print("  sudo apt install -y build-essential python3-dev python3-venv pkg-config \\")
        print("    libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev")
        print(f"Then: {py} -m pip install pygame")
    elif plat in ("win32", "cygwin"):
        print("Windows detected. Try:")
        print(f"  {py} -m pip install pygame")
        print("If that fails, install Visual C++ Build Tools and try again, or use a prebuilt wheel/pygame-ce.")
    else:
        print("Unknown platform. Try:")
        print(f"  {py} -m pip install pygame")
    print("\nYou can also run the helper script install_deps.sh (macOS/Linux) in this project to install system deps.")
    return 1

if __name__ == "__main__":
    sys.exit(main())
