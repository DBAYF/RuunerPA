#!/bin/bash

echo ""
echo "============================================"
echo "     Daniel's Command Runner"
echo "============================================"
echo ""

# Get the directory of this script
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$DIR"

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] Python 3 is not installed!"
    echo ""
    echo "To install Python on Mac:"
    echo "1. Install Homebrew (if not installed):"
    echo '   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
    echo ""
    echo "2. Then install Python:"
    echo "   brew install python"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

echo "[OK] Python 3 found"
echo ""

# Check if pyautogui is installed
if ! python3 -c "import pyautogui" &> /dev/null; then
    echo "[INFO] Installing required package: pyautogui"
    echo ""
    pip3 install pyautogui
    echo ""
fi

echo "[OK] Starting program..."
echo ""

# Check for accessibility permissions
echo "NOTE: If this is your first time, you may need to grant"
echo "      Accessibility permissions in System Preferences."
echo ""

# Run the program
python3 daniels_command_runner.py

if [ $? -ne 0 ]; then
    echo ""
    echo "[ERROR] Program exited with an error"
    echo ""
    read -p "Press Enter to exit..."
fi
