@echo off
rem Puts your changes into the mod and installs it. Close the game first.
cd /d "%~dp0"
python ..\build.py shrine
if not defined NOPAUSE pause
