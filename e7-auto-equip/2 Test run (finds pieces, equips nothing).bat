@echo off
rem Opens each hero and finds every planned piece in the game, but presses Equip on nothing.
rem Start with 2 heroes. Remove "--limit 2" to test the whole plan.
cd /d "%~dp0"
python run_plan.py --test --limit 2
pause
