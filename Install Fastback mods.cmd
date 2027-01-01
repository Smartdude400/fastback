@echo off
rem Makes the mods from your own game files and installs them. Close Savage Wind first.
cd /d "%~dp0"
python mods\build.py %*
if not defined NOPAUSE pause
