@echo off
rem Makes room.blend from plan.py and room_layout.py, so the room can be changed by hand in Blender. Then run go.cmd.
cd /d "%~dp0"
python ..\build.py remake
if not defined NOPAUSE pause
