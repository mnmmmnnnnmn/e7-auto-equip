@echo off
rem Equips the newest plan exported from the RTA Gear Tool, hero by hero. Press F8 to stop.
rem Finished heroes are remembered: running it again carries on where it stopped.
cd /d "%~dp0"
python run_plan.py
pause
