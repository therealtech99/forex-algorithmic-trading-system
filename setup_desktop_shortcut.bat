@echo off
echo Creating desktop shortcut...
echo.

REM Get desktop path
set "DESKTOP=%USERPROFILE%\Desktop"

REM Copy batch file to desktop
copy "Forex_Trading_System.bat" "%DESKTOP%\Forex Trading System.bat"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✓ Success! Desktop shortcut created.
    echo.
    echo You can now find "Forex Trading System.bat" on your desktop.
    echo Double-click it to launch the trading application.
) else (
    echo.
    echo ✗ Error creating shortcut.
    echo.
    echo You can still run the application by:
    echo 1. Double-clicking "Forex_Trading_System.bat" in this folder
    echo 2. Or running: python trading_gui.py
)

echo.
pause

