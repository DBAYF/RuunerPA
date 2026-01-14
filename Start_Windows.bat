@echo off
title Daniel's Command Runner
color 0A

echo.
echo  ============================================
echo       Daniel's Command Runner
echo  ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Python is not installed!
    echo.
    echo  Please install Python from:
    echo  https://www.python.org/downloads/
    echo.
    echo  IMPORTANT: Check "Add Python to PATH" during install!
    echo.
    pause
    exit /b 1
)

echo  [OK] Python found
echo.

REM Check if pyautogui is installed
python -c "import pyautogui" >nul 2>&1
if errorlevel 1 (
    echo  [INFO] Installing required package: pyautogui
    echo.
    pip install pyautogui
    echo.
)

echo  [OK] Starting program...
echo.

REM Run the program
python daniels_command_runner.py

if errorlevel 1 (
    echo.
    echo  [ERROR] Program exited with an error
    echo.
    pause
)
