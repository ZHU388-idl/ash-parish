@echo off
setlocal
cd /d "%~dp0"
if not exist "tools\Godot_v4.5.1-stable_win64.exe" goto source
if not exist "world\geometry\parish.bin" goto source
if not exist "world\.godot\ash-parish-ready-v09" (
    echo Ash Parish - Preparing local assets for the first launch...
    "tools\Godot_v4.5.1-stable_win64_console.exe" --headless --path world --import
    if errorlevel 1 goto failed
    if not exist "world\.godot\imported" goto failed
    echo ready>"world\.godot\ash-parish-ready-v09"
)
start "Ash Parish" "%~dp0tools\Godot_v4.5.1-stable_win64.exe" --maximized --path "%~dp0world"
exit /b 0
:source
echo Download Ash-Parish-v09-Windows-x64.zip from the private release, or build from source as described in README.md.
echo https://github.com/ZHU388-idl/ash-parish/releases/tag/v0.9.0
pause
exit /b 1
:failed
echo Could not prepare assets. Extract the entire archive into a writable folder and try again.
pause
exit /b 1
